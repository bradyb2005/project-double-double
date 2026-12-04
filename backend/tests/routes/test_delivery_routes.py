import json

import pytest
from app.core.security import create_access_token
from app.main import app
from app.repositories.order_repository import OrderRepository
from app.routes.deliveries import get_driver_service
from app.services.driver_service import DriverService
from fastapi import status


def make_order(order_id, order_status, driver_id=None):
    return {
        "id": order_id,
        "customer_id": 1,
        "customer_details": {"firstname": "John", "lastname": "Doe", "email": "john.doe@example.com"},
        "restaurant_id": 1,
        "items": [{"item_id": 1, "name": "Secret Burger", "price": 5.99, "quantity": 1}],
        "subtotal": 5.99,
        "gst": 0.3,
        "pst": 0.42,
        "service_charge": 0.6,
        "total_price": 7.31,
        "status": order_status,
        "driver_id": driver_id,
        "created_at": f"2026-12-01T10:0{order_id}:00Z",
    }


@pytest.fixture
def driver_headers(user_repository):
    users = user_repository.get_all_users()
    for user_id in (20, 21):
        users.append({"id": user_id, "role": "driver", "is_active": True, "firstname": "D", "lastname": str(user_id)})
    user_repository.save_users(users)
    return {
        20: {"Authorization": f"Bearer {create_access_token(20)}"},
        21: {"Authorization": f"Bearer {create_access_token(21)}"},
    }


@pytest.fixture
def delivery_orders(tmp_path):
    orders = [
        make_order(1, "pending"),
        make_order(2, "delivery_pending"),
        make_order(3, "delivering", driver_id=20),
        make_order(4, "delivering", driver_id=21),
        make_order(5, "delivered", driver_id=20),
    ]
    path = tmp_path / "delivery_orders.json"
    path.write_text(json.dumps(orders))
    return OrderRepository(file_path=str(path))


@pytest.fixture(autouse=True)
def override_driver_service(user_repository, delivery_orders):
    service = DriverService(user_repository=user_repository, order_repository=delivery_orders)
    app.dependency_overrides[get_driver_service] = lambda: service
    yield
    app.dependency_overrides.pop(get_driver_service, None)


class TestAuthorization:
    def test_requires_authentication(self, client):
        assert client.get("/users/20/deliveries").status_code == status.HTTP_401_UNAUTHORIZED

    def test_customer_cannot_use_driver_endpoints(self, client, auth_headers):
        response = client.get("/users/1/deliveries", headers=auth_headers)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_driver_cannot_use_another_drivers_endpoints(self, client, driver_headers):
        response = client.get("/users/21/deliveries", headers=driver_headers[20])
        assert response.status_code == status.HTTP_403_FORBIDDEN


class TestListDeliveries:
    def test_driver_sees_pending_and_own_deliveries_only(self, client, driver_headers):
        response = client.get("/users/20/deliveries", headers=driver_headers[20])
        assert response.status_code == status.HTTP_200_OK
        assert [order["id"] for order in response.json()] == [2, 3]

    def test_response_hides_customer_details_items_and_prices(self, client, driver_headers):
        response = client.get("/users/20/deliveries", headers=driver_headers[20])
        for order in response.json():
            assert set(order) == {"id", "restaurant_id", "status", "driver_id", "created_at"}

    def test_history_only_contains_own_completed_deliveries(self, client, driver_headers):
        response = client.get("/users/20/deliveries/history", headers=driver_headers[20])
        assert [order["id"] for order in response.json()] == [5]
        assert client.get("/users/21/deliveries/history", headers=driver_headers[21]).json() == []


class TestAcceptAndComplete:
    def test_accept_delivery(self, client, driver_headers):
        response = client.post("/users/21/deliveries/2/accept", headers=driver_headers[21])
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["driver_id"] == 21
        assert response.json()["status"] == "delivering"

    def test_cannot_accept_order_that_is_not_waiting(self, client, driver_headers):
        response = client.post("/users/20/deliveries/1/accept", headers=driver_headers[20])
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_accept_unknown_order_returns_404(self, client, driver_headers):
        response = client.post("/users/20/deliveries/999/accept", headers=driver_headers[20])
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_complete_own_delivery(self, client, driver_headers):
        response = client.post("/users/20/deliveries/3/complete", headers=driver_headers[20])
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["status"] == "delivered"

    def test_cannot_complete_another_drivers_delivery(self, client, driver_headers):
        response = client.post("/users/20/deliveries/4/complete", headers=driver_headers[20])
        assert response.status_code == status.HTTP_403_FORBIDDEN