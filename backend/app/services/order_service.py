import re
from datetime import UTC, datetime
from decimal import ROUND_HALF_UP, Decimal

from app.repositories.order_repository import OrderRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.repositories.user_repository import UserRepository
from app.schemas.order import CustomerDetails, OrderCreate, OrderStatus
from app.services.cart_service import CartService

CENT = Decimal("0.01")


def money(value):
    return Decimal(str(value)).quantize(
        CENT,
        rounding=ROUND_HALF_UP
    )



class OrderNotFoundError(ValueError):
    """Raised when an order ID does not match any order."""

class RestaurantAvailability:
    @staticmethod
    def parse_clock(value):
        if not isinstance(value, str):
            return None

        text = value.strip().upper()
        suffix = None
        if text.endswith(("AM", "PM")):
            suffix = text[-2:]
            text = text[:-2].strip()

        match = re.fullmatch(r"([01]?\d|2[0-3]):([0-5]\d)", text)
        if not match:
            return None

        hour = int(match.group(1))
        minute = int(match.group(2))
        if suffix:
            if hour < 1 or hour > 12:
                return None
            if suffix == "PM" and hour != 12:
                hour += 12
            if suffix == "AM" and hour == 12:
                hour = 0
        return hour * 60 + minute

    @classmethod
    def is_open(cls, restaurant, now=None):
        if restaurant.get("is_open") is False:
            return False

        if "hours_of_operation" in restaurant:
            hours = restaurant["hours_of_operation"]
        elif "hours" in restaurant:
            hours = restaurant["hours"]
        elif "operating_hours" in restaurant:
            hours = restaurant["operating_hours"]
        else:
            hours = None
        if hours is None:
            return True
        if not isinstance(hours, dict):
            raise TypeError("Invalid restaurant operating hours.")

        current = now or datetime.now(UTC)
        if current.tzinfo is None:
            current = current.replace(tzinfo=UTC)
        current = current.astimezone(UTC)
        days = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
        current_minutes = current.hour * 60 + current.minute

        def intervals(day):
            name = days[day]
            day_hours = next(
                (hours[key] for key in (name, name.title(), name[:3], name[:3].title()) if key in hours),
                None,
            )
            if day_hours is True:
                return [(0, 1440)]
            if not day_hours:
                return []
            entries = day_hours if isinstance(day_hours, list) else [day_hours]
            result = []
            for entry in entries:
                if isinstance(entry, str):
                    parts = entry.replace(" ", "").split("-", 1)
                    if len(parts) != 2:
                        raise ValueError("Invalid restaurant operating hours.")
                    opening_text, closing_text = parts
                elif isinstance(entry, dict):
                    opening_text = next((entry[k] for k in ("open", "opens", "opening", "opening_time", "open_time", "start") if k in entry), None)
                    closing_text = next((entry[k] for k in ("close", "closes", "closing", "closing_time", "close_time", "end") if k in entry), None)
                else:
                    raise TypeError("Invalid restaurant operating hours.")
                opening = cls.parse_clock(opening_text)
                closing = cls.parse_clock(closing_text)
                if opening is None or closing is None:
                    raise ValueError("Invalid restaurant operating hours.")
                if closing < opening or (closing == opening and isinstance(day_hours, list)):
                    closing += 1440
                result.append((opening, closing))
            return result

        today = current.weekday()
        return any(start <= current_minutes < end for start, end in intervals(today)) or any(
            start <= current_minutes + 1440 < end for start, end in intervals((today - 1) % 7)
        )


class OrderValidator:
    def __init__(
        self,
        user_repository,
        restaurant_repository,
        cart_service,
        availability=None,
    ):
        self.user_repository = user_repository
        self.restaurant_repository = restaurant_repository
        self.cart_service = cart_service
        self.availability = availability or RestaurantAvailability()

    def validate(self, user_id, now=None):
        user = self.user_repository.get_user_by_id(user_id)
        if user is None:
            raise ValueError(f"User with ID {user_id} does not exist.")
        if not user.get("is_active", True):
            raise ValueError(f"User with ID {user_id} is not active.")
        if user.get("role", "customer") != "customer":
            raise ValueError(f"User with ID {user_id} is not a customer.")
        if not user.get("cart"):
            raise ValueError(f"User with ID {user_id} has no cart.")

        cart = self.cart_service.get_cart(user_id)
        if not cart.items:
            raise ValueError(f"Cannot checkout empty cart for user with ID {user_id}.")

        restaurant_ids = {item.restaurant_id for item in cart.items}
        if len(restaurant_ids) != 1:
            raise ValueError(
                f"Cart contains items from multiple restaurants for user with ID {user_id}."
            )

        restaurant_id = next(iter(restaurant_ids))
        restaurant = self.restaurant_repository.get_restaurant_by_id(restaurant_id)
        if restaurant is None:
            raise ValueError("Restaurant not found")
        if not restaurant.get("is_active", True):
            raise ValueError(f"Restaurant with ID {restaurant_id} is not active.")
        if not self.availability.is_open(restaurant, now=now):
            raise ValueError(
                f"Restaurant with ID {restaurant_id} is currently closed."
            )

        validated_items = []
        for cart_item in cart.items:
            menu = restaurant.get("menu", [])
            menu_item = None
            
            # Check if menu is grouped by category
            if menu and isinstance(menu[0], dict) and "category" in menu[0] and "items" in menu[0]:
                # Grouped structure: search through all items in all categories
                for group in menu:
                    for it in group.get("items", []):
                        if it.get("id") == cart_item.item_id:
                            menu_item = it
                            break
                    if menu_item:
                        break
            else:
                # Flat structure: search directly
                menu_item = next(
                    (
                        item
                        for item in menu
                        if item.get("id") == cart_item.item_id
                    ),
                    None,
                )
            
            if menu_item is None:
                raise ValueError(
                    f"Item with ID {cart_item.item_id} not found in restaurant "
                    f"with ID {restaurant_id}."
                )
            if not menu_item.get("availability", True):
                raise ValueError(
                    f"Item with ID {cart_item.item_id} is currently unavailable."
                )
            if not menu_item.get("active", True):
                raise ValueError(
                    f"Item with ID {cart_item.item_id} is not active."
                )
            if cart_item.quantity <= 0:
                raise ValueError(
                    f"Invalid quantity for item with ID {cart_item.item_id}. "
                    "Quantity must be greater than 0."
                )
            validated_items.append((cart_item, menu_item))

        return {
            "user": user,
            "restaurant_id": restaurant_id,
            "items": validated_items,
        }


class OrderPricer:
    GST_RATE = Decimal("0.05")
    PST_RATE = Decimal("0.07")
    SERVICE_CHARGE_RATE = Decimal("0.10")

    def calculate(self, validated_items):
        subtotal = Decimal("0.00")
        order_items = []

        for cart_item, menu_item in validated_items:
            current_price = money(menu_item["price"])
            if not current_price.is_finite() or current_price <= 0:
                raise ValueError(f"Invalid price for {menu_item['name']}")

            subtotal += current_price * cart_item.quantity
            order_items.append({
                "item_id": menu_item["id"],
                "name": menu_item["name"],
                "price": float(current_price),
                "quantity": cart_item.quantity,
            })

        subtotal = money(subtotal)
        gst = money(subtotal * self.GST_RATE)
        pst = money(subtotal * self.PST_RATE)
        service_charge = money(subtotal * self.SERVICE_CHARGE_RATE)
        total_price = money(subtotal + gst + pst + service_charge)

        return {
            "items": order_items,
            "subtotal": float(subtotal),
            "gst": float(gst),
            "pst": float(pst),
            "service_charge": float(service_charge),
            "total_price": float(total_price),
        }


class OrderService:
    def __init__(
        self,
        user_repository = None,
        restaurant_repository = None,
        order_repository = None,
        cart_service = None,
        validator = None,
        pricer = None,
        availability = None,
    ):
        self.user_repository = user_repository or UserRepository()
        self.restaurant_repository = ( restaurant_repository or RestaurantRepository() )
        self.order_repository = order_repository or OrderRepository()
        self.cart_service = cart_service or CartService(
            self.user_repository
        )
        self.availability = availability or RestaurantAvailability()
        self.validator = validator or OrderValidator(
            self.user_repository,
            self.restaurant_repository,
            self.cart_service,
            self.availability,
        )
        self.pricer = pricer or OrderPricer()

    @staticmethod
    def _parse_clock(value):
        return RestaurantAvailability.parse_clock(value)

    @classmethod
    def _restaurant_is_open(cls, restaurant, now=None):
        return RestaurantAvailability.is_open(restaurant, now=now)

    def checkout(self, user_id: int, now=None):
        validated = self.validator.validate(user_id, now=now)
        user = validated["user"]
        restaurant_id = validated["restaurant_id"]
        totals = self.pricer.calculate(validated["items"])

        customer_details = CustomerDetails(
            firstname=user["firstname"],
            lastname=user["lastname"],
            email=user["email"],
            phone=user.get("phone"),
            address=user.get("address"),
        )

        order = OrderCreate(
            customer_id=user_id,
            customer_details=customer_details,
            restaurant_id=restaurant_id,
            items=totals["items"],
            subtotal=totals["subtotal"],
            gst=totals["gst"],
            pst=totals["pst"],
            service_charge=totals["service_charge"],
            total_price=totals["total_price"],
            status=OrderStatus.PENDING,
            created_at=datetime.now(UTC),
        )

        created_order = self.order_repository.create_order(order.model_dump(mode="json"))
        if created_order:
            self.cart_service.clear_cart(user_id)

        return created_order

    def get_customer_orders(self, user_id: int):
        orders = self.order_repository.get_orders_by_customer_id(user_id)
        return sorted(
            orders,
            key=lambda order: (order.get("created_at", ""), order.get("id", 0)),
            reverse=True,
        )

    def get_customer_order(self, user_id: int, order_id: int):
        order = self.order_repository.get_order_by_id(order_id)
        if order is None or order.get("customer_id") != user_id:
            raise ValueError(f"Order with ID {order_id} not found.")
        return order

    def get_all_orders(self):
        orders = self.order_repository.get_all_orders()
        return sorted(
            orders,
            key=lambda order: (order.get("created_at", ""), order.get("id", 0)),
            reverse=True,
        )

    def get_restaurant_orders(self, restaurant_id: int):
        if hasattr(self.order_repository, "get_orders_by_restaurant_id"):
            orders = self.order_repository.get_orders_by_restaurant_id(restaurant_id)
        else:
            orders = [
                order for order in self.order_repository.get_all_orders()
                if order.get("restaurant_id") == restaurant_id
            ]
        return sorted(
            orders,
            key=lambda order: (order.get("created_at", ""), order.get("id", 0)),
            reverse=True,
        )

    def admin_update_order_status(self, order_id: int, new_status: OrderStatus):
        """Moves an order one step along its lifecycle for an admin. Picking up an
        order (delivering) stays a driver action, so the order always has a driver."""
        if new_status == OrderStatus.DELIVERING:
            raise ValueError("Only a driver can pick up an order for delivery.")
        return self.update_order_status(order_id, new_status)

    def restaurant_update_order_status(self, restaurant_id: int, order_id: int, new_status: OrderStatus):
        order = self.order_repository.get_order_by_id(order_id)
        if order is None or order.get("restaurant_id") != restaurant_id:
            raise OrderNotFoundError("Order not found.")
        if new_status not in (OrderStatus.IN_PROGRESS, OrderStatus.DELIVERY_PENDING, OrderStatus.CANCELLED):
            raise ValueError("Restaurants can only mark orders as preparing or ready for delivery, or cancel them.")
        return self.update_order_status(order_id, new_status)

    def customer_cancel_order(self, user_id: int, order_id: int):
        order = self.order_repository.get_order_by_id(order_id)
        if order is None or order.get("customer_id") != user_id:
            raise OrderNotFoundError("Order not found.")
        if order.get("status") != OrderStatus.PENDING.value:
            raise ValueError("Orders can only be cancelled before the restaurant starts preparing them.")
        return self.update_order_status(order_id, OrderStatus.CANCELLED)

    def update_order_status(self, order_id: int, new_status: OrderStatus):
        order = self.order_repository.get_order_by_id(order_id)

        if order is None:
            raise OrderNotFoundError("Order not found.")

        allowed_transitions = {
            OrderStatus.PENDING: [ #pending -> in_progress
                OrderStatus.IN_PROGRESS,
                OrderStatus.CANCELLED
            ],
            OrderStatus.IN_PROGRESS: [ #in_progress -> delivery_pending
                OrderStatus.DELIVERY_PENDING,
                OrderStatus.CANCELLED
            ],
            OrderStatus.DELIVERY_PENDING: [ #delivery_pending -> delivering
                OrderStatus.DELIVERING,
                OrderStatus.CANCELLED
            ],
            OrderStatus.DELIVERING: [ #delivering -> delivered
                OrderStatus.DELIVERED
            ],
            OrderStatus.DELIVERED: [], #no transitions allowed from delivered
            OrderStatus.CANCELLED: [] #no transitions allowed from cancelled
        }

        current_status = OrderStatus(order["status"])

        if new_status not in allowed_transitions[current_status]:
            raise ValueError(
                f"Invalid status transition: {current_status} to {new_status}"
            )

        order["status"] = new_status.value

        return self.order_repository.update_order(order_id, order)