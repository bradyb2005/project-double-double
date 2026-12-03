import json

import pytest
from app.repositories.order_repository import OrderRepository
from app.services.report_service import ReportService


@pytest.fixture
def report_orders():
    return [
        {
            "id": 1,
            "restaurant_id": 1,
            "status": "pending",
            "subtotal": 24.48,
            "total_price": 29.38,
            "items": [
                {"item_id": 1, "name": "Test Soup", "price": 5.99, "quantity": 2},
                {"item_id": 2, "name": "Test Pasta", "price": 12.50, "quantity": 1},
            ],
        },
        {
            "id": 2,
            "restaurant_id": 1,
            "status": "delivered",
            "total_price": 15.00,
            "items": [
                {"item_id": 2, "name": "Test Pasta", "price": 12.50, "quantity": 1},
            ],
        },
        {
            "id": 3,
            "restaurant_id": 1,
            "status": "cancelled",
            "subtotal": 59.90,
            "total_price": 71.88,
            "items": [
                {"item_id": 1, "name": "Test Soup", "price": 5.99, "quantity": 10},
            ],
        },
        {
            "id": 4,
            "restaurant_id": 2,
            "status": "in_progress",
            "total_price": 0.36,
            "items": [
                {"item_id": 1, "name": "Taco", "price": 0.1, "quantity": 1},
                {"item_id": 2, "name": "burrito", "price": 0.2, "quantity": 1},
            ],
        },
    ]

@pytest.fixture
def report_service(tmp_path, report_orders, restaurant_repository):
    orders_file = tmp_path / "orders.json"
    orders_file.write_text(json.dumps(report_orders))
    return ReportService(
        order_repository=OrderRepository(file_path=orders_file),
        restaurant_repository=restaurant_repository,
    )

class TestScopeFor:
    def test_admin_sees_all_restaurants(self):
        assert ReportService.scope_for({"role": "admin"}) is None

    def test_admin_can_pick_a_restaurant(self):
        assert ReportService.scope_for({"role": "admin"}, 2) == 2

    @pytest.mark.parametrize("requested_id", [None, 1])
    def test_restaurant_is_scoped_to_own_restaurant(self, requested_id):
        user = {"role": "restaurant", "restaurant_id": 1}

        assert ReportService.scope_for(user, requested_id) == 1

    def test_restaurant_cannot_view_another_restaurant(self):
        user = {"role": "restaurant", "restaurant_id": 1}

        with pytest.raises(PermissionError, match="your own restaurant"):
            ReportService.scope_for(user, 2)

    def test_unlinked_restaurant_account_is_rejected(self):
        with pytest.raises(PermissionError, match="not linked"):
            ReportService.scope_for({"role": "restaurant"})

    def test_customer_is_rejected(self):
        with pytest.raises(PermissionError, match="permission"):
            ReportService.scope_for({"role": "customer"})

class TestRevenue:
    def test_revenue_for_all_restaurants_skips_cancelled_orders(self, report_service):
        assert report_service.revenue() == [
            {"restaurant_id": 1, "restaurant_name": "Test Restaurant 1", "order_count": 2, "revenue": 36.98},
            {"restaurant_id": 2, "restaurant_name": "Test Restaurant 2", "order_count": 1, "revenue": 0.3},
            {"restaurant_id": 3, "restaurant_name": "Test Restaurant 3", "order_count": 0, "revenue": 0.0},
        ]

    def test_revenue_for_one_restaurant(self, report_service):
        assert report_service.revenue(2) == [
            {"restaurant_id": 2, "restaurant_name": "Test Restaurant 2", "order_count": 1, "revenue": 0.3},
        ]

    def test_revenue_uses_subtotal_not_total_price(self, report_service):
        assert report_service.revenue(1)[0]["revenue"] == 36.98

    def test_revenue_for_missing_restaurant_raises(self, report_service):
        with pytest.raises(ValueError, match="not found"):
            report_service.revenue(999)

class TestPopularItems:
    def test_popular_items_sorted_by_quantity_then_name(self, report_service):
        items = report_service.popular_items()

        assert [(item["item_name"], item["quantity_ordered"]) for item in items] == [
            ("Test Pasta", 2),
            ("Test Soup", 2),
            ("burrito", 1),
            ("Taco", 1),
        ]

    def test_popular_items_for_one_restaurant(self, report_service):
        items = report_service.popular_items(2)

        assert [item["item_name"] for item in items] == ["burrito", "Taco"]
        assert all(item["restaurant_name"] == "Test Restaurant 2" for item in items)

    def test_popular_items_for_missing_restaurant_raises(self, report_service):
        with pytest.raises(ValueError, match="not found"):
            report_service.popular_items(999)

class TestOrderStatusCounts:
    def test_counts_every_status_except_cancelled(self, report_service):
        assert report_service.order_status_counts() == [
            {"status": "pending", "count": 1},
            {"status": "in_progress", "count": 1},
            {"status": "delivery_pending", "count": 0},
            {"status": "delivering", "count": 0},
            {"status": "delivered", "count": 1},
        ]

    def test_counts_for_one_restaurant(self, report_service):
        counts = {entry["status"]: entry["count"] for entry in report_service.order_status_counts(1)}

        assert counts["pending"] == 1
        assert counts["delivered"] == 1
        assert counts["in_progress"] == 0

    def test_counts_for_missing_restaurant_raises(self, report_service):
        with pytest.raises(ValueError, match="not found"):
            report_service.order_status_counts(999)
