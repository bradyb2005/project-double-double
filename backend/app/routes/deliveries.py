from app.core.dependencies import current_user_dependency
from app.schemas.error import ErrorResponse
from app.schemas.order import DriverDelivery
from app.services.driver_service import DriverService
from fastapi import APIRouter, Depends, HTTPException, Path, status

router = APIRouter()

DriverId = Path(description="ID of the driver")
OrderId = Path(description="ID of the order")


def get_driver_service() -> DriverService:
    return DriverService()


driver_service_dependency = Depends(get_driver_service)


def require_driver_self(user_id: int = DriverId, current_user=current_user_dependency):
    if current_user.get("id") != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own deliveries",
        )
    if current_user.get("role") != "driver":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only drivers can access deliveries",
        )
    return current_user


driver_dependency = Depends(require_driver_self)

COMMON_RESPONSES = {
    status.HTTP_401_UNAUTHORIZED: {"description": "Authentication required"},
    status.HTTP_403_FORBIDDEN: {"description": "Own driver account required"},
}


def _raise_http_error(error: ValueError):
    message = str(error)
    if "not found" in message:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)
    if "your own deliveries" in message or "not a driver" in message:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=message)
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)


@router.get(
    "/users/{user_id}/deliveries",
    tags=["Deliveries"],
    summary="List deliveries for a driver",
    description=(
        "Returns orders waiting for a driver (delivery_pending) and the driver's own "
        "deliveries in progress. Customer details and order contents are never included."
    ),
    response_model=list[DriverDelivery],
    responses={**COMMON_RESPONSES, status.HTTP_404_NOT_FOUND: {"model": ErrorResponse, "description": "Driver not found"}},
)
def list_deliveries(
    user_id: int = DriverId,
    current_user=driver_dependency,
    driver_service: DriverService = driver_service_dependency,
):
    try:
        return driver_service.get_available_deliveries(user_id)
    except ValueError as e:
        _raise_http_error(e)


@router.get(
    "/users/{user_id}/deliveries/history",
    tags=["Deliveries"],
    summary="List a driver's completed deliveries",
    description="Returns only deliveries completed by this driver, newest first.",
    response_model=list[DriverDelivery],
    responses={**COMMON_RESPONSES, status.HTTP_404_NOT_FOUND: {"model": ErrorResponse, "description": "Driver not found"}},
)
def list_delivery_history(
    user_id: int = DriverId,
    current_user=driver_dependency,
    driver_service: DriverService = driver_service_dependency,
):
    try:
        return driver_service.get_delivery_history(user_id)
    except ValueError as e:
        _raise_http_error(e)


@router.post(
    "/users/{user_id}/deliveries/{order_id}/accept",
    tags=["Deliveries"],
    summary="Accept a delivery",
    description="Assigns the driver to an order that is waiting for delivery and marks it as delivering.",
    response_model=DriverDelivery,
    responses={
        **COMMON_RESPONSES,
        status.HTTP_400_BAD_REQUEST: {"model": ErrorResponse, "description": "Order is not available for delivery"},
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse, "description": "Driver or order not found"},
    },
)
def accept_delivery(
    user_id: int = DriverId,
    order_id: int = OrderId,
    current_user=driver_dependency,
    driver_service: DriverService = driver_service_dependency,
):
    try:
        return driver_service.accept_delivery(user_id, order_id)
    except ValueError as e:
        _raise_http_error(e)


@router.post(
    "/users/{user_id}/deliveries/{order_id}/complete",
    tags=["Deliveries"],
    summary="Complete a delivery",
    description="Marks one of the driver's own deliveries as delivered.",
    response_model=DriverDelivery,
    responses={
        **COMMON_RESPONSES,
        status.HTTP_400_BAD_REQUEST: {"model": ErrorResponse, "description": "Order is not being delivered"},
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse, "description": "Driver or order not found"},
    },
)
def complete_delivery(
    user_id: int = DriverId,
    order_id: int = OrderId,
    current_user=driver_dependency,
    driver_service: DriverService = driver_service_dependency,
):
    try:
        return driver_service.complete_delivery(user_id, order_id)
    except ValueError as e:
        _raise_http_error(e)