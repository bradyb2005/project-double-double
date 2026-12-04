from datetime import datetime
from enum import Enum

from app.schemas.user import Address
from pydantic import BaseModel, Field


class OrderStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DELIVERY_PENDING = "delivery_pending"
    DELIVERING = "delivering"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class CustomerDetails(BaseModel):
    firstname: str
    lastname: str
    email: str
    phone: str | None = None
    address: Address | None = None

class OrderItem(BaseModel):
    item_id: int
    name: str
    price: float = Field(..., gt=0, description = "Price must be greater than 0")
    quantity: int = Field(..., gt=0, description = "Quantity must be greater than 0")

class OrderCreate(BaseModel):
    customer_id: int
    customer_details: CustomerDetails
    restaurant_id: int
    items: list[OrderItem]
    subtotal: float = Field(..., ge=0, description="Sum of item prices × quantities")
    gst: float = Field(..., ge=0, description="GST (5% of subtotal)")
    pst: float = Field(..., ge=0, description="PST (7% of subtotal, BC only)")
    service_charge: float = Field(..., ge=0, description="Service charge (10% of subtotal)")
    total_price: float = Field(..., gt=0, description="Subtotal plus GST, PST and service charge")
    status: OrderStatus = OrderStatus.PENDING
    driver_id: int | None = Field(default=None, description="ID of the driver delivering the order")
    created_at: datetime

class Order(OrderCreate):
    id: int


class DriverDelivery(BaseModel):
    """What a driver is allowed to see about an order: no customer details, items or prices."""
    id: int
    restaurant_id: int
    status: OrderStatus
    driver_id: int | None = None
    created_at: datetime

class OrderStatusUpdate(BaseModel):
    """Schema for an admin changing an order's status."""
    status: OrderStatus = Field(description="The order's new status")
