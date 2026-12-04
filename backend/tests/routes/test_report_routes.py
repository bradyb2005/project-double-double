from pathlib import Path

import pytest
from app.main import app
from app.routes.reports import get_report_service
from fastapi import status

REPORT_PATHS = ["/reports/revenue", "/reports/popular-items", "/reports/order-status"]


@pytest.fixture(autouse=True)
def override_dependency(report_service):
    app.dependency_overrides[get_report_service] = lambda: report_service
    yield
    app.dependency_overrides.pop(get_report_service, None)

@pytest.fixture
def as_admin(user_repository):
    user_repository.update_user(1, {"role": "admin"})

@pytest.fixture
def as_restaurant(user_repository):
    user_repository.update_user(1, {"role": "restaurant", "restaurant_id": 1})

class TestReportAccess:
    @pytest.mark.parametrize("path", REPORT_PATHS)
    def test_requires_authentication(self, client, path):
        response = client.get(path)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.parametrize("path", REPORT_PATHS)
    def test_rejects_customers(self, client, auth_headers, path):
        response = client.get(path, headers=auth_headers)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.parametrize("path", REPORT_PATHS)
    def test_restaurant_cannot_view_another_restaurant(self, client, auth_headers, as_restaurant, path):
        response = client.get(path, params={"restaurant_id": 2}, headers=auth_headers)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.parametrize("path", REPORT_PATHS)
    def test_unlinked_restaurant_account_is_rejected(self, client, auth_headers, user_repository, path):
        user_repository.update_user(1, {"role": "restaurant"})

        response = client.get(path, headers=auth_headers)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.parametrize("path", REPORT_PATHS)
    def test_admin_gets_404_for_missing_restaurant(self, client, auth_headers, as_admin, path):
        response = client.get(path, params={"restaurant_id": 999}, headers=auth_headers)

        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.parametrize("path", REPORT_PATHS)
    def test_reports_are_read_only(self, client, auth_headers, as_admin, report_orders_json, path):
        before = Path(report_orders_json).read_text()

        assert client.get(path, headers=auth_headers).status_code == status.HTTP_200_OK
        assert client.post(path, headers=auth_headers).status_code == status.HTTP_405_METHOD_NOT_ALLOWED
        assert Path(report_orders_json).read_text() == before

class TestRevenueReport:
    def test_admin_sees_every_restaurant(self, client, auth_headers, as_admin):
        response = client.get("/reports/revenue", headers=auth_headers)

        assert response.status_code == status.HTTP_200_OK
        assert [(row["restaurant_id"], row["revenue"]) for row in response.json()] == [
            (1, 36.98),
            (2, 0.3),
            (3, 0.0),
        ]

    def test_admin_can_pick_a_restaurant(self, client, auth_headers, as_admin):
        response = client.get("/reports/revenue", params={"restaurant_id": 2}, headers=auth_headers)

        assert [row["restaurant_id"] for row in response.json()] == [2]

    def test_restaurant_sees_only_its_own_revenue(self, client, auth_headers, as_restaurant):
        response = client.get("/reports/revenue", headers=auth_headers)

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == [
            {"restaurant_id": 1, "restaurant_name": "Test Restaurant 1", "order_count": 2, "revenue": 36.98},
        ]

class TestPopularItemsReport:
    def test_admin_sees_items_sorted_by_quantity_then_name(self, client, auth_headers, as_admin):
        response = client.get("/reports/popular-items", headers=auth_headers)

        assert response.status_code == status.HTTP_200_OK
        assert [row["item_name"] for row in response.json()] == [
            "Test Pasta",
            "Test Soup",
            "burrito",
            "Taco",
        ]

    def test_restaurant_sees_only_its_own_items(self, client, auth_headers, as_restaurant):
        response = client.get("/reports/popular-items", headers=auth_headers)

        assert {row["restaurant_id"] for row in response.json()} == {1}

class TestOrderStatusReport:
    def test_admin_sees_counts_for_every_restaurant(self, client, auth_headers, as_admin):
        response = client.get("/reports/order-status", headers=auth_headers)

        assert response.status_code == status.HTTP_200_OK
        assert {row["status"]: row["count"] for row in response.json()} == {
            "pending": 1,
            "in_progress": 1,
            "delivery_pending": 0,
            "delivering": 0,
            "delivered": 1,
        }

    def test_restaurant_sees_only_its_own_counts(self, client, auth_headers, as_restaurant):
        response = client.get("/reports/order-status", headers=auth_headers)

        counts = {row["status"]: row["count"] for row in response.json()}
        assert counts["in_progress"] == 0
        assert counts["pending"] == 1
