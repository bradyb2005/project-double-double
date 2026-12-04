
import json
from datetime import UTC, datetime

import pytest
from app.main import app
from app.repositories.order_repository import OrderRepository
from app.routes.login import get_login_service
from app.routes.orders import get_order_service
from app.services.login_service import LoginService
from app.services.order_service import OrderService, RestaurantAvailability
from fastapi import status


@pytest.fixture
def orders_json(tmp_path):
    """Creates a temporary JSON file for orders (starts empty)."""
    file_path = tmp_path / "orders.json"
    file_path.write_text(json.dumps([]))
    return str(file_path)


@pytest.fixture
def order_repository(orders_json):
    """Returns an OrderRepository instance using the temporary JSON file."""
    return OrderRepository(file_path=orders_json)


@pytest.fixture(autouse=True)
def override_integration_dependencies(
    order_repository, user_repository, restaurant_repository, cart_service, user_service, users_json, monkeypatch
):
    """Override dependencies to use test repositories for all integration tests."""
    import os

    from app.repositories.user_repository import UserRepository
    from app.routes.carts import get_cart_service
    from app.routes.users import get_user_service
    
    # Protect production data: prevent writes to production users.json
    save_users = UserRepository.save_users

    def save_test_users(repository, users):
        # Resolve symlinks for accurate path comparison
        actual_path = os.path.realpath(str(repository.filePath))
        expected_path = os.path.realpath(users_json)
        assert actual_path == expected_path, f"Refusing to write outside test users file: {actual_path} != {expected_path}"
        return save_users(repository, users)

    monkeypatch.setattr(UserRepository, "save_users", save_test_users)

    # Override all service dependencies to use test repositories
    app.dependency_overrides[get_user_service] = lambda: user_service
    app.dependency_overrides[get_cart_service] = lambda: cart_service
    app.dependency_overrides[get_order_service] = lambda: OrderService(
        user_repository=user_repository,
        restaurant_repository=restaurant_repository,
        order_repository=order_repository,
        cart_service=cart_service,
    )
    app.dependency_overrides[get_login_service] = lambda: LoginService(
        user_repository=user_repository
    )
    yield
    app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
def clear_user_cart_before_test(user_repository):
    """Clear the test user's cart before each test to prevent state contamination."""
    # Get all users, clear user 1's cart, and save
    users = user_repository.get_all_users()
    for user in users:
        if user.get("id") == 1:
            user["cart"] = {"items": [], "total": 0.0, "subtotal": 0.0}
    user_repository.save_users(users)
    yield


class TestIntegrationCustomerWorkflow:
    """Full integration tests demonstrating the complete customer workflow."""

    def test_saved_utc_hours_control_checkout(self, client, auth_headers, user_repository, monkeypatch):
        user_repository.update_user(1, {"role": "restaurant", "restaurant_id": 1})
        hours = {"Monday": [{"open": "22:00", "close": "02:00"}]}
        response = client.put("/restaurants/update/1", json={"hours_of_operation": hours}, headers=auth_headers)
        assert response.status_code == 200
        assert client.get("/restaurants/1").json()["hours_of_operation"] == hours
        user_repository.update_user(1, {"role": "customer", "restaurant_id": None})
        response = client.post(
            "/users/1/cart/items",
            json={"item_id": 1, "quantity": 1, "restaurant_id": 1},
            headers=auth_headers,
        )
        assert response.status_code == 200

        current = [datetime(2026, 11, 30, 21, 59, tzinfo=UTC)]
        is_open = RestaurantAvailability.is_open
        monkeypatch.setattr(
            RestaurantAvailability, "is_open",
            classmethod(lambda cls, restaurant, now=None: is_open(restaurant, now=current[0])),
        )
        response = client.post("/users/1/orders/checkout", headers=auth_headers)
        assert response.status_code == 400
        assert "closed" in response.json()["detail"]
        assert len(client.get("/users/1/cart", headers=auth_headers).json()["items"]) == 1

        current[0] = datetime(2026, 12, 1, 1, tzinfo=UTC)
        response = client.post("/users/1/orders/checkout", headers=auth_headers)
        assert response.status_code == 201
        assert client.get("/users/1/cart", headers=auth_headers).json()["items"] == []

    def test_complete_workflow_register_browse_add_checkout_order(
        self, client, user_repository, restaurant_repository, cart_service
    ):
        """
        End-to-end workflow test demonstrating the complete customer journey:
        1. Customer registration
        2. Customer login
        3. Browse restaurants
        4. Browse menu items
        5. Add items to cart
        6. View cart with calculated totals
        7. Checkout and create order
        8. Retrieve created order
        9. Verify cart was cleared
        """

        # ===== STEP 1: Register a new customer =====
        register_payload = {
            "firstname": "Alice",
            "lastname": "Smith",
            "email": "alice.smith@example.com",
            "password": "SecurePassword123!",
            "phone": "2501234567",
            "address": {
                "street": "999 Integration Lane",
                "city": "Kelowna",
                "province": "BC",
                "postalcode": "V1V1V1",
            },
        }
        response = client.post("/users", json=register_payload)
        assert response.status_code == status.HTTP_201_CREATED
        user_data = response.json()
        new_user_id = user_data["id"]
        assert user_data["firstname"] == "Alice"
        assert user_data["email"] == "alice.smith@example.com"
        assert user_data["is_active"] is True

        # ===== STEP 2: Login with the new customer =====
        login_payload = {
            "email": "alice.smith@example.com",
            "password": "SecurePassword123!",
        }
        response = client.post("/login", json=login_payload)
        assert response.status_code == status.HTTP_200_OK
        login_data = response.json()
        assert "access_token" in login_data
        auth_token = login_data["access_token"]
        auth_headers = {"Authorization": f"Bearer {auth_token}"}

        # ===== STEP 3: Browse restaurants =====
        response = client.get("/restaurants")
        assert response.status_code == status.HTTP_200_OK
        restaurants = response.json()
        assert len(restaurants) > 0
        restaurant_id = restaurants[0]["id"]
        assert restaurants[0]["name"] == "Test Restaurant 1"

        # ===== STEP 4: Get restaurant details and browse menu =====
        response = client.get(f"/restaurants/{restaurant_id}")
        assert response.status_code == status.HTTP_200_OK
        restaurant_detail = response.json()
        assert restaurant_detail["name"] == "Test Restaurant 1"

        # Fetch menu items from the dedicated menu endpoint
        response = client.get(f"/restaurants/{restaurant_id}/menu")
        assert response.status_code == status.HTTP_200_OK
        menu_items = response.json()
        assert len(menu_items) >= 2
        item_1 = menu_items[0]
        item_2 = menu_items[1]
        assert item_1["name"] == "Test Soup"
        assert item_1["price"] == 5.99
        assert item_1["availability"] is True

        # ===== STEP 5: Add items to cart =====
        # Add first item (qty 2)
        response = client.post(
            f"/users/{new_user_id}/cart/items",
            json={"item_id": item_1["id"], "quantity": 2, "restaurant_id": restaurant_id},
            headers=auth_headers,
        )
        assert response.status_code == status.HTTP_200_OK
        cart = response.json()
        assert len(cart["items"]) == 1
        assert cart["items"][0]["quantity"] == 2

        # Add second item (qty 1)
        response = client.post(
            f"/users/{new_user_id}/cart/items",
            json={"item_id": item_2["id"], "quantity": 1, "restaurant_id": restaurant_id},
            headers=auth_headers,
        )
        assert response.status_code == status.HTTP_200_OK
        cart = response.json()
        assert len(cart["items"]) == 2

        # ===== STEP 6: View current cart =====
        response = client.get(f"/users/{new_user_id}/cart", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        current_cart = response.json()
        assert len(current_cart["items"]) == 2
        assert current_cart["subtotal"] == 24.48  # (5.99*2) + (12.50*1)

        # ===== STEP 7: Checkout and create order =====
        response = client.post(f"/users/{new_user_id}/orders/checkout", headers=auth_headers)
        assert response.status_code == status.HTTP_201_CREATED
        order = response.json()
        order_id = order["id"]
        assert order["customer_id"] == new_user_id
        assert order["restaurant_id"] == restaurant_id
        assert len(order["items"]) == 2
        assert order["status"] == "pending"
        
        # Verify fee calculations: subtotal=(5.99*2)+(12.50*1)=24.48
        # GST (5%)=1.22, PST (7%)=1.71, Service (10%)=2.45, Total=29.86
        assert order["subtotal"] == 24.48
        assert round(order["gst"], 2) == 1.22
        assert round(order["pst"], 2) == 1.71
        assert round(order["service_charge"], 2) == 2.45
        assert round(order["total_price"], 2) == 29.86

        # ===== STEP 8: Retrieve the created order =====
        response = client.get(f"/users/{new_user_id}/orders/{order_id}", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        retrieved_order = response.json()
        assert retrieved_order["id"] == order_id
        assert retrieved_order["status"] == "pending"
        # Verify fees are present in retrieved order
        assert retrieved_order["subtotal"] == 24.48
        assert round(retrieved_order["total_price"], 2) == 29.86

        # ===== STEP 9: Verify cart was cleared =====
        response = client.get(f"/users/{new_user_id}/cart", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        cleared_cart = response.json()
        assert len(cleared_cart["items"]) == 0
        assert cleared_cart["subtotal"] == 0.0

    def test_workflow_add_to_cart_and_checkout(self, client, auth_headers):
        """
        Test a simpler workflow: add items to existing user's cart and checkout.
        Demonstrates basic cart operations and order creation.
        """

        # Add item to cart for user 1
        response = client.post(
            "/users/1/cart/items",
            json={"item_id": 1, "quantity": 2, "restaurant_id": 1},
            headers=auth_headers,
        )
        assert response.status_code == status.HTTP_200_OK
        cart = response.json()
        assert len(cart["items"]) == 1
        assert cart["subtotal"] == 11.98

        # Checkout and create order
        response = client.post("/users/1/orders/checkout", headers=auth_headers)
        assert response.status_code == status.HTTP_201_CREATED
        order = response.json()
        assert order["customer_id"] == 1
        assert len(order["items"]) == 1
        assert order["status"] == "pending"
        
        # Verify fee calculations: subtotal=(5.99*2)=11.98
        # GST (5%)=0.60, PST (7%)=0.84, Service (10%)=1.20, Total=14.62
        assert order["subtotal"] == 11.98
        assert round(order["gst"], 2) == 0.60
        assert round(order["pst"], 2) == 0.84
        assert round(order["service_charge"], 2) == 1.20
        assert round(order["total_price"], 2) == 14.62

        # Verify cart was cleared
        response = client.get("/users/1/cart", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        cart = response.json()
        assert len(cart["items"]) == 0

    def test_workflow_single_restaurant_requirement(self, client, auth_headers):
        """
        Test that cart enforces single-restaurant constraint.
        Attempting to add items from different restaurants should fail.
        """

        # Add item from restaurant 1
        response = client.post(
            "/users/1/cart/items",
            json={"item_id": 1, "quantity": 1, "restaurant_id": 1},
            headers=auth_headers,
        )
        assert response.status_code == status.HTTP_200_OK

        # Try to add item from restaurant 2 (should fail)
        response = client.post(
            "/users/1/cart/items",
            json={"item_id": 1, "quantity": 1, "restaurant_id": 2},
            headers=auth_headers,
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        error = response.json()
        assert "restaurant" in error["detail"].lower()
