import json
import os
from pathlib import Path


class RestaurantRepository:
    def __init__(self, file_path=None):
        if file_path:
            self.filePath = file_path
        else:
            base_dir = Path(__file__).resolve().parent.parent.parent
            self.filePath = base_dir / "data" / "restaurants.json"

    def get_all_restaurants(self):
        try:
            with open(self.filePath, "r") as file:
                data = json.load(file)
            return data
        except FileNotFoundError: 
            raise FileNotFoundError(f"File not found: {self.filePath}")
        except json.JSONDecodeError:
            raise ValueError(f"Error is not valid JSON: {self.filePath}")

    def save_restaurants(self, restaurants):  
        temp_path = f"{self.filePath}.tmp"  
        try:  
            with open(temp_path, "w") as file:  
                json.dump(restaurants, file, indent=4)  
            os.replace(temp_path, self.filePath)  
        except (OSError, TypeError, ValueError) as e:
            raise OSError(f"Error saving data to {self.filePath}: {e}")
        
    def get_restaurant_by_id(self, restaurant_id: int):
        restaurants = self.get_all_restaurants()
        for restaurant in restaurants:
            if restaurant.get("id") == restaurant_id:
                return restaurant
        return None

    def add_menu_item(self, restaurant_id: int, item):
        restaurants = self.get_all_restaurants()
        for restaurant in restaurants:
            if restaurant["id"] == restaurant_id:
                menu = restaurant.setdefault("menu", [])
                category = item.get("category", "Other")
                
                # Check if menu is grouped by category
                is_grouped = menu and isinstance(menu[0], dict) and "category" in menu[0] and "items" in menu[0]
                
                if is_grouped:
                    # Find or create category group
                    category_group = None
                    for group in menu:
                        if group.get("category") == category:
                            category_group = group
                            break
                    
                    if category_group is None:
                        category_group = {"category": category, "items": []}
                        menu.append(category_group)
                    
                    category_group["items"].append(item)
                else:
                    # Flat structure - just append
                    menu.append(item)
                
                self.save_restaurants(restaurants)
                return item
        return None
        
    def get_all_restaurant_names(self):
        restaurants = self.get_all_restaurants()
        return [restaurant['name'] for restaurant in restaurants]
    
