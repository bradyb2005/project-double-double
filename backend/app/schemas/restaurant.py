from app.schemas.menu_item import ItemRead
from pydantic import AliasChoices, BaseModel, Field


class Location(BaseModel):
    city: str
    province: str

class Hours(BaseModel):
    open: str | None = Field(
        default=None,
        validation_alias=AliasChoices("open", "opens", "opening", "opening_time"),
    )
    close: str | None = Field(
        default=None,
        validation_alias=AliasChoices("close", "closes", "closing", "closing_time"),
    )

class RestaurantCreate(BaseModel):
    name: str
    cuisine: str | None = None
    phone: str | None = None
    address: str
    postalcode: str
    location: Location
    is_active: bool = True
    hours_of_operation: dict[str, Hours | str | bool | None] | None = Field(
        default=None,
        validation_alias=AliasChoices("hours_of_operation", "hours", "operating_hours"),
    )

# Update restaurant. All optional and will fall back. Id required to look up correct restaurant^^
class RestaurantUpdate(BaseModel):
    name: str | None = None
    cuisine: str | None = None
    phone: str | None = None
    address: str | None = None
    postalcode: str | None = None
    location: Location | None = None
    is_active: bool | None = None
    hours_of_operation: dict[str, Hours | str | bool | None] | None = Field(
        default=None,
        validation_alias=AliasChoices("hours_of_operation", "hours", "operating_hours"),
    )
class RestaurantRead(BaseModel):
    id: int
    name: str
    cuisine: str | None = None
    phone: str | None = None
    address: str
    postalcode: str
    location: Location
    rating: float | None = 0.0
    is_active: bool = True
    hours_of_operation: dict[str, Hours | str | bool | None] | None = Field(
        default=None,
        validation_alias=AliasChoices("hours_of_operation", "hours", "operating_hours"),
    )

class RestaurantWithMenu(RestaurantRead):
    menu: list[ItemRead] = Field(default_factory=list, description="Menu items embedded in the restaurant")

class RestaurantFilter(BaseModel):
    search: str | None = Field(default=None, description="Search term for restaurant name or cuisine")
    cuisine: str | None = Field(default=None, description="Type of cuisine restaurant serves")
    city: str | None = Field(default=None, description="City location")
    province: str | None = Field(default=None, description="Province location")
    rating: float | None = Field(default=None, description="Minimum rating")
