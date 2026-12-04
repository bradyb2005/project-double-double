from app.core.dependencies import require_any_role
from app.schemas.error import ErrorResponse
from app.schemas.report import PopularItem, RestaurantRevenue, StatusCount
from app.services.report_service import ReportService
from fastapi import APIRouter, Depends, HTTPException, Query, status

router = APIRouter()

RestaurantFilter = Query(
    default=None,
    description="Admins can limit the report to one restaurant. Restaurant accounts always see their own restaurant.",
)

def get_report_service() -> ReportService:
    return ReportService()

report_service_dependency = Depends(get_report_service)
report_role_dependency = Depends(require_any_role("admin", "restaurant"))

report_responses = {
    status.HTTP_404_NOT_FOUND: {
        "model": ErrorResponse,
        "description": "Restaurant not found",
    },
    status.HTTP_401_UNAUTHORIZED: {"description": "Authentication required"},
    status.HTTP_403_FORBIDDEN: {
        "model": ErrorResponse,
        "description": "Admin or restaurant role required, or another restaurant's report requested",
    },
}

def run_report(report, current_user: dict, restaurant_id: int | None):
    try:
        return report(ReportService.scope_for(current_user, restaurant_id))
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get(
    "/reports/revenue",
    tags=["Reports"],
    summary="Revenue per restaurant",
    description="Returns each restaurant's order count and revenue (subtotal, before taxes and service charge), highest first. Cancelled orders are not counted.",
    status_code=status.HTTP_200_OK,
    response_model=list[RestaurantRevenue],
    responses=report_responses,
)
def get_revenue_report(
    restaurant_id: int | None = RestaurantFilter,
    current_user=report_role_dependency,
    report_service: ReportService = report_service_dependency,
):
    return run_report(report_service.revenue, current_user, restaurant_id)


@router.get(
    "/reports/popular-items",
    tags=["Reports"],
    summary="Most-ordered menu items",
    description="Returns menu items by total quantity ordered, highest first, with ties sorted alphabetically. Cancelled orders are not counted.",
    status_code=status.HTTP_200_OK,
    response_model=list[PopularItem],
    responses=report_responses,
)
def get_popular_items_report(
    restaurant_id: int | None = RestaurantFilter,
    current_user=report_role_dependency,
    report_service: ReportService = report_service_dependency,
):
    return run_report(report_service.popular_items, current_user, restaurant_id)


@router.get(
    "/reports/order-status",
    tags=["Reports"],
    summary="Order counts by status",
    description="Returns how many orders are in each status, in lifecycle order. Cancelled orders are not counted.",
    status_code=status.HTTP_200_OK,
    response_model=list[StatusCount],
    responses=report_responses,
)
def get_order_status_report(
    restaurant_id: int | None = RestaurantFilter,
    current_user=report_role_dependency,
    report_service: ReportService = report_service_dependency,
):
    return run_report(report_service.order_status_counts, current_user, restaurant_id)
