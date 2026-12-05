import json
from datetime import UTC, datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError
from app.repositories.order_repository import OrderRepository
from app.services.order_service import (
    OrderNotFoundError,
    OrderPricer,
    OrderService,
    RestaurantAvailability,
)
from app.schemas.order import OrderStatus
from tests.routes.test_order_routes import make_order


@pytest.fixture
def user():
    return {
        "id": 1,
        "role": "customer",
        "firstname": "Brady",
        "lastname": "Bracken",
        "email": "brady@example.com",
        "phone": "2508638425",
        "address": {
            "street": "613 Clifton Court",
            "city": "Kelowna",
            "province": "BC",
            "postalcode": "V1V0B7",
        },
        "is_active": True,
        "cart": {
            "items": [
                {"item_id": 1, "restaurant_id": 1, "quantity": 2},
                {"item_id": 2, "restaurant_id": 1, "quantity": 1},
            ]
        },
    }


@pytest.fixture
def restaurant():
    return {
        "id": 1,
        "name": "Example Restaurant",
        "menu": [
            {
                "id": 1,
                "name": "First Item",
                "price": 8.49,
                "availability": True,
                "active": True,
            },
            {
                "id": 2,
                "name": "Second Item",
                "price": 9.79,
                "availability": True,
                "active": True,
            },
        ],
    }


@pytest.fixture
def cart():
    return SimpleNamespace(
        items=[
            SimpleNamespace(
                item_id=1,
                restaurant_id=1,
                quantity=2,
            ),
            SimpleNamespace(
                item_id=2,
                restaurant_id=1,
                quantity=1,
            ),
        ]
    )


@pytest.fixture
def service(user, restaurant, cart):
    user_repo = MagicMock()
    user_repo.get_user_by_id.return_value = user

    restaurant_repo = MagicMock()
    restaurant_repo.get_restaurant_by_id.return_value = restaurant

    order_repo = MagicMock()

    # Simulate the repository assigning an ID and saving the order.
    def create_order_side_effect(order):
        order["id"] = 1
        return order

    order_repo.create_order.side_effect = create_order_side_effect

    cart_service = MagicMock()
    cart_service.get_cart.return_value = cart

    return OrderService(
        user_repository=user_repo,
        restaurant_repository=restaurant_repo,
        order_repository=order_repo,
        cart_service=cart_service,
    )


class TestCheckout:
    def test_checkout_creates_order(self, service):
        order = service.checkout(1)

        assert order["id"] == 1
        assert order["customer_id"] == 1
        assert order["restaurant_id"] == 1
        assert order["status"] == "pending"


    def test_checkout_calculates_correct_total(self, service):
        order = service.checkout(1)

        # 2 x $8.49 + 1 x $9.79 = $26.77 subtotal
        # GST (5%) = $1.34, PST (7%) = $1.87, Service (10%) = $2.68
        # Total = $32.66
        assert order["subtotal"] == 26.77
        assert round(order["gst"], 2) == 1.34
        assert round(order["pst"], 2) == 1.87
        assert round(order["service_charge"], 2) == 2.68
        assert round(order["total_price"], 2) == 32.66


    def test_checkout_rounds_half_cent_price_up(self, service, cart):
        service.restaurant_repository.get_restaurant_by_id.return_value["menu"][0]["price"] = 1.005
        cart.items = [
            SimpleNamespace(item_id=1, restaurant_id=1, quantity=1)
        ]

        order = service.checkout(1)

        assert order["items"][0]["price"] == 1.01
        assert order["subtotal"] == 1.01
        assert order["gst"] == 0.05
        assert order["pst"] == 0.07
        assert order["service_charge"] == 0.10
        assert order["total_price"] == 1.23


    def test_checkout_saves_item_snapshots(self, service):
        order = service.checkout(1)

        assert order["items"] == [
            {
                "item_id": 1,
                "name": "First Item",
                "price": 8.49,
                "quantity": 2,
            },
            {
                "item_id": 2,
                "name": "Second Item",
                "price": 9.79,
                "quantity": 1,
            },
        ]


    def test_checkout_includes_customer_details(self, service):
        order = service.checkout(1)

        assert order["customer_details"]["firstname"] == "Brady"
        assert order["customer_details"]["lastname"] == "Bracken"
        assert order["customer_details"]["email"] == "brady@example.com"
        assert order["customer_details"]["address"]["city"] == "Kelowna"

    def test_checkout_without_phone(self, service, user):
        del user["phone"]

        order = service.checkout(1)

        assert order["customer_details"]["phone"] is None


    def test_checkout_sets_pending_status(self, service):
        order = service.checkout(1)

        assert order["status"] == "pending"


    def test_checkout_sets_created_at(self, service):
        order = service.checkout(1)

        assert "created_at" in order
        assert order["created_at"] is not None


    def test_checkout_no_cart(self, service):
        service.user_repository.get_user_by_id.return_value["cart"] = None

        with pytest.raises(ValueError, match="has no cart"):
            service.checkout(1)


    def test_checkout_empty_cart(self, service):
        service.cart_service.get_cart.return_value.items = []

        with pytest.raises(ValueError, match="empty cart"):
            service.checkout(1)


    def test_checkout_uses_current_menu_prices(self, service):
        restaurant = service.restaurant_repository.get_restaurant_by_id.return_value

        # Simulate the price changing after the item was added to the cart.
        restaurant["menu"][0]["price"] = 10.00

        order = service.checkout(1)

        # 2 x $10.00 + 1 x $9.79 = $29.79 subtotal
        # GST (5%) = $1.49, PST (7%) = $2.09, Service (10%) = $2.98
        # Total = $36.35
        assert order["subtotal"] == 29.79
        assert round(order["gst"], 2) == 1.49
        assert round(order["pst"], 2) == 2.09
        assert round(order["service_charge"], 2) == 2.98
        assert round(order["total_price"], 2) == 36.35

        assert order["items"][0]["price"] == 10.00


class TestCustomerErrors:
    def test_checkout_customer_not_found(self, service):
        service.user_repository.get_user_by_id.return_value = None

        with pytest.raises(ValueError, match="does not exist"):
            service.checkout(999)


    def test_checkout_inactive_customer(self, service):
        service.user_repository.get_user_by_id.return_value["is_active"] = False

        with pytest.raises(ValueError, match="is not active"):
            service.checkout(1)

    def test_checkout_rejects_non_customer(self, service):
        service.user_repository.get_user_by_id.return_value["role"] = "restaurant"

        with pytest.raises(ValueError, match="is not a customer"):
            service.checkout(1)


class TestRestaurantErrors:
    def test_checkout_inactive_restaurant(self, service):
        restaurant = service.restaurant_repository.get_restaurant_by_id.return_value
        restaurant["is_active"] = False

        with pytest.raises(ValueError, match="is not active"):
            service.checkout(1)

    def test_checkout_rejects_restaurant_outside_hours(self, service):
        restaurant = service.restaurant_repository.get_restaurant_by_id.return_value
        restaurant["hours_of_operation"] = {
            "Monday": {"open": "09:00", "close": "17:00"}
        }

        monday_evening = datetime(2026, 11, 30, 20, 0)
        with pytest.raises(ValueError, match="currently closed"):
            service.checkout(1, now=monday_evening)

    def test_checkout_accepts_restaurant_during_hours(self, service):
        restaurant = service.restaurant_repository.get_restaurant_by_id.return_value
        restaurant["hours_of_operation"] = {
            "Monday": {"open": "09:00", "close": "17:00"}
        }

        monday_afternoon = datetime(2026, 11, 30, 12, 0)
        order = service.checkout(1, now=monday_afternoon)
        assert order["id"] == 1

class TestMenuItemErrors:
    def test_checkout_menu_item_not_found(self, service):
        restaurant = service.restaurant_repository.get_restaurant_by_id.return_value

        restaurant["menu"] = [
            item for item in restaurant["menu"]
            if item["id"] != 2
        ]

        with pytest.raises(ValueError, match="not found in restaurant"):
            service.checkout(1)


    def test_checkout_unavailable_menu_item(self, service):
        restaurant = service.restaurant_repository.get_restaurant_by_id.return_value

        restaurant["menu"][0]["availability"] = False

        with pytest.raises(ValueError, match="currently unavailable"):
            service.checkout(1)

    def test_checkout_inactive_menu_item(self, service):
        restaurant = service.restaurant_repository.get_restaurant_by_id.return_value
        restaurant["menu"][0]["active"] = False

        with pytest.raises(ValueError, match="is not active"):
            service.checkout(1)


class TestCheckoutComponents:
    @pytest.mark.parametrize(
        ("when", "expected"),
        [
            (datetime(2026, 11, 30, 1, tzinfo=UTC), False),
            (datetime(2026, 11, 30, 22, tzinfo=UTC), True),
            (datetime(2026, 12, 1, 1, 59, tzinfo=UTC), True),
            (datetime(2026, 12, 1, 2, tzinfo=UTC), False),
            (datetime(2026, 12, 1, 9, tzinfo=UTC), True),
        ],
    )
    def test_utc_schedule_intervals_across_midnight(self, when, expected):
        restaurant = {"hours_of_operation": {
            "Monday": [{"open": "22:00", "close": "02:00"}],
            "Tuesday": [{"open": "09:00", "close": "12:00"}],
        }}
        assert RestaurantAvailability.is_open(restaurant, now=when) is expected

    def test_utc_conversion_and_multiple_intervals(self):
        restaurant = {"hours_of_operation": {
            "Monday": [
                {"open": "01:00", "close": "02:00"},
                {"open": "09:00", "close": "10:00"},
            ],
        }}
        local_time = datetime(2026, 11, 29, 17, 30, tzinfo=timezone(-timedelta(hours=8)))
        assert RestaurantAvailability.is_open(restaurant, now=local_time)
        assert RestaurantAvailability.is_open(restaurant, now=datetime(2026, 11, 30, 9, 30, tzinfo=UTC))
        assert not RestaurantAvailability.is_open(restaurant, now=datetime(2026, 11, 30, 4, tzinfo=UTC))

    def test_full_day_interval_carries_into_next_week(self):
        restaurant = {"hours_of_operation": {"Sunday": [{"open": "12:00", "close": "12:00"}]}}
        assert RestaurantAvailability.is_open(restaurant, now=datetime(2026, 11, 30, 11, 59, tzinfo=UTC))
        assert not RestaurantAvailability.is_open(restaurant, now=datetime(2026, 11, 30, 12, tzinfo=UTC))

    def test_availability_supports_weekday_hours(self):
        restaurant = {
            "hours_of_operation": {
                "Monday": {"open": "09:00", "close": "17:00"}
            }
        }

        assert RestaurantAvailability.is_open(
            restaurant,
            now=datetime(2026, 11, 30, 12, 0),
        )
        assert not RestaurantAvailability.is_open(
            restaurant,
            now=datetime(2026, 11, 30, 18, 0),
        )

    def test_pricer_rejects_zero_price(self):
        cart_item = SimpleNamespace(quantity=1)
        menu_item = {"id": 1, "name": "Free Item", "price": 0}

        with pytest.raises(ValueError, match="Invalid price"):
            OrderPricer().calculate([(cart_item, menu_item)])


class TestPersistence:
    def test_invalid_order_is_not_saved_or_cleared(self, service):
        restaurant = service.restaurant_repository.get_restaurant_by_id.return_value
        restaurant["menu"][0]["name"] = None

        with pytest.raises(ValidationError, match="items.0.name"):
            service.checkout(1)

        service.order_repository.create_order.assert_not_called()
        service.cart_service.clear_cart.assert_not_called()

    def test_checkout_persists_order(self, service):
        service.checkout(1)

        service.order_repository.create_order.assert_called_once()


    def test_checkout_clears_cart_after_successful_order(self, service):
        service.checkout(1)

        service.cart_service.clear_cart.assert_called_once_with(1)


    def test_checkout_saves_order_before_clearing_cart(self, service):
        events = []

        service.order_repository.create_order.side_effect = lambda order: (
            events.append("save_order"),
            order.update({"id": 1}),
            order
        )[-1]

        service.cart_service.clear_cart.side_effect = lambda user_id: (
            events.append("clear_cart")
        )

        service.checkout(1)

        assert events == ["save_order", "clear_cart"]


    def test_checkout_does_not_clear_cart_if_order_save_fails(self, service):
        service.order_repository.create_order.side_effect = OSError(
            "Failed to save order"
        )

        with pytest.raises(OSError, match="Failed to save order"):
            service.checkout(1)

        service.cart_service.clear_cart.assert_not_called()

@pytest.fixture
def stored_orders():
    return [
        {"id": 1, "customer_id": 1, "status": "delivered", "created_at": "2026-11-01T12:00:00+00:00"},
        {"id": 2, "customer_id": 2, "status": "pending", "created_at": "2026-11-02T12:00:00+00:00"},
        {"id": 3, "customer_id": 1, "status": "pending", "created_at": "2026-11-03T12:00:00+00:00"},
    ]


@pytest.fixture
def history_service(service, stored_orders):
    repo = service.order_repository
    repo.get_orders_by_customer_id.side_effect = lambda customer_id: [
        order for order in stored_orders if order["customer_id"] == customer_id
    ]
    repo.get_order_by_id.side_effect = lambda order_id: next(
        (order for order in stored_orders if order["id"] == order_id), None
    )
    return service


class TestCustomerOrders:
    def test_lists_only_the_customers_orders(self, history_service):
        orders = history_service.get_customer_orders(1)

        assert {order["customer_id"] for order in orders} == {1}
        assert len(orders) == 2


    def test_lists_newest_first(self, history_service):
        orders = history_service.get_customer_orders(1)

        assert [order["id"] for order in orders] == [3, 1]


    def test_lists_nothing_for_customer_without_orders(self, history_service):
        assert history_service.get_customer_orders(42) == []


    def test_gets_own_order(self, history_service):
        order = history_service.get_customer_order(1, 3)

        assert order["id"] == 3
        assert order["status"] == "pending"


    def test_get_missing_order(self, history_service):
        with pytest.raises(ValueError, match="not found"):
            history_service.get_customer_order(1, 999)


    def test_get_another_customers_order(self, history_service):
        with pytest.raises(ValueError, match="not found"):
            history_service.get_customer_order(1, 2)

class TestOrderStatus:
    def test_updates_order_status(self, service):
        order = {
            "id": 1,
            "customer_id": 1,
            "status": "pending"
        }

        service.order_repository.get_order_by_id.return_value = order
        service.order_repository.update_order.return_value = {
            **order,
            "status": "in_progress"
        }

        updated_order = service.update_order_status(
            1, OrderStatus.IN_PROGRESS
        )

        assert updated_order["status"] == "in_progress"

        service.order_repository.update_order.assert_called_once()

    def test_rejects_invalid_status_transition(self, service):
        order = {
            "id": 1,
            "customer_id": 1,
            "status": "pending"
        }

        service.order_repository.get_order_by_id.return_value = order

        with pytest.raises(ValueError, match="Invalid status transition"):
            service.update_order_status(1, OrderStatus.DELIVERED)

        service.order_repository.update_order.assert_not_called()

    def test_order_not_found(self, service):
        service.order_repository.get_order_by_id.return_value = None

        with pytest.raises(ValueError, match="not found"):
            service.update_order_status(999, OrderStatus.IN_PROGRESS)

        service.order_repository.update_order.assert_not_called()

    @pytest.mark.parametrize("current_status, new_status", [
        (OrderStatus.PENDING, OrderStatus.IN_PROGRESS),
        (OrderStatus.IN_PROGRESS, OrderStatus.DELIVERY_PENDING),
        (OrderStatus.DELIVERY_PENDING, OrderStatus.DELIVERING),
        (OrderStatus.DELIVERING, OrderStatus.DELIVERED),
    ])
    def test_order_can_move_to_next_status(self, service, current_status, new_status):
        order = {
            "id": 1,
            "customer_id": 1,
            "status": current_status.value
        }
        service.order_repository.get_order_by_id.return_value = order
        service.order_repository.update_order.return_value = order

        service.update_order_status(1, new_status)

        assert order["status"] == new_status.value
        service.order_repository.update_order.assert_called_once()

    @pytest.mark.parametrize("current_status", [
        OrderStatus.PENDING,
        OrderStatus.IN_PROGRESS,
        OrderStatus.DELIVERY_PENDING,
    ])
    def test_order_can_be_cancelled(self, service, current_status):
        order = {
            "id": 1,
            "customer_id": 1,
            "status": current_status.value
        }
        service.order_repository.get_order_by_id.return_value = order
        service.order_repository.update_order.return_value = order

        service.update_order_status(1, OrderStatus.CANCELLED)

        assert order["status"] == "cancelled"
        service.order_repository.update_order.assert_called_once()

    @pytest.mark.parametrize("current_status, new_status", [
        (OrderStatus.IN_PROGRESS, OrderStatus.PENDING),
        (OrderStatus.DELIVERY_PENDING, OrderStatus.IN_PROGRESS),
        (OrderStatus.DELIVERING, OrderStatus.DELIVERY_PENDING),
        (OrderStatus.DELIVERED, OrderStatus.DELIVERING),
    ])
    def test_order_cannot_go_backwards(self, service, current_status, new_status):
        order = {
            "id": 1,
            "customer_id": 1,
            "status": current_status.value
        }
        service.order_repository.get_order_by_id.return_value = order

        with pytest.raises(ValueError, match="Invalid status transition"):
            service.update_order_status(1, new_status)

        service.order_repository.update_order.assert_not_called()

    @pytest.mark.parametrize("current_status", [
        OrderStatus.DELIVERING,
        OrderStatus.DELIVERED,
    ])
    def test_order_cannot_be_cancelled_after_delivery_starts(
        self, service, current_status
    ):
        order = {
            "id": 1,
            "customer_id": 1,
            "status": current_status.value
        }
        service.order_repository.get_order_by_id.return_value = order

        with pytest.raises(ValueError, match="Invalid status transition"):
            service.update_order_status(1, OrderStatus.CANCELLED)

        service.order_repository.update_order.assert_not_called()


@pytest.fixture
def status_orders(tmp_path):
    statuses = ["pending", "in_progress", "delivery_pending", "delivering", "delivered", "cancelled"]
    data = [make_order(i, 1, f"2026-11-0{i}T12:00:00+00:00", s) for i, s in enumerate(statuses, start=1)]
    data.append({**make_order(7, 1, "2026-11-07T12:00:00+00:00"), "restaurant_id": 2})
    data.append(make_order(8, 2, "2026-11-08T12:00:00+00:00"))
    path = tmp_path / "orders.json"
    path.write_text(json.dumps(data))
    return OrderRepository(file_path=str(path))


@pytest.fixture
def status_service(status_orders):
    return OrderService(order_repository=status_orders, user_repository=MagicMock(), restaurant_repository=MagicMock())


class TestRestaurantUpdateOrderStatus:
    @pytest.mark.parametrize("order_id, new_status", [
        (1, OrderStatus.IN_PROGRESS), (1, OrderStatus.CANCELLED),
        (2, OrderStatus.DELIVERY_PENDING), (2, OrderStatus.CANCELLED),
        (3, OrderStatus.CANCELLED),
    ])
    def test_restaurant_moves_its_order(self, status_service, status_orders, order_id, new_status):
        order = status_service.restaurant_update_order_status(1, order_id, new_status)

        assert order["status"] == new_status.value
        assert status_orders.get_order_by_id(order_id)["status"] == new_status.value

    @pytest.mark.parametrize("order_id, new_status", [
        (3, OrderStatus.DELIVERING), (4, OrderStatus.DELIVERED), (1, OrderStatus.PENDING),
    ])
    def test_restaurant_cannot_pick_up_or_deliver(self, status_service, order_id, new_status):
        with pytest.raises(ValueError, match="Restaurants can only"):
            status_service.restaurant_update_order_status(1, order_id, new_status)

    @pytest.mark.parametrize("order_id, new_status", [
        (1, OrderStatus.DELIVERY_PENDING), (4, OrderStatus.CANCELLED),
        (5, OrderStatus.CANCELLED), (6, OrderStatus.IN_PROGRESS),
    ])
    def test_restaurant_follows_the_lifecycle(self, status_service, status_orders, order_id, new_status):
        before = status_orders.get_order_by_id(order_id)["status"]

        with pytest.raises(ValueError, match="Invalid status transition"):
            status_service.restaurant_update_order_status(1, order_id, new_status)
        assert status_orders.get_order_by_id(order_id)["status"] == before

    @pytest.mark.parametrize("order_id", [7, 999])
    def test_order_from_another_restaurant_is_not_found(self, status_service, status_orders, order_id):
        with pytest.raises(OrderNotFoundError):
            status_service.restaurant_update_order_status(1, order_id, OrderStatus.IN_PROGRESS)
        assert status_orders.get_order_by_id(7)["status"] == "pending"


class TestCustomerCancelOrder:
    def test_customer_cancels_pending_order(self, status_service, status_orders):
        order = status_service.customer_cancel_order(1, 1)

        assert order["status"] == "cancelled"
        assert status_orders.get_order_by_id(1)["status"] == "cancelled"

    @pytest.mark.parametrize("order_id", [2, 3, 4, 5, 6])
    def test_customer_cannot_cancel_after_pending(self, status_service, status_orders, order_id):
        before = status_orders.get_order_by_id(order_id)["status"]

        with pytest.raises(ValueError, match="only be cancelled before"):
            status_service.customer_cancel_order(1, order_id)
        assert status_orders.get_order_by_id(order_id)["status"] == before

    @pytest.mark.parametrize("order_id", [8, 999])
    def test_other_customers_order_is_not_found(self, status_service, status_orders, order_id):
        with pytest.raises(OrderNotFoundError):
            status_service.customer_cancel_order(1, order_id)
        assert status_orders.get_order_by_id(8)["status"] == "pending"
