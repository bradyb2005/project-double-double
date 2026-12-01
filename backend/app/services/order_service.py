import re
from datetime import UTC, datetime
from decimal import ROUND_HALF_UP, Decimal

from app.repositories.order_repository import OrderRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.repositories.user_repository import UserRepository
from app.services.cart_service import CartService

CENT = Decimal("0.01")


def money(value):
    return Decimal(str(value)).quantize(
        CENT,
        rounding=ROUND_HALF_UP
    )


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

        current = now or datetime.now().astimezone()
        weekday = current.strftime("%A").lower()
        day_hours = (
            hours.get(weekday)
            or hours.get(weekday.title())
            or hours.get(weekday[:3])
            or hours.get(weekday[:3].title())
        )
        if day_hours is None:
            return False
        if isinstance(day_hours, bool):
            return day_hours

        if isinstance(day_hours, str):
            parts = day_hours.replace(" ", "").split("-", 1)
            if len(parts) != 2:
                return False
            opening_text, closing_text = parts
        elif isinstance(day_hours, dict):
            opening_text = day_hours.get(
                "open",
                day_hours.get(
                    "opens",
                    day_hours.get(
                        "opening",
                        day_hours.get("opening_time", day_hours.get("open_time", day_hours.get("start"))),
                    ),
                ),
            )
            closing_text = day_hours.get(
                "close",
                day_hours.get(
                    "closes",
                    day_hours.get(
                        "closing",
                        day_hours.get("closing_time", day_hours.get("close_time", day_hours.get("end"))),
                    ),
                ),
            )
        else:
            return False

        opening = cls.parse_clock(opening_text)
        closing = cls.parse_clock(closing_text)
        if opening is None or closing is None:
            return False

        current_minutes = current.hour * 60 + current.minute
        if closing >= opening:
            return opening <= current_minutes < closing
        return current_minutes >= opening or current_minutes < closing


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
            menu_item = next(
                (
                    item
                    for item in restaurant.get("menu", [])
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

        customer_details = {
            "firstname": user.get("firstname"),
            "lastname": user.get("lastname"),
            "email": user.get("email"),
            "phone": user.get("phone"),
            "address": user.get("address")
        }

        order = {
            "customer_id": user_id,
            "customer_details": customer_details,
            "restaurant_id": restaurant_id,
            "items": totals["items"],
            "subtotal": totals["subtotal"],
            "gst": totals["gst"],
            "pst": totals["pst"],
            "service_charge": totals["service_charge"],
            "total_price": totals["total_price"],
            "status": "pending",
            "created_at": datetime.now(UTC).isoformat()
        }

        created_order = self.order_repository.create_order(order)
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
