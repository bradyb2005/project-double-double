from app.core.dependencies import require_role
from app.routes.orders import get_order_service
from app.routes.users import get_user_service
from app.schemas.error import ErrorResponse
from app.schemas.order import Order, OrderStatusUpdate
from app.schemas.user import (
    AdminUserUpdate,
    RestaurantOwnerAssign,
    RestaurantOwnerResponse,
    UserResponse,
)
from app.services.order_service import OrderNotFoundError, OrderService
from app.services.restaurant_service import RestaurantService
from app.services.user_service import UserNotFoundError, UserService
from fastapi import APIRouter, Depends, HTTPException, Path, status

router = APIRouter(prefix="/admin", tags=["Admin"])

UserId = Path(description="ID of the user to change")
RestaurantId = Path(description="ID of the restaurant")

admin_role_dependency = Depends(require_role("admin"))
user_service_dependency = Depends(get_user_service)
restaurant_service_dependency = Depends(RestaurantService)
order_service_dependency = Depends(get_order_service)
OrderId = Path(description="ID of the order")

ADMIN_ERRORS = {
    status.HTTP_400_BAD_REQUEST: {"model": ErrorResponse, "description": "The change is not allowed"},
    status.HTTP_401_UNAUTHORIZED: {"description": "Authentication required"},
    status.HTTP_403_FORBIDDEN: {"description": "Admin role required"},
}


@router.put(
    "/users/{user_id}",
    summary="Edit any user (admin)",
    description=(
        "Partially updates any user: details, `role` and `is_active`. Only the fields sent are changed. "
        "Admins cannot change their own role or deactivate themselves. "
        "Changing a restaurant owner to another role removes their restaurants."
    ),
    status_code=status.HTTP_200_OK,
    response_model=UserResponse,
    responses={
        **ADMIN_ERRORS,
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse, "description": "User not found"},
    },
)
def admin_update_user(
    update_data: AdminUserUpdate,
    user_id: int = UserId,
    current_user=admin_role_dependency,
    user_service: UserService = user_service_dependency,
):
    try:
        return user_service.admin_update_user(user_id, update_data, current_user["id"])
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put(
    "/restaurants/{restaurant_id}/owner",
    summary="Assign a restaurant's owner (admin)",
    description=(
        "Makes a restaurant-role user the only owner of the restaurant, replacing any previous owner. "
        "Send `{\"owner_id\": null}` to remove the owner."
    ),
    status_code=status.HTTP_200_OK,
    response_model=RestaurantOwnerResponse,
    responses={
        **ADMIN_ERRORS,
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse, "description": "Restaurant or owner not found"},
    },
)
def assign_restaurant_owner(
    assignment: RestaurantOwnerAssign,
    restaurant_id: int = RestaurantId,
    current_user=admin_role_dependency,
    user_service: UserService = user_service_dependency,
    restaurant_service: RestaurantService = restaurant_service_dependency,
):
    try:
        restaurant_service.fetch_restaurant_details(restaurant_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    try:
        owner_id = user_service.assign_restaurant_owner(restaurant_id, assignment.owner_id)
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return {"restaurant_id": restaurant_id, "owner_id": owner_id}


@router.put(
    "/orders/{order_id}/status",
    summary="Update an order's status (admin)",
    description=(
        "Moves an order to its next status: pending to in_progress or cancelled, in_progress to "
        "delivery_pending or cancelled, delivery_pending to cancelled, and delivering to delivered. "
        "Only a driver can move an order to delivering, by accepting it. Delivered and cancelled orders are final."
    ),
    status_code=status.HTTP_200_OK,
    response_model=Order,
    responses={
        **ADMIN_ERRORS,
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse, "description": "Order not found"},
    },
)
def admin_update_order_status(
    update: OrderStatusUpdate,
    order_id: int = OrderId,
    current_user=admin_role_dependency,
    order_service: OrderService = order_service_dependency,
):
    try:
        return order_service.admin_update_order_status(order_id, update.status)
    except OrderNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
