import re

from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.menu_item import ItemCreate, ItemUpdate
from app.schemas.restaurant import (
    RestaurantCreate,
    RestaurantFilter,
    RestaurantUpdate,
)


class RestaurantService:
    def __init__(self):
        self.repository = RestaurantRepository()

    def fetch_restaurant_list(self):
        return self.repository.get_all_restaurants()

    def fetch_all_restaurant_names(self):
        return self.repository.get_all_restaurant_names()

    def validate_restaurant_data(self, data: RestaurantCreate) -> None:
        # 1. Non-optional attributes not empty[cite: 2]
        required_strings = [
            data.name,
            data.address,
            data.postalcode,
            data.location.city,
            data.location.province,
        ]
        if any(not s or not str(s).strip() for s in required_strings):
            raise ValueError("Non-optional fields cannot be empty")

        # The below regex just means the phone number be ###-###-#### or ##########.
        phone_pattern = r"^(\d{3}-\d{3}-\d{4}|\d{10})$"
        if data.phone is not None and (
            not data.phone.strip() or not re.match(phone_pattern, data.phone.strip())
        ):
            raise ValueError("Invalid phone number format. Must be ###-###-#### or ##########")

        # Strip spaces and convert to uppercase for postal code validation
        cleaned_postal = data.postalcode.replace(" ", "").upper()
        # The below regex checks for the Canadian postal code format: letter-number-letter-number-letter-number.
        postal_pattern = r"^[A-Z]\d[A-Z]\d[A-Z]\d$"
        if not re.match(postal_pattern, cleaned_postal):
            raise ValueError("Invalid postal code format. Must alternate letter and number")

    def validate_phone_postal(self, data: RestaurantUpdate) -> None:
        # The below regex just means the phone number be ###-###-#### or ##########.
        phone_pattern = r"^(\d{3}-\d{3}-\d{4}|\d{10})$"
        if data.phone is not None and (
            not data.phone.strip() or not re.match(phone_pattern, data.phone.strip())
        ):
            raise ValueError("Invalid phone number format. Must be ###-###-#### or ##########")

        # Strip spaces and convert to uppercase for postal code validation
        if data.postalcode is not None:
            cleaned_postal = data.postalcode.replace(" ", "").upper()
            # The below regex checks for the Canadian postal code format: letter-number-letter-number-letter-number.
            postal_pattern = r"^[A-Z]\d[A-Z]\d[A-Z]\d$"
            if not re.match(postal_pattern, cleaned_postal):
                raise ValueError("Invalid postal code format. Must alternate letter and number")

    def create_restaurant(self, restaurant: RestaurantCreate):
        self.validate_restaurant_data(restaurant)
        restaurants = self.repository.get_all_restaurants()

        restaurant_dict = restaurant.model_dump()
        new_id = max((r.get("id", 0) for r in restaurants), default=0) + 1
        restaurant_dict = {"id": new_id, **restaurant_dict, "menu": []}

        restaurants.append(restaurant_dict)
        self.repository.save_restaurants(restaurants)

        return restaurant_dict

    def fetch_restaurant_details(self, id: int):
        restaurant = self.repository.get_restaurant_by_id(id)
        if restaurant is None:
            raise ValueError("Restaurant not found")
        return self._flatten_menu(restaurant)

    def fetch_restaurant_menu(self, restaurant_id: int):
        restaurant = self.repository.get_restaurant_by_id(restaurant_id)
        if restaurant is None:
            raise ValueError("Restaurant not found")
        menu = restaurant.get("menu", [])
        # Flatten the menu structure if it's grouped by category
        if (
            menu
            and isinstance(menu, list)
            and len(menu) > 0
            and isinstance(menu[0], dict)
            and "category" in menu[0]
            and "items" in menu[0]
        ):
            # New format: grouped by category
            flattened = []
            for group in menu:
                flattened.extend(group.get("items", []))
            return self._visible(flattened)
        return self._visible(menu)

    def create_menu_item(self, restaurant_id: int, item: ItemCreate):
        restaurant = self.repository.get_restaurant_by_id(restaurant_id)
        if restaurant is None:
            raise ValueError("Restaurant not found")
        
        self.validate_menu_item_data(item)

        item_dict = item.model_dump()

        menu = restaurant.get("menu", [])

        # Calculate max ID from menu (handles both grouped and flat structures)
        max_id = 0
        if menu:
            if isinstance(menu[0], dict) and "category" in menu[0] and "items" in menu[0]:
                # Grouped structure
                for group in menu:
                    for menu_item in group.get("items", []):
                        max_id = max(max_id, menu_item.get("id", 0))
            else:
                # Flat structure
                for menu_item in menu:
                    max_id = max(max_id, menu_item.get("id", 0))
        
        new_id = max_id + 1
        item_dict = {"id": new_id, **item_dict}

        return self.repository.add_menu_item(restaurant_id, item_dict)

    def validate_menu_item_data(self, item):
        if item.name is not None and not item.name.strip():
            raise ValueError("Item name cannot be empty")

        if item.price is not None and item.price <= 0:
            raise ValueError("Item price must be greater than 0")

        if item.category is not None and not item.category.strip():
            raise ValueError("Category cannot be empty")

    def update_restaurant(self,restaurant_id: int, restaurant: RestaurantUpdate):
        self.validate_phone_postal(restaurant) #validate phone and postal code if changed
        restaurants = self.repository.get_all_restaurants()

        restaurant_dict = restaurant.model_dump(exclude_unset=True) #ignore missing fields

        update_data = {}
        for i, value in restaurant_dict.items():
            if isinstance(value, str) and not value.strip():
                continue

            update_data[i] = value


        #find the index by id
        for index, existing_restaurant in enumerate(restaurants):
            if existing_restaurant.get("id") == restaurant_id:
                
                #merge
                updated_restaurant = {**existing_restaurant, **update_data}
                
                restaurants[index] = updated_restaurant
                self.repository.save_restaurants(restaurants)
                # Menus saved grouped by category must be flattened to match the response model.
                return self._flatten_menu(updated_restaurant)
        #if not found by id
        raise ValueError(f"Restaurant of ID {restaurant_id} not found")

    def _flatten_menu(self, restaurant: dict) -> dict:
        """Flatten menu items from grouped-by-category format to flat list"""
        menu = restaurant.get("menu", [])
        # Check if menu is grouped by category
        if (
            menu
            and isinstance(menu, list)
            and len(menu) > 0
            and isinstance(menu[0], dict)
            and "category" in menu[0]
            and "items" in menu[0]
        ):
            # Flatten grouped structure
            flattened = []
            for group in menu:
                flattened.extend(group.get("items", []))
            restaurant_copy = restaurant.copy()
            restaurant_copy["menu"] = self._visible(flattened)
            return restaurant_copy
        return {**restaurant, "menu": self._visible(menu)}

    @staticmethod
    def _visible(items: list) -> list:
        return [item for item in items if item.get("active", True)]

    def search_and_filter_restaurants(self, filter: RestaurantFilter) -> list[dict]:
        restaurants = self.repository.get_all_restaurants()
        results = restaurants

        if filter.search:
            search_term = filter.search.strip().lower()
            results = [
                r for r in results
                if search_term in r.get("name", "").lower() 
                or search_term in r.get("cuisine", "").lower()
            ]

        if filter.cuisine:
            cuisine_term = filter.cuisine.strip().lower()
            results = [
                r for r in results
                if cuisine_term == r.get("cuisine", "").strip().lower()
            ]

        if filter.city:
            city_term = filter.city.strip().lower()
            results = [
                r for r in results
                if city_term == r.get("location", {}).get("city", "").strip().lower()
            ]

        if filter.province:
            province_term = filter.province.strip().lower()
            results = [
                r for r in results
                if province_term == r.get("location", {}).get("province", "").strip().lower()
            ]

        if filter.rating is not None:
            results = [
                r for r in results
                if r.get("rating", 0) >= filter.rating
            ]

        # Flatten menu items in each restaurant for API response
        return [self._flatten_menu(r) for r in results]

    def update_menu_item(self, restaurant_id: int, item_id: int, item: ItemUpdate):
        self.validate_menu_item_data(item)

        restaurants = self.repository.get_all_restaurants()
        restaurant = next((r for r in restaurants if r["id"] == restaurant_id), None)
        if restaurant is None:
            raise ValueError("Restaurant not found")

        item_dict = item.model_dump(exclude_unset=True)
        item_dict["id"] = item_id

        menu = restaurant.get("menu", [])
        
        # Check if menu is grouped by category
        is_grouped = menu and isinstance(menu[0], dict) and "category" in menu[0] and "items" in menu[0]
        
        if is_grouped:
            # Search in grouped structure
            for group in menu:
                for menu_item in group.get("items", []):
                    if menu_item["id"] == item_id:
                        menu_item.update(item_dict)
                        self.repository.save_restaurants(restaurants)
                        return item_dict
        else:
            # Search in flat structure
            for menu_item in menu:
                if menu_item["id"] == item_id:
                    menu_item.update(item_dict)
                    self.repository.save_restaurants(restaurants)
                    return item_dict

        raise ValueError("Menu item not found")
    
    def reorder_menu(self, restaurant_id: int, item_ids: list[int]):
        """Reorder menu items for a restaurant."""
        restaurants = self.repository.get_all_restaurants()
        restaurant = next((r for r in restaurants if r["id"] == restaurant_id), None)
        if restaurant is None:
            raise ValueError("Restaurant not found")

        menu = restaurant.get("menu", [])
        
        # Flatten if grouped by category to work with IDs
        all_items = []
        is_grouped = menu and isinstance(menu[0], dict) and "category" in menu[0] and "items" in menu[0]
        if is_grouped:
            for group in menu:
                all_items.extend(group.get("items", []))
        else:
            all_items = menu
        
        # Verify all item IDs exist
        existing_ids = {item["id"] for item in self._visible(all_items)}
        provided_ids = set(item_ids)
        
        if provided_ids != existing_ids:
            raise ValueError("Invalid item IDs provided")
        
        # Create a mapping of ID to item
        item_map = {item["id"]: item for item in all_items}
        
        # Reorder items based on provided IDs
        reordered_items = [item_map[item_id] for item_id in item_ids]
        stored_items = reordered_items + [item for item in all_items if not item.get("active", True)]
        
        # If menu was grouped, reorganize by category
        if is_grouped:
            categories_map = {}
            for item in stored_items:
                category = item.get("category", "Other")
                if category not in categories_map:
                    categories_map[category] = []
                categories_map[category].append(item)
            
            # Rebuild grouped structure
            restaurant["menu"] = [{"category": cat, "items": items} for cat, items in categories_map.items()]
        else:
            restaurant["menu"] = stored_items
        
        self.repository.save_restaurants(restaurants)
        return reordered_items

    def delete_menu_item(self, restaurant_id: int, item_id: int):
        restaurants = self.repository.get_all_restaurants()
        restaurant = next((r for r in restaurants if r["id"] == restaurant_id), None)
        if restaurant is None:
            raise ValueError("Restaurant not found")

        menu = restaurant.get("menu", [])
        is_grouped = menu and isinstance(menu[0], dict) and "category" in menu[0] and "items" in menu[0]
        items = [item for group in menu for item in group.get("items", [])] if is_grouped else menu
        menu_item = next((item for item in items if item["id"] == item_id and item.get("active", True)), None)
        if menu_item is None:
            raise ValueError("Menu item not found")

        menu_item["active"] = False
        self.repository.save_restaurants(restaurants)
        return menu_item
