from decimal import Decimal

from app.repositories.order_repository import OrderRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.order import OrderStatus
from app.schemas.user import UserRole
from app.services.order_service import money


class ReportService:
    def __init__(
        self,
        order_repository: OrderRepository | None = None,
        restaurant_repository: RestaurantRepository | None = None,
    ):
        self.order_repository = order_repository or OrderRepository()
        self.restaurant_repository = restaurant_repository or RestaurantRepository()

    @staticmethod
    def scope_for(user: dict, restaurant_id: int | None = None):
        role = user.get("role")
        if role == UserRole.ADMIN.value:
            return restaurant_id
        if role == UserRole.RESTAURANT.value:
            own_restaurant_id = user.get("restaurant_id")
            if own_restaurant_id is None:
                raise PermissionError("Restaurant account is not linked to a restaurant.")
            if restaurant_id not in (None, own_restaurant_id):
                raise PermissionError("You can only view reports for your own restaurant.")
            return own_restaurant_id
        raise PermissionError("You do not have permission to view reports.")

    def revenue(self, restaurant_id: int | None = None):
        orders = self._orders(restaurant_id)
        report = []
        for restaurant in self._restaurants(restaurant_id):
            restaurant_orders = [
                order for order in orders
                if order.get("restaurant_id") == restaurant["id"]
            ]
            total = sum((self._subtotal(order) for order in restaurant_orders), Decimal("0"))
            report.append({
                "restaurant_id": restaurant["id"],
                "restaurant_name": restaurant.get("name"),
                "order_count": len(restaurant_orders),
                "revenue": float(money(total)),
            })
        return sorted(
            report,
            key=lambda entry: (-entry["revenue"], (entry["restaurant_name"] or "").casefold()),
        )

    def popular_items(self, restaurant_id: int | None = None):
        names = {
            restaurant["id"]: restaurant.get("name")
            for restaurant in self._restaurants(restaurant_id)
        }
        totals = {}
        for order in self._orders(restaurant_id):
            order_restaurant_id = order.get("restaurant_id")
            for item in order.get("items", []):
                key = (order_restaurant_id, item.get("item_id"))
                entry = totals.setdefault(key, {
                    "restaurant_id": order_restaurant_id,
                    "restaurant_name": names.get(order_restaurant_id),
                    "item_id": item.get("item_id"),
                    "item_name": item.get("name") or "",
                    "quantity_ordered": 0,
                })
                entry["quantity_ordered"] += item.get("quantity", 0)
        return sorted(
            totals.values(),
            key=lambda entry: (
                -entry["quantity_ordered"],
                entry["item_name"].casefold(),
                entry["restaurant_id"],
                entry["item_id"],
            ),
        )

    def order_status_counts(self, restaurant_id: int | None = None):
        self._restaurants(restaurant_id)
        counts = {
            status.value: 0
            for status in OrderStatus
            if status != OrderStatus.CANCELLED
        }
        for order in self._orders(restaurant_id):
            status = order.get("status")
            counts[status] = counts.get(status, 0) + 1
        return [{"status": status, "count": count} for status, count in counts.items()]

    def _orders(self, restaurant_id: int | None):
        return [
            order for order in self.order_repository.get_all_orders()
            if order.get("status") != OrderStatus.CANCELLED.value
            and (restaurant_id is None or order.get("restaurant_id") == restaurant_id)
        ]

    def _restaurants(self, restaurant_id: int | None):
        restaurants = self.restaurant_repository.get_all_restaurants()
        if restaurant_id is None:
            return restaurants
        matches = [
            restaurant for restaurant in restaurants
            if restaurant.get("id") == restaurant_id
        ]
        if not matches:
            raise ValueError(f"Restaurant with ID {restaurant_id} not found.")
        return matches

    @staticmethod
    def _subtotal(order: dict):
        if order.get("subtotal") is not None:
            return money(order["subtotal"])
        return sum(
            (
                money(item.get("price", 0)) * item.get("quantity", 0)
                for item in order.get("items", [])
            ),
            Decimal("0"),
        )
