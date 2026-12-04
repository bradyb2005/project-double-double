import pytest
from app.core.security import create_access_token
from app.main import app
from app.services.restaurant_service import RestaurantService
from fastapi import status

from tests.conftest import TEST_PASSWORD_HASH


@pytest.fixture(autouse=True)
def override_restaurant_service(restaurant_service):
    app.dependency_overrides[RestaurantService] = lambda: restaurant_service
    yield
    app.dependency_overrides.clear()


def _user(user_id, role, email, **extra):
    return {
        "id": user_id,
        "role": role,
        "firstname": f"User{user_id}",
        "lastname": "Test",
        "email": email,
        "password_hash": TEST_PASSWORD_HASH,
        "is_active": True,
        "created_at": "2026-01-01T00:00:00Z",
        "last_updated": "2026-01-01T00:00:00Z",
        "cart": {"items": [], "total": 0.0},
        **extra,
    }


@pytest.fixture
def people(user_repository):
    """User 1 is the admin. 2 is a customer, 3 owns restaurant 1, 4 is an owner with no restaurant."""
    users = user_repository.get_all_users()
    users[0]["role"] = "admin"
    users += [
        _user(2, "customer", "customer@example.com"),
        _user(3, "restaurant", "owner@example.com", restaurant_id=1),
        _user(4, "restaurant", "spare.owner@example.com"),
    ]
    user_repository.save_users(users)
    return user_repository


def headers_for(user_id):
    return {"Authorization": f"Bearer {create_access_token(user_id)}"}


ADMIN = headers_for(1)


class TestAdminUpdateUser:
    def test_admin_changes_role_and_details(self, client, people):
        response = client.put(
            "/admin/users/2",
            json={"role": "driver", "firstname": " Dana ", "phone": "250-555-0199"},
            headers=ADMIN,
        )
        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["role"] == "driver"
        assert body["firstname"] == "Dana"
        assert body["phone"] == "2505550199"
        assert "password_hash" not in body
        assert people.get_user_by_id(2)["role"] == "driver"

    def test_admin_deactivates_and_reactivates_user(self, client, people):
        assert client.put("/admin/users/2", json={"is_active": False}, headers=ADMIN).json()["is_active"] is False
        assert client.get("/users/2", headers=headers_for(2)).status_code == status.HTTP_401_UNAUTHORIZED
        assert client.put("/admin/users/2", json={"is_active": True}, headers=ADMIN).json()["is_active"] is True

    def test_admin_can_promote_to_admin(self, client, people):
        response = client.put("/admin/users/2", json={"role": "admin"}, headers=ADMIN)
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["role"] == "admin"

    def test_changing_owner_role_removes_their_restaurants(self, client, people):
        response = client.put("/admin/users/3", json={"role": "customer"}, headers=ADMIN)
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["restaurant_id"] is None
        assert response.json()["restaurant_ids"] == []

    def test_admin_cannot_change_own_role(self, client, people):
        response = client.put("/admin/users/1", json={"role": "customer"}, headers=ADMIN)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_admin_cannot_deactivate_self(self, client, people):
        response = client.put("/admin/users/1", json={"is_active": False}, headers=ADMIN)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_admin_can_edit_own_details(self, client, people):
        response = client.put("/admin/users/1", json={"firstname": "Ada", "role": "admin"}, headers=ADMIN)
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["firstname"] == "Ada"

    def test_rejects_email_used_by_another_account(self, client, people):
        response = client.put("/admin/users/2", json={"email": "OWNER@example.com"}, headers=ADMIN)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_rejects_blank_name(self, client, people):
        response = client.put("/admin/users/2", json={"firstname": "   "}, headers=ADMIN)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    def test_unknown_user_is_404(self, client, people):
        response = client.put("/admin/users/999", json={"firstname": "X"}, headers=ADMIN)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_requires_authentication(self, client, people):
        assert client.put("/admin/users/2", json={"role": "admin"}).status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.parametrize("user_id", [2, 3])
    def test_non_admins_are_forbidden(self, client, people, user_id):
        response = client.put("/admin/users/2", json={"role": "admin"}, headers=headers_for(user_id))
        assert response.status_code == status.HTTP_403_FORBIDDEN


class TestAssignRestaurantOwner:
    def test_admin_moves_ownership_to_another_owner(self, client, people):
        response = client.put("/admin/restaurants/1/owner", json={"owner_id": 4}, headers=ADMIN)
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"restaurant_id": 1, "owner_id": 4}
        assert people.get_user_by_id(4)["restaurant_id"] == 1
        assert people.get_user_by_id(3)["restaurant_id"] is None

    def test_new_owner_can_manage_and_old_owner_cannot(self, client, people):
        client.put("/admin/restaurants/1/owner", json={"owner_id": 4}, headers=ADMIN)
        update = {"cuisine": "Fusion"}
        assert client.put("/restaurants/update/1", json=update, headers=headers_for(4)).status_code == status.HTTP_200_OK
        assert client.put("/restaurants/update/1", json=update, headers=headers_for(3)).status_code == status.HTTP_403_FORBIDDEN

    def test_admin_removes_owner(self, client, people):
        response = client.put("/admin/restaurants/1/owner", json={"owner_id": None}, headers=ADMIN)
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["owner_id"] is None
        assert people.get_user_by_id(3)["restaurant_id"] is None

    def test_second_restaurant_is_kept_alongside_the_first(self, client, people):
        client.put("/admin/restaurants/2/owner", json={"owner_id": 3}, headers=ADMIN)
        owner = people.get_user_by_id(3)
        assert owner["restaurant_id"] == 1
        assert owner["restaurant_ids"] == [2]

    def test_only_restaurant_accounts_can_own(self, client, people):
        response = client.put("/admin/restaurants/1/owner", json={"owner_id": 2}, headers=ADMIN)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_deactivated_owner_is_rejected(self, client, people):
        people.update_user(4, {"is_active": False})
        response = client.put("/admin/restaurants/1/owner", json={"owner_id": 4}, headers=ADMIN)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_unknown_restaurant_is_404(self, client, people):
        response = client.put("/admin/restaurants/999/owner", json={"owner_id": 4}, headers=ADMIN)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_unknown_owner_is_404(self, client, people):
        response = client.put("/admin/restaurants/1/owner", json={"owner_id": 999}, headers=ADMIN)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_owners_cannot_assign_themselves(self, client, people):
        response = client.put("/admin/restaurants/1/owner", json={"owner_id": 4}, headers=headers_for(4))
        assert response.status_code == status.HTTP_403_FORBIDDEN


class TestRestaurantCreationOwnership:
    def test_owner_who_creates_a_restaurant_owns_it(self, client, people, valid_restaurant_payload):
        response = client.post("/restaurants", json=valid_restaurant_payload, headers=headers_for(4))
        assert response.status_code == status.HTTP_201_CREATED
        new_id = response.json()["id"]
        assert people.get_user_by_id(4)["restaurant_id"] == new_id
        assert client.put(f"/restaurants/update/{new_id}", json={"cuisine": "Thai"}, headers=headers_for(4)).status_code == 200

    def test_existing_owner_keeps_first_restaurant_when_creating_another(self, client, people, valid_restaurant_payload):
        new_id = client.post("/restaurants", json=valid_restaurant_payload, headers=headers_for(3)).json()["id"]
        owner = people.get_user_by_id(3)
        assert owner["restaurant_id"] == 1
        assert owner["restaurant_ids"] == [new_id]

    def test_restaurant_created_by_admin_has_no_owner(self, client, people, valid_restaurant_payload):
        new_id = client.post("/restaurants", json=valid_restaurant_payload, headers=ADMIN).json()["id"]
        assert all(new_id not in [u.get("restaurant_id"), *u.get("restaurant_ids", [])] for u in people.get_all_users())

    def test_owner_cannot_manage_a_restaurant_they_did_not_create(self, client, people):
        response = client.put("/restaurants/update/2", json={"cuisine": "Thai"}, headers=headers_for(4))
        assert response.status_code == status.HTTP_403_FORBIDDEN


def test_non_string_phone_is_a_validation_error(client, people):
    response = client.put("/admin/users/2", json={"phone": 2505550199}, headers=ADMIN)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_updating_restaurant_with_grouped_menu_returns_flat_menu(client, people, restaurant_service):
    """restaurants.json stores menus grouped by category; the update response used to fail with a 500."""
    restaurants = restaurant_service.repository.get_all_restaurants()
    restaurants[0]["menu"] = [{"category": "Starters", "items": restaurants[0]["menu"]}]
    restaurant_service.repository.save_restaurants(restaurants)
    response = client.put("/restaurants/update/1", json={"cuisine": "Fusion"}, headers=ADMIN)
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["menu"][0]["name"] == "Test Soup"


class TestSelfDeactivation:
    def test_customer_deactivates_own_account(self, client, people):
        response = client.put("/users/2/deactivate", headers=headers_for(2))
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["is_active"] is False
        assert client.get("/users/2", headers=headers_for(2)).status_code == status.HTTP_401_UNAUTHORIZED

    def test_only_admin_cannot_deactivate_self(self, client, people):
        response = client.put("/users/1/deactivate", headers=ADMIN)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert people.get_user_by_id(1)["is_active"] is True

    def test_admin_can_deactivate_self_when_another_admin_is_active(self, client, people):
        client.put("/admin/users/2", json={"role": "admin"}, headers=ADMIN)
        assert client.put("/users/1/deactivate", headers=ADMIN).status_code == status.HTTP_200_OK

    def test_admin_reactivates_a_deactivated_user(self, client, people):
        client.put("/users/2/deactivate", headers=headers_for(2))
        assert client.put("/admin/users/2", json={"is_active": True}, headers=ADMIN).json()["is_active"] is True
        assert client.get("/users/2", headers=headers_for(2)).status_code == status.HTTP_200_OK
