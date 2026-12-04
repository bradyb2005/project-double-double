import json

import pytest
from app.repositories.order_repository import OrderRepository
from app.repositories.user_repository import UserRepository
from app.services.driver_service import DriverService


def make_order(order_id, status, driver_id=None):
    return {
        "id": order_id,
        "customer_id": 1,
        "restaurant_id": 1,
        "status": status,
        "driver_id": driver_id,
        "created_at": f"2026-12-01T10:0{order_id}:00Z",
    }


@pytest.fixture
def driver_users_json(tmp_path):
    users = [
        {"id": 10, "role": "driver", "is_active": True},
        {"id": 11, "role": "driver", "is_active": True},
        {"id": 12, "role": "customer", "is_active": True},
        {"id": 13, "role": "driver", "is_active": False},
    ]
    path = tmp_path / "driver_users.json"
    path.write_text(json.dumps(users))
    return str(path)


@pytest.fixture
def driver_orders_json(tmp_path):
    orders = [
        make_order(1, "pending"),
        make_order(2, "in_progress"),
        make_order(3, "delivery_pending"),
        make_order(4, "delivery_pending"),
        make_order(5, "delivering", driver_id=10),
        make_order(6, "delivering", driver_id=11),
        make_order(7, "delivered", driver_id=10),
        make_order(8, "cancelled"),
    ]
    path = tmp_path / "driver_orders.json"
    path.write_text(json.dumps(orders))
    return str(path)


@pytest.fixture
def order_repo(driver_orders_json):
    return OrderRepository(file_path=driver_orders_json)


@pytest.fixture
def driver_service(driver_users_json, order_repo):
    return DriverService(
        user_repository=UserRepository(file_path=driver_users_json),
        order_repository=order_repo,
    )


class TestViewDeliveries:
    def test_driver_sees_delivery_pending_orders(self, driver_service):
        ids = [order["id"] for order in driver_service.get_available_deliveries(10)]
        assert 3 in ids and 4 in ids

    def test_driver_sees_own_active_delivery(self, driver_service):
        ids = [order["id"] for order in driver_service.get_available_deliveries(10)]
        assert 5 in ids

    def test_driver_does_not_see_another_drivers_delivery(self, driver_service):
        ids = [order["id"] for order in driver_service.get_available_deliveries(10)]
        assert 6 not in ids

    def test_driver_only_sees_pending_deliveries_and_own_deliveries(self, driver_service):
        ids = [order["id"] for order in driver_service.get_available_deliveries(10)]
        assert ids == [3, 4, 5]


class TestAcceptDelivery:
    def test_accept_assigns_driver_and_marks_delivering(self, driver_service, order_repo):
        order = driver_service.accept_delivery(10, 3)

        assert order["driver_id"] == 10
        assert order["status"] == "delivering"
        assert order_repo.get_order_by_id(3)["driver_id"] == 10

    def test_accepted_order_disappears_for_other_drivers(self, driver_service):
        driver_service.accept_delivery(10, 3)

        ids = [order["id"] for order in driver_service.get_available_deliveries(11)]
        assert 3 not in ids

    @pytest.mark.parametrize("order_id", [1, 2, 5, 6, 7, 8])
    def test_cannot_accept_order_that_is_not_delivery_pending(self, driver_service, order_id):
        with pytest.raises(ValueError, match="not available for delivery"):
            driver_service.accept_delivery(10, order_id)

    def test_accept_unknown_order_raises(self, driver_service):
        with pytest.raises(ValueError, match="not found"):
            driver_service.accept_delivery(10, 999)


class TestCompleteDelivery:
    def test_complete_own_delivery_marks_delivered(self, driver_service, order_repo):
        order = driver_service.complete_delivery(10, 5)

        assert order["status"] == "delivered"
        assert order_repo.get_order_by_id(5)["status"] == "delivered"

    def test_cannot_complete_another_drivers_delivery(self, driver_service, order_repo):
        with pytest.raises(ValueError, match="your own deliveries"):
            driver_service.complete_delivery(10, 6)

        assert order_repo.get_order_by_id(6)["status"] == "delivering"

    def test_cannot_complete_order_nobody_is_delivering(self, driver_service):
        with pytest.raises(ValueError, match="your own deliveries"):
            driver_service.complete_delivery(10, 3)

    def test_cannot_complete_already_delivered_order(self, driver_service):
        with pytest.raises(ValueError, match="not being delivered"):
            driver_service.complete_delivery(10, 7)

    def test_complete_unknown_order_raises(self, driver_service):
        with pytest.raises(ValueError, match="not found"):
            driver_service.complete_delivery(10, 999)


class TestDriverValidation:
    def test_unknown_user_raises(self, driver_service):
        with pytest.raises(ValueError, match="not found"):
            driver_service.get_available_deliveries(999)

    def test_non_driver_raises(self, driver_service):
        with pytest.raises(ValueError, match="not a driver"):
            driver_service.accept_delivery(12, 3)

    def test_inactive_driver_raises(self, driver_service):
        with pytest.raises(ValueError, match="not active"):
            driver_service.get_available_deliveries(13)
            
class TestDeliveryHistory:
    def test_history_only_contains_this_drivers_delivered_orders(self, driver_service):
        ids = [order["id"] for order in driver_service.get_delivery_history(10)]
        assert ids == [7]

    def test_history_is_empty_for_driver_with_no_deliveries(self, driver_service):
        assert driver_service.get_delivery_history(11) == []

    def test_completed_delivery_appears_in_history(self, driver_service):
        driver_service.complete_delivery(10, 5)
        ids = [order["id"] for order in driver_service.get_delivery_history(10)]
        assert ids == [7, 5]