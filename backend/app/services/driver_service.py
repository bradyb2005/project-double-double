from app.repositories.order_repository import OrderRepository
from app.repositories.user_repository import UserRepository
from app.schemas.order import OrderStatus


class DriverService:
    def __init__(self, user_repository=None, order_repository=None):
        self.user_repository = user_repository or UserRepository()
        self.order_repository = order_repository or OrderRepository()

    def _get_driver(self, driver_id: int):
        user = self.user_repository.get_user_by_id(driver_id)
        if user is None:
            raise ValueError(f"Driver with ID {driver_id} not found.")
        if user.get("role") != "driver":
            raise ValueError(f"User with ID {driver_id} is not a driver.")
        if not user.get("is_active", True):
            raise ValueError(f"Driver with ID {driver_id} is not active.")
        return user

    def _get_order(self, order_id: int):
        order = self.order_repository.get_order_by_id(order_id)
        if order is None:
            raise ValueError(f"Order with ID {order_id} not found.")
        return order

    def get_available_deliveries(self, driver_id: int):
        """Orders waiting for a driver, plus this driver's own active deliveries."""
        self._get_driver(driver_id)
        visible = [
            order for order in self.order_repository.get_all_orders()
            if order.get("status") == OrderStatus.DELIVERY_PENDING.value
            or (
                order.get("status") == OrderStatus.DELIVERING.value
                and order.get("driver_id") == driver_id
            )
        ]
        return sorted(
            visible,
            key=lambda order: (order.get("created_at", ""), order.get("id", 0)),
        )


    def get_delivery_history(self, driver_id: int):
        """This driver's completed deliveries, newest first."""
        self._get_driver(driver_id)
        history = [
            order for order in self.order_repository.get_all_orders()
            if order.get("status") == OrderStatus.DELIVERED.value
            and order.get("driver_id") == driver_id
        ]
        return sorted(
            history,
            key=lambda order: (order.get("created_at", ""), order.get("id", 0)),
            reverse=True,
        )


    def accept_delivery(self, driver_id: int, order_id: int):
        self._get_driver(driver_id)
        order = self._get_order(order_id)
        if order.get("status") != OrderStatus.DELIVERY_PENDING.value:
            raise ValueError(f"Order with ID {order_id} is not available for delivery.")
        order["driver_id"] = driver_id
        order["status"] = OrderStatus.DELIVERING.value
        return self.order_repository.update_order(order_id, order)

    def complete_delivery(self, driver_id: int, order_id: int):
        self._get_driver(driver_id)
        order = self._get_order(order_id)
        if order.get("driver_id") != driver_id:
            raise ValueError("You can only complete your own deliveries.")
        if order.get("status") != OrderStatus.DELIVERING.value:
            raise ValueError(f"Order with ID {order_id} is not being delivered.")
        order["status"] = OrderStatus.DELIVERED.value
        return self.order_repository.update_order(order_id, order)