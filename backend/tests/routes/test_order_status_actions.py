import json

import pytest
from app.main import app
from app.repositories.order_repository import OrderRepository
from app.routes.orders import get_order_service
from app.services.order_service import OrderService
from fastapi import status
from tests.routes.test_order_routes import make_order


@pytest.fixture
def order_repository(tmp_path):
    data = [
        make_order(1, 1, "2026-11-01T12:00:00+00:00", "pending"),
        make_order(2, 1, "2026-11-02T12:00:00+00:00", "in_progress"),
        {**make_order(3, 1, "2026-11-03T12:00:00+00:00", "pending"), "restaurant_id": 2},
        make_order(4, 2, "2026-11-04T12:00:00+00:00", "pending"),
    ]
    path = tmp_path / "orders.json"
    path.write_text(json.dumps(data))
    return OrderRepository(file_path=str(path))


@pytest.fixture(autouse=True)
def setup(order_repository, user_repository, restaurant_repository):
    service = OrderService(
        user_repository=user_repository,
        restaurant_repository=restaurant_repository,
        order_repository=order_repository,
    )
    app.dependency_overrides[get_order_service] = lambda: service
    yield
    app.dependency_overrides.pop(get_order_service, None)


@pytest.fixture
def owner_headers(auth_headers, user_repository):
    user_repository.update_user(1, {"role": "restaurant", "restaurant_id": 1})
    return auth_headers


def put_status(client, restaurant_id, order_id, new_status, headers=None):
    return client.put(
        f"/restaurants/{restaurant_id}/orders/{order_id}/status",
        json={"status": new_status},
        headers=headers,
    )


class TestRestaurantOrderStatusRoute:
    def test_requires_authentication(self, client):
        assert put_status(client, 1, 1, "in_progress").status_code == status.HTTP_401_UNAUTHORIZED

    def test_rejects_customer(self, client, auth_headers):
        assert put_status(client, 1, 1, "in_progress", auth_headers).status_code == status.HTTP_403_FORBIDDEN

    def test_rejects_another_restaurants_owner(self, client, owner_headers, order_repository):
        response = put_status(client, 2, 3, "in_progress", owner_headers)

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert order_repository.get_order_by_id(3)["status"] == "pending"

    def test_owner_marks_order_preparing(self, client, owner_headers, order_repository):
        response = put_status(client, 1, 1, "in_progress", owner_headers)

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["status"] == "in_progress"
        assert order_repository.get_order_by_id(1)["status"] == "in_progress"

    def test_owner_marks_order_ready_for_delivery(self, client, owner_headers, order_repository):
        response = put_status(client, 1, 2, "delivery_pending", owner_headers)

        assert response.status_code == status.HTTP_200_OK
        assert order_repository.get_order_by_id(2)["status"] == "delivery_pending"

    def test_owner_cancels_order(self, client, owner_headers, order_repository):
        response = put_status(client, 1, 2, "cancelled", owner_headers)

        assert response.status_code == status.HTTP_200_OK
        assert order_repository.get_order_by_id(2)["status"] == "cancelled"

    def test_admin_can_update_any_restaurants_order(self, client, auth_headers, user_repository, order_repository):
        user_repository.update_user(1, {"role": "admin"})

        response = put_status(client, 2, 3, "in_progress", auth_headers)

        assert response.status_code == status.HTTP_200_OK
        assert order_repository.get_order_by_id(3)["status"] == "in_progress"

    @pytest.mark.parametrize("order_id, new_status", [(2, "delivering"), (1, "delivery_pending")])
    def test_disallowed_change_returns_400(self, client, owner_headers, order_repository, order_id, new_status):
        before = order_repository.get_order_by_id(order_id)["status"]

        response = put_status(client, 1, order_id, new_status, owner_headers)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert order_repository.get_order_by_id(order_id)["status"] == before

    @pytest.mark.parametrize("order_id", [3, 999])
    def test_order_not_in_this_restaurant_returns_404(self, client, owner_headers, order_id):
        assert put_status(client, 1, order_id, "in_progress", owner_headers).status_code == status.HTTP_404_NOT_FOUND


class TestCustomerCancelRoute:
    def test_requires_authentication(self, client):
        assert client.put("/users/1/orders/1/cancel").status_code == status.HTTP_401_UNAUTHORIZED

    def test_rejects_other_users_path(self, client, auth_headers, order_repository):
        response = client.put("/users/2/orders/4/cancel", headers=auth_headers)

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert order_repository.get_order_by_id(4)["status"] == "pending"

    def test_customer_cancels_own_pending_order(self, client, auth_headers, order_repository):
        response = client.put("/users/1/orders/1/cancel", headers=auth_headers)

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["status"] == "cancelled"
        assert order_repository.get_order_by_id(1)["status"] == "cancelled"

    def test_cannot_cancel_once_preparing(self, client, auth_headers, order_repository):
        response = client.put("/users/1/orders/2/cancel", headers=auth_headers)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert order_repository.get_order_by_id(2)["status"] == "in_progress"

    @pytest.mark.parametrize("order_id", [4, 999])
    def test_other_customers_order_returns_404(self, client, auth_headers, order_repository, order_id):
        assert client.put(f"/users/1/orders/{order_id}/cancel", headers=auth_headers).status_code == status.HTTP_404_NOT_FOUND
        assert order_repository.get_order_by_id(4)["status"] == "pending"
