import json

import pytest
from app.core.security import create_access_token
from app.main import app
from app.repositories.order_repository import OrderRepository
from app.routes.orders import get_order_service
from app.services.order_service import OrderService
from fastapi import status
from tests.routes.test_order_routes import make_order

ADMIN = {"Authorization": f"Bearer {create_access_token(1)}"}


@pytest.fixture
def order_repository(tmp_path):
    statuses = ["pending", "in_progress", "delivery_pending", "delivering", "delivered", "cancelled"]
    data = [make_order(i, 1, f"2026-11-0{i}T12:00:00+00:00", s) for i, s in enumerate(statuses, start=1)]
    data[3]["driver_id"] = 9
    path = tmp_path / "orders.json"
    path.write_text(json.dumps(data))
    return OrderRepository(file_path=str(path))


@pytest.fixture(autouse=True)
def setup(order_repository, user_repository, restaurant_repository):
    user_repository.update_user(1, {"role": "admin"})
    service = OrderService(
        user_repository=user_repository,
        restaurant_repository=restaurant_repository,
        order_repository=order_repository,
    )
    app.dependency_overrides[get_order_service] = lambda: service
    yield
    app.dependency_overrides.pop(get_order_service, None)


def put_status(client, order_id, new_status, headers=ADMIN):
    return client.put(f"/admin/orders/{order_id}/status", json={"status": new_status}, headers=headers)


@pytest.mark.parametrize("order_id, new_status", [
    (1, "in_progress"), (1, "cancelled"),
    (2, "delivery_pending"), (2, "cancelled"),
    (3, "cancelled"),
    (4, "delivered"),
])
def test_admin_moves_order_along_lifecycle(client, order_repository, order_id, new_status):
    response = put_status(client, order_id, new_status)
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == new_status
    assert order_repository.get_order_by_id(order_id)["status"] == new_status


def test_delivered_order_keeps_its_driver(client, order_repository):
    put_status(client, 4, "delivered")
    assert order_repository.get_order_by_id(4)["driver_id"] == 9


@pytest.mark.parametrize("order_id, new_status", [
    (1, "delivered"),          # skips steps
    (2, "pending"),            # goes backwards
    (5, "cancelled"),          # delivered is final
    (6, "pending"),            # cancelled is final
    (4, "cancelled"),          # already with a driver
])
def test_invalid_transitions_are_rejected(client, order_repository, order_id, new_status):
    before = order_repository.get_order_by_id(order_id)["status"]
    assert put_status(client, order_id, new_status).status_code == status.HTTP_400_BAD_REQUEST
    assert order_repository.get_order_by_id(order_id)["status"] == before


def test_admin_cannot_pick_up_an_order(client):
    response = put_status(client, 3, "delivering")
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "driver" in response.json()["detail"]


def test_unknown_order_is_404(client):
    assert put_status(client, 999, "cancelled").status_code == status.HTTP_404_NOT_FOUND


def test_unknown_status_is_422(client):
    assert put_status(client, 1, "lost").status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_requires_authentication(client):
    assert client.put("/admin/orders/1/status", json={"status": "cancelled"}).status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.parametrize("role", ["customer", "restaurant", "driver"])
def test_non_admins_are_forbidden(client, user_repository, role):
    user_repository.update_user(1, {"role": role})
    assert put_status(client, 1, "cancelled").status_code == status.HTTP_403_FORBIDDEN
