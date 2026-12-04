from pydantic import BaseModel


class RestaurantRevenue(BaseModel):
    restaurant_id: int
    restaurant_name: str | None = None
    order_count: int
    revenue: float

class PopularItem(BaseModel):
    restaurant_id: int
    restaurant_name: str | None = None
    item_id: int
    item_name: str
    quantity_ordered: int

class StatusCount(BaseModel):
    status: str
    count: int
