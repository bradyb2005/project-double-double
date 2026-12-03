import pytest
from app.schemas.menu_item import ItemUpdate


class TestCreateMenuItem:
    def test_create_menu_item(self, restaurant_service, valid_menu_item_create):
       result = restaurant_service.create_menu_item(1, valid_menu_item_create)
       assert result["name"] == valid_menu_item_create.name
       assert result["price"] == valid_menu_item_create.price
       assert result["category"] == valid_menu_item_create.category

    def test_create_menu_item_invalid_price(self, restaurant_service, valid_menu_item_create):
        valid_menu_item_create.price = -1.0

        with pytest.raises(ValueError) as excinfo:
            restaurant_service.create_menu_item(1, valid_menu_item_create)
        assert "greater than 0" in str(excinfo.value)

class TestUpdateMenuItem:
    def test_update_menu_item(self, restaurant_service,valid_menu_item_create):
        created_item = restaurant_service.create_menu_item(1,valid_menu_item_create)

        updated_item_data = valid_menu_item_create.model_copy(update={"name": "Updated Name","price": 15.99})

        updated_item = restaurant_service.update_menu_item(1,created_item["id"],updated_item_data)

        assert updated_item["name"] == "Updated Name"
        assert updated_item["price"] == 15.99

    def test_update_menu_item_invalid_price(self, restaurant_service, valid_menu_item_create):
        created_item = restaurant_service.create_menu_item(1, valid_menu_item_create)

        updated_item_data = valid_menu_item_create.model_copy(update={"price": -1.0})

        with pytest.raises(ValueError) as excinfo:
            restaurant_service.update_menu_item(1, created_item["id"], updated_item_data)
        assert "greater than 0" in str(excinfo.value)

    def test_update_menu_item_second_item_actually_changes(self, restaurant_service):
        restaurant_service.update_menu_item(1, 2, ItemUpdate(price=1.23))
        menu = restaurant_service.fetch_restaurant_menu(1)
        assert menu[0]["price"] != 1.23
        assert menu[1]["price"] == 1.23

    def test_update_menu_item_works_on_non_first_restaurant(self, restaurant_service, valid_menu_item_create):
        created = restaurant_service.create_menu_item(2, valid_menu_item_create)
        updated = restaurant_service.update_menu_item(2, created["id"], ItemUpdate(price=5.55))
        assert updated["price"] == 5.55

    def test_update_menu_item_without_category_does_not_crash(self, restaurant_service):
        restaurant_service.update_menu_item(1, 1, ItemUpdate(price=9.99))
        menu = restaurant_service.fetch_restaurant_menu(1)
        assert menu[0]["price"] == 9.99
        assert menu[0]["category"]

    def test_update_menu_item_unknown_item_raises(self, restaurant_service):
        with pytest.raises(ValueError, match="Menu item not found"):
            restaurant_service.update_menu_item(1, 9999, ItemUpdate(price=1.0))

    def test_update_menu_item_unknown_restaurant_raises(self, restaurant_service):
        with pytest.raises(ValueError, match="Restaurant not found"):
            restaurant_service.update_menu_item(9999, 1, ItemUpdate(price=1.0))

    def test_new_restaurant_can_receive_menu_item(self, restaurant_service, valid_restaurant_create, valid_menu_item_create):
        new = restaurant_service.create_restaurant(valid_restaurant_create)
        assert new["menu"] == []
        item = restaurant_service.create_menu_item(new["id"], valid_menu_item_create)
        assert item["id"] == 1

class TestCreateMenuItemGroupedStructure:
    """Tests for create_menu_item with grouped-by-category menu structure"""
    
    def test_create_menu_item_in_existing_category_grouped_menu(self, restaurant_service, valid_menu_item_create):
        """Creating an item in an existing category should add it to that group"""
        # Restaurant 2 (Steve's Poké Bar) has grouped menu
        valid_menu_item_create.category = "Signature Bowls"
        
        # Get menu before
        menu_before = restaurant_service.fetch_restaurant_menu(2)
        items_in_category_before = [item for item in menu_before if item["category"] == "Signature Bowls"]
        count_before = len(items_in_category_before)
        
        # Create new item
        result = restaurant_service.create_menu_item(2, valid_menu_item_create)
        
        # Verify item was created
        assert result["category"] == "Signature Bowls"
        assert result["id"] is not None
        
        # Get menu after
        menu_after = restaurant_service.fetch_restaurant_menu(2)
        items_in_category_after = [item for item in menu_after if item["category"] == "Signature Bowls"]
        count_after = len(items_in_category_after)
        
        # Verify count increased by 1
        assert count_after == count_before + 1
    
    def test_create_menu_item_in_new_category_grouped_menu(self, restaurant_service, valid_menu_item_create):
        """Creating an item in a new category should create the category group"""
        # Restaurant 2 (Steve's Poké Bar) has grouped menu
        new_category = "New Test Category"
        valid_menu_item_create.category = new_category
        
        # Get menu before
        menu_before = restaurant_service.fetch_restaurant_menu(2)
        categories_before = {item["category"] for item in menu_before}
        
        assert new_category not in categories_before
        
        # Create new item
        result = restaurant_service.create_menu_item(2, valid_menu_item_create)
        
        # Verify item was created
        assert result["category"] == new_category
        assert result["id"] is not None
        
        # Get menu after
        menu_after = restaurant_service.fetch_restaurant_menu(2)
        categories_after = {item["category"] for item in menu_after}
        
        # Verify new category exists
        assert new_category in categories_after
    
    def test_create_menu_item_generates_unique_id_in_grouped_menu(self, restaurant_service, valid_menu_item_create):
        """Creating multiple items should generate unique IDs even with grouped structure"""
        # Restaurant 2 (Steve's Poké Bar) has grouped menu
        item1 = restaurant_service.create_menu_item(2, valid_menu_item_create)
        
        valid_menu_item_create.name = "Item 2"
        item2 = restaurant_service.create_menu_item(2, valid_menu_item_create)
        
        # IDs should be unique
        assert item1["id"] != item2["id"]
        assert item1["id"] > 0
        assert item2["id"] > 0
    
    def test_create_menu_item_flat_menu_still_works(self, restaurant_service, valid_menu_item_create):
        """Backward compatibility: creating items in flat menu structure should still work"""
        # Restaurant 1 (Burger King) might have flat menu if not yet updated
        result = restaurant_service.create_menu_item(1, valid_menu_item_create)
        
        # Verify basic properties
        assert result["id"] is not None
        assert result["name"] == valid_menu_item_create.name
        assert result["category"] == valid_menu_item_create.category
