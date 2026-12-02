import pytest
from app.main import app
from app.services.restaurant_service import RestaurantService


@pytest.fixture(autouse=True)
def override_dependency(restaurant_service):
    app.dependency_overrides[RestaurantService] = lambda: restaurant_service
    yield
    app.dependency_overrides.clear()

class TestGetRestaurants:
    def test_get_restaurants(self, client):
        response = client.get("/restaurants")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

class TestCreateRestaurant:
    def test_create_and_update_utc_hours(self, client, valid_restaurant_payload):
        hours = {"Monday": [{"open": "17:00", "close": "01:00"}, {"open": "03:00", "close": "04:00"}]}
        response = client.post("/restaurants", json={**valid_restaurant_payload, "hours_of_operation": hours})
        assert response.status_code == 201
        restaurant_id = response.json()["id"]
        assert response.json()["hours_of_operation"] == hours
        updated = {"Sunday": [{"open": "23:00", "close": "02:00"}]}
        response = client.put(f"/restaurants/update/{restaurant_id}", json={"hours_of_operation": updated})
        assert response.status_code == 200
        assert response.json()["hours_of_operation"] == updated
        assert client.get(f"/restaurants/{restaurant_id}").json()["hours_of_operation"] == updated

    def test_reject_invalid_utc_interval(self, client, valid_restaurant_payload):
        response = client.post("/restaurants", json={
            **valid_restaurant_payload,
            "hours_of_operation": {"Monday": [{"open": "25:00", "close": "01:00"}]},
        })
        assert response.status_code == 422

    @pytest.mark.parametrize("hours", [
        {"Funday": [{"open": "09:00", "close": "17:00"}]},
        {"Monday": {"open": "bad", "close": "17:00"}},
        {"Monday": {"open": "09:00"}},
    ])
    def test_reject_invalid_schedule(self, client, valid_restaurant_payload, hours):
        response = client.post("/restaurants", json={**valid_restaurant_payload, "hours_of_operation": hours})
        assert response.status_code == 422

    def test_create_restaurant_success(self, client, valid_restaurant_payload):
        response = client.post("/restaurants", json=valid_restaurant_payload)
        assert response.status_code == 201
        assert response.json()["name"] == valid_restaurant_payload["name"]

    def test_create_restaurant_error_400(self, client, valid_restaurant_payload):
        valid_restaurant_payload["phone"] = "invalid-phone"
        response = client.post("/restaurants", json=valid_restaurant_payload)
        assert response.status_code == 400

class TestFetchRestaurantDetails:
    def test_fetch_restaurant_details_success(self, client):
        response = client.get("/restaurants/1")
        assert response.status_code == 200

    def test_fetch_restaurant_details_error_404(self, client):
        response = client.get("/restaurants/99999")
        assert response.status_code == 404

    def test_fetch_restaurant_details_error_422(self, client):
        response = client.get("/restaurants/abc")
        assert response.status_code == 422

class TestGetMenuByRestaurant:
    def test_get_menu_by_restaurant_success(self, client):
        response = client.get("/restaurants/1/menu")
        assert response.status_code == 200
        assert len(response.json()) == 2
        assert response.json()[0]["id"] == 1
        assert response.json()[0]["name"] == "Test Soup"
        assert response.json()[0]["description"] == "A test soup"
        assert response.json()[0]["availability"] is True

    def test_get_menu_by_restaurant_empty_menu(self, client):
        response = client.get("/restaurants/2/menu")
        assert response.status_code == 200
        assert response.json() == []

    def test_get_menu_by_restaurant_error_404(self, client):
        response = client.get("/restaurants/99999/menu")
        assert response.status_code == 404
        assert response.json()["detail"] == "Restaurant not found"

    def test_get_menu_by_restaurant_error_422(self, client):
        response = client.get("/restaurants/abc/menu")
        assert response.status_code == 422

class TestFetchRestaurantNames:
    def test_fetch_restaurant_names_success(self, client):
        response = client.get("/restaurants/names")
        assert response.status_code == 200
        assert isinstance(response.json(), list)
        assert "Test Restaurant 1" in response.json()
        assert "Test Restaurant 2" in response.json()

    def test_get_restaurants_search_query(self, client):
        response = client.get("/restaurants?search=mexican")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == "Test Restaurant 2"

    def test_get_restaurants_filter_by_cuisine(self, client):
        response = client.get("/restaurants?cuisine=Italian")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert all(r["cuisine"] == "Italian" for r in data)

    def test_get_restaurants_filter_by_city(self, client):
        response = client.get("/restaurants?city=Test City")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == "Test Restaurant 1"

    def test_get_restaurants_filter_by_province(self, client):
        response = client.get("/restaurants?province=Another Province")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert all(r["location"]["province"] == "Another Province" for r in data)

    def test_get_restaurants_filter_by_rating(self, client):
        response = client.get("/restaurants?rating=4.0")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert all(r["rating"] >= 4.0 for r in data)

    def test_get_restaurants_multi_query(self, client):
        response = client.get("/restaurants?cuisine=Italian&rating=4.0")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == "Test Restaurant 1"

    def test_get_restaurants_no_match(self, client):
        response = client.get("/restaurants?search=nonexistent")
        assert response.status_code == 200
        assert response.json() == []