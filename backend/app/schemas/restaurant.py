import re
from typing import Annotated

from app.schemas.menu_item import ItemRead
from pydantic import AfterValidator, AliasChoices, BaseModel, Field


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

class UTCInterval(BaseModel):
    open: str = Field(pattern=r"^(?:[01]\d|2[0-3]):[0-5]\d$")
    close: str = Field(pattern=r"^(?:[01]\d|2[0-3]):[0-5]\d$")

def validate_hours(hours: dict[str, list[UTCInterval] | Hours | str | bool | None]):
    days = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
    normalized = {}
    for key, entry in hours.items():
        day = next((name for name in days if key.lower() in (name.lower(), name[:3].lower())), None)
        if day is None or day in normalized:
            raise ValueError(f"Invalid or duplicate weekday: {key}")
        if isinstance(entry, Hours):
            times = (entry.open, entry.close)
        elif isinstance(entry, str):
            times = entry.split("-")
        else:
            times = ()
        if times and (len(times) != 2 or any(
            not isinstance(value, str) or not re.fullmatch(
                r"(?:[01]?\d|2[0-3]):[0-5]\d|(?:0?[1-9]|1[0-2]):[0-5]\d\s*[AaPp][Mm]",
                value.strip(),
            )
            for value in times
        )):
            raise ValueError(f"Invalid operating hours for {key}")
        normalized[day] = entry
    return normalized

OperatingHours = Annotated[
    dict[str, list[UTCInterval] | Hours | str | bool | None],
    AfterValidator(validate_hours),
]

class RestaurantCreate(BaseModel):
    name: str
    cuisine: str | None = None
    phone: str | None = None
    address: str
    postalcode: str
    location: Location
    logo: str | None = None
    is_active: bool = True
    hours_of_operation: OperatingHours | None = Field(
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
    logo: str | None = None
    is_active: bool | None = None
    hours_of_operation: OperatingHours | None = Field(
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
    logo: str | None = None
    rating: float | None = 0.0
    is_active: bool = True
    hours_of_operation: OperatingHours | None = Field(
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
