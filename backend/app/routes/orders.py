from app.core.dependencies import current_user_dependency, require_restaurant_owner
from app.schemas.error import ErrorResponse
from app.schemas.order import Order, OrderStatusUpdate
from app.services.order_service import OrderNotFoundError, OrderService
from fastapi import APIRouter, Depends, HTTPException, Path, status

router = APIRouter()

UserId = Path(description="ID of the customer")

def get_order_service() -> OrderService:
    return OrderService()

order_service_dependency = Depends(get_order_service)
restaurant_owner_dependency = Depends(require_restaurant_owner)


def _restaurant_ids_for_user(current_user):
    ids = set()
    if current_user.get("restaurant_id") is not None:
        ids.add(current_user["restaurant_id"])
    for rid in current_user.get("restaurant_ids") or []:
        ids.add(rid)
    return ids


def _authorize_customer_order_access(user_id, current_user):
    if current_user.get("role") == "admin":
        return
    if current_user.get("id") != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own orders",
        )


@router.post(
    "/users/{user_id}/orders/checkout",
    tags=["Orders"],
    summary="Checkout user's order",
    description="Submits the user's order for processing.",
    status_code=status.HTTP_201_CREATED,
    response_model=Order,
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "model": ErrorResponse,
            "description": "Invalid quantity or order placing failed",
        },
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponse,
            "description": "User, restaurant, or menu item not found",
        },
        status.HTTP_401_UNAUTHORIZED: {"description": "Authentication required"},
        status.HTTP_403_FORBIDDEN: {"description": "Own cart access required"},
    },
)

def checkout(
    user_id: int = UserId,
    current_user = current_user_dependency,
    order_service: OrderService = order_service_dependency,
):
    _authorize_customer_order_access(user_id, current_user)
    try:
        return order_service.checkout(user_id)
    except ValueError as e:
        message = str(e)
        if "not found" in message:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)
        if "no longer exists" in message:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )


@router.get(
    "/users/{user_id}/orders",
    tags=["Orders"],
    summary="List user's orders",
    description="Returns every order the user has placed, current and past, newest first.",
    status_code=status.HTTP_200_OK,
    response_model=list[Order],
    responses={
        status.HTTP_401_UNAUTHORIZED: {"description": "Authentication required"},
        status.HTTP_403_FORBIDDEN: {"description": "Own orders access required"},
    },
)
def list_orders(
    user_id: int = UserId,
    current_user = current_user_dependency,
    order_service: OrderService = order_service_dependency,
):
    _authorize_customer_order_access(user_id, current_user)
    if current_user.get("role") == "admin":
        return order_service.get_all_orders()
    return order_service.get_customer_orders(user_id)


@router.get(
    "/users/{user_id}/orders/{order_id}",
    tags=["Orders"],
    summary="Get one of the user's orders",
    description="Returns a single order with its status, items, snapshot prices and total, if the user placed it.",
    status_code=status.HTTP_200_OK,
    response_model=Order,
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponse,
            "description": "Order not found for this user",
        },
        status.HTTP_401_UNAUTHORIZED: {"description": "Authentication required"},
        status.HTTP_403_FORBIDDEN: {"description": "Own orders access required"},
    },
)
def get_order(
    user_id: int = UserId,
    order_id: int = Path(description="ID of the order"),
    current_user = current_user_dependency,
    order_service: OrderService = order_service_dependency,
):
    try:
        if current_user.get("role") == "admin":
            order = order_service.order_repository.get_order_by_id(order_id)
            if order is None:
                raise ValueError(f"Order with ID {order_id} not found.")
            return order
        _authorize_customer_order_access(user_id, current_user)
        return order_service.get_customer_order(user_id, order_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get(
    "/orders",
    tags=["Orders"],
    summary="List orders visible to the current role",
    description="Admins see every order. Restaurant users see orders for their restaurant.",
    response_model=list[Order],
)
def list_visible_orders(
    current_user=current_user_dependency,
    order_service: OrderService = order_service_dependency,
):
    role = current_user.get("role")
    if role == "admin":
        return order_service.get_all_orders()
    if role == "restaurant":
        restaurant_ids = _restaurant_ids_for_user(current_user)
        if not restaurant_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not assigned to a restaurant",
            )
        visible = []
        for restaurant_id in restaurant_ids:
            visible.extend(order_service.get_restaurant_orders(restaurant_id))
        return sorted(
            {order["id"]: order for order in visible}.values(),
            key=lambda order: (order.get("created_at", ""), order.get("id", 0)),
            reverse=True,
        )
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Only admins and restaurant users can access this order list",
    )


@router.get(
    "/restaurants/{restaurant_id}/orders",
    tags=["Orders"],
    summary="List one restaurant's orders",
    description="Returns all orders placed for one restaurant for an authorized admin or restaurant user.",
    response_model=list[Order],
)
def list_restaurant_orders(
    restaurant_id: int = Path(description="ID of the restaurant"),
    current_user=current_user_dependency,
    order_service: OrderService = order_service_dependency,
):
    role = current_user.get("role")
    if role == "admin":
        return order_service.get_restaurant_orders(restaurant_id)
    if role == "restaurant":
        if restaurant_id not in _restaurant_ids_for_user(current_user):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only access orders for your restaurant",
            )
        return order_service.get_restaurant_orders(restaurant_id)
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Only admins and restaurant users can access restaurant orders",
    )


@router.put(
    "/restaurants/{restaurant_id}/orders/{order_id}/status",
    tags=["Orders"],
    summary="Update an order's status (restaurant)",
    description=(
        "Lets a restaurant move one of its own orders to in_progress (preparing) or delivery_pending "
        "(ready for delivery), or cancel it before a driver picks it up. Picking up and delivering stay with drivers."
    ),
    status_code=status.HTTP_200_OK,
    response_model=Order,
    responses={
        status.HTTP_400_BAD_REQUEST: {"model": ErrorResponse, "description": "Status change not allowed"},
        status.HTTP_401_UNAUTHORIZED: {"description": "Authentication required"},
        status.HTTP_403_FORBIDDEN: {"description": "Restaurant ownership required"},
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse, "description": "Order not found for this restaurant"},
    },
)
def restaurant_update_order_status(
    update: OrderStatusUpdate,
    restaurant_id: int = Path(description="ID of the restaurant"),
    order_id: int = Path(description="ID of the order"),
    current_user=restaurant_owner_dependency,
    order_service: OrderService = order_service_dependency,
):
    try:
        return order_service.restaurant_update_order_status(restaurant_id, order_id, update.status)
    except OrderNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put(
    "/users/{user_id}/orders/{order_id}/cancel",
    tags=["Orders"],
    summary="Cancel one of the user's orders",
    description="Cancels an order the user placed. Only pending orders can be cancelled, before the restaurant starts preparing them.",
    status_code=status.HTTP_200_OK,
    response_model=Order,
    responses={
        status.HTTP_400_BAD_REQUEST: {"model": ErrorResponse, "description": "Order is no longer pending"},
        status.HTTP_401_UNAUTHORIZED: {"description": "Authentication required"},
        status.HTTP_403_FORBIDDEN: {"description": "Own orders access required"},
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse, "description": "Order not found for this user"},
    },
)
def cancel_order(
    user_id: int = UserId,
    order_id: int = Path(description="ID of the order"),
    current_user=current_user_dependency,
    order_service: OrderService = order_service_dependency,
):
    _authorize_customer_order_access(user_id, current_user)
    try:
        return order_service.customer_cancel_order(user_id, order_id)
    except OrderNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
