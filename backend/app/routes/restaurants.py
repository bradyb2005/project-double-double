from app.core.dependencies import require_restaurant_creator, require_restaurant_owner
from app.routes.users import get_user_service
from app.schemas.error import ErrorResponse, HealthStatus
from app.schemas.menu_item import (
    ItemCreate,
    ItemRead,
    ItemUpdate,
    ItemUpdated,
    MenuReorder,
)
from app.schemas.restaurant import (
    RestaurantCreate,
    RestaurantFilter,
    RestaurantRead,
    RestaurantUpdate,
    RestaurantWithMenu,
)
from app.services.restaurant_service import RestaurantService
from app.services.user_service import UserService
from fastapi import APIRouter, Depends, HTTPException, Path, status

router = APIRouter()
restaurant_filter_dependency = Depends()

RestaurantId = Path(description="ID of the restaurant")
ItemId = Path(description="ID of the menu item, unique within its restaurant")

service_dependency = Depends(RestaurantService)
restaurant_creator_dependency = Depends(require_restaurant_creator)
restaurant_owner_dependency = Depends(require_restaurant_owner)
user_service_dependency = Depends(get_user_service)

@router.get(
    "/health",
    tags=["Health"],
    summary="Health check",
    description="Returns HTTP 200 with `{\"status\": \"healthy\"}` while the API is running.",
    response_model=HealthStatus,
)
def health_check():
    return {"status": "healthy"}

@router.get(
    "/restaurants",
    tags=["Restaurants"],
    summary="List, search and filter restaurants",
    description=(
        "Returns every restaurant, including its embedded menu. "
        "All query parameters are optional and combine with AND. "
        "`search` matches the name or cuisine (case-insensitive substring), "
        "`cuisine`, `city` and `province` match exactly (case-insensitive), "
        "and `rating` is a minimum."
    ),
    response_model=list[RestaurantWithMenu],
    responses={400: {"model": ErrorResponse, "description": "Invalid search or filter"}},
)
def get_restaurants(
    filter: RestaurantFilter = restaurant_filter_dependency,
    service: RestaurantService = service_dependency
):
    try:
        return service.search_and_filter_restaurants(filter)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.post(
    "/restaurants",
    tags=["Restaurants"],
    summary="Create a restaurant",
    description=(
        "Creates a restaurant with an empty menu and returns it with its new ID. "
        "A restaurant owner who creates a restaurant becomes its owner; "
        "a restaurant an admin creates has no owner until one is assigned. "
        "The phone number, if given, must be `###-###-####` or `##########`, "
        "and the postal code must be a Canadian postal code such as `V1V 1V7`."
    ),
    status_code=status.HTTP_201_CREATED,
    response_model=RestaurantWithMenu,
    responses={
        400: {"model": ErrorResponse, "description": "Empty required field, bad phone number or bad postal code"},
        401: {"description": "Authentication required"},
        403: {"description": "Restaurant owner role required"},
    },
)
def create_restaurant(
    restaurant: RestaurantCreate,
    current_user=restaurant_creator_dependency,
    service: RestaurantService = service_dependency,
    user_service: UserService = user_service_dependency,
):
    try:
        created = service.create_restaurant(restaurant)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    if current_user.get("role") == "restaurant":
        user_service.assign_restaurant_owner(created["id"], current_user["id"])
    return created

@router.get(
    "/restaurants/{restaurant_id}/menu",
    tags=["Menu"],
    summary="Get a restaurant's menu",
    description="Returns all menu items of one restaurant. The list is empty if the restaurant has no items yet.",
    response_model=list[ItemRead],
    responses={404: {"model": ErrorResponse, "description": "Restaurant not found"}},
)
def get_menu_items(restaurant_id: int = RestaurantId, service: RestaurantService = service_dependency):
    try:
        return service.fetch_restaurant_menu(restaurant_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post(
    "/restaurants/{restaurant_id}/menu",
    tags=["Menu"],
    summary="Add a menu item",
    description=(
        "Adds an item to a restaurant's menu and returns it with its new ID. "
        "The price must be greater than 0 and the category must be one of the allowed menu categories "
        "(for example Starters, Mains, Dessert or Drinks)."
    ),
    status_code=status.HTTP_201_CREATED,
    response_model=ItemRead,
    responses={
        400: {"model": ErrorResponse, "description": "Restaurant not found, empty name, price not above 0 or invalid category"},
        401: {"description": "Authentication required"},
        403: {"description": "Restaurant ownership required"},
    },
)
def create_menu_item(
    item: ItemCreate,
    restaurant_id: int = RestaurantId,
    current_user=restaurant_owner_dependency,
    service: RestaurantService = service_dependency,
):
    try:
        return service.create_menu_item(restaurant_id, item)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.put(
    "/restaurants/{restaurant_id}/menu/reorder",
    tags=["Menu"],
    summary="Reorder menu items",
    description=(
        "Reorders the menu items of a restaurant based on the provided list of item IDs. "
        "All existing menu items must be included in the list."
    ),
    response_model=list[ItemRead],
    response_model_exclude_unset=True,
    responses={
        400: {"model": ErrorResponse, "description": "Restaurant not found or invalid item IDs"},
        401: {"description": "Authentication required"},
        403: {"description": "Restaurant ownership required"},
    },
)
def reorder_menu_items(
    reorder: MenuReorder,
    restaurant_id: int = RestaurantId,
    current_user=restaurant_owner_dependency,
    service: RestaurantService = service_dependency,
):
    try:
        return service.reorder_menu(restaurant_id, reorder.item_ids)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.put(
    "/restaurants/{restaurant_id}/menu/{item_id}",
    tags=["Menu"],
    summary="Update a menu item",
    description=(
        "Partially updates a menu item: only the fields sent are changed. "
        "Returns the item ID and the fields that were updated."
    ),
    response_model=ItemUpdated,
    response_model_exclude_unset=True,
    responses={
        400: {"model": ErrorResponse, "description": "Restaurant or item not found, or an invalid value (empty name, price not above 0, invalid category)"},
        401: {"description": "Authentication required"},
        403: {"description": "Restaurant ownership required"},
    },
)
def update_menu_item(
    item: ItemUpdate,
    restaurant_id: int = RestaurantId,
    item_id: int = ItemId,
    current_user=restaurant_owner_dependency,
    service: RestaurantService = service_dependency,
):
    try:
        return service.update_menu_item(restaurant_id,item_id,item)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e))

@router.delete(
    "/restaurants/{restaurant_id}/menu/{item_id}",
    tags=["Menu"],
    summary="Remove a menu item",
    description=(
        "Removes an item from a restaurant's menu and returns it. "
        "The item is hidden rather than erased, so its ID is never given to a new item."
    ),
    response_model=ItemRead,
    responses={
        401: {"description": "Authentication required"},
        403: {"description": "Restaurant ownership required"},
        404: {"model": ErrorResponse, "description": "Restaurant or item not found, or the item was already removed"},
    },
)
def delete_menu_item(
    restaurant_id: int = RestaurantId,
    item_id: int = ItemId,
    current_user=restaurant_owner_dependency,
    service: RestaurantService = service_dependency,
):
    try:
        return service.delete_menu_item(restaurant_id, item_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

# /restaurants/names must be defined before /restaurants/{id}, or "names" is parsed as an id
@router.get(
    "/restaurants/names",
    tags=["Restaurants"],
    summary="List restaurant names",
    description="Returns only the names of all restaurants.",
    response_model=list[str],
    responses={400: {"model": ErrorResponse, "description": "Restaurant data could not be read"}},
)
def get_all_restaurant_names(service: RestaurantService = service_dependency):
    try:
        return service.fetch_all_restaurant_names()
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.put(
    "/restaurants/update/{restaurant_id}",
    tags=["Restaurants"],
    summary="Update a restaurant",
    description=(
        "Partially updates a restaurant: only the fields sent are changed, and blank strings are ignored. "
        "Returns the full updated restaurant. The menu cannot be changed here, use the menu endpoints."
    ),
    status_code=status.HTTP_200_OK,
    response_model=RestaurantWithMenu,
    responses={
        404: {"model": ErrorResponse, "description": "Restaurant not found, or the phone number or postal code is invalid"},
        401: {"description": "Authentication required"},
        403: {"description": "Restaurant ownership required"},
    },
)
def update_restaurant_by_id(
    restaurant: RestaurantUpdate,
    restaurant_id: int = RestaurantId,
    current_user=restaurant_owner_dependency,
    service: RestaurantService = service_dependency,
):
    try:
        return service.update_restaurant(restaurant_id, restaurant)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.get(
    "/restaurants/{id}",
    tags=["Restaurants"],
    summary="Get restaurant details",
    description="Returns one restaurant's details (without its menu, see the menu endpoint).",
    response_model=RestaurantRead,
    responses={404: {"model": ErrorResponse, "description": "Restaurant not found"}},
)
def get_restaurant_details(
    id: int = Path(description="ID of the restaurant"),
    service: RestaurantService = service_dependency,
):
    try:
        return service.fetch_restaurant_details(id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
