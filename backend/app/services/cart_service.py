from decimal import ROUND_HALF_UP, Decimal

from app.repositories.restaurant_repository import RestaurantRepository
from app.repositories.user_repository import UserRepository
from app.schemas.cart import Cart, CartItem

CENT = Decimal("0.01")


def _money(value) -> Decimal:
    """Round to cents, half up."""
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)

class CartService:
    def __init__(self, user_repository: UserRepository | None = None):
        self.user_repository = user_repository or UserRepository()
        self.restaurant_repository = RestaurantRepository()

    def calculate_cart_subtotal(self, cart: Cart) -> float:
        total = Decimal("0.00")
        if cart.items:
            restaurant_id = cart.items[0].restaurant_id
            restaurant = self.restaurant_repository.get_restaurant_by_id(restaurant_id)
        else:
            return 0.0
        for item in cart.items:
            if restaurant is None:
                raise ValueError("Restaurant not found")
            
            menu = restaurant.get("menu", [])
            menu_item = None
            
            # Check if menu is grouped by category
            if menu and isinstance(menu[0], dict) and "category" in menu[0] and "items" in menu[0]:
                # Grouped structure: search through all items in all categories
                for group in menu:
                    for it in group.get("items", []):
                        if it["id"] == item.item_id:
                            menu_item = it
                            break
                    if menu_item:
                        break
            else:
                # Flat structure: search directly
                menu_item = next((i for i in menu if i["id"] == item.item_id), None)
            
            if menu_item is None:
                raise ValueError(f"Menu item with ID {item.item_id} not found in restaurant {restaurant_id}")
            total += _money(menu_item["price"]) * item.quantity
        return float(total)

    def get_available_menu_item(self, restaurant_id: int, item_id: int) -> dict:
        restaurant = self.restaurant_repository.get_restaurant_by_id(restaurant_id)
        if restaurant is None:
            raise ValueError("Restaurant not found")
        if not restaurant.get("is_active", True):
            raise ValueError(f"Restaurant with ID {restaurant_id} is not active")
        
        menu = restaurant.get("menu", [])
        
        # Check if menu is grouped by category
        if menu and isinstance(menu[0], dict) and "category" in menu[0] and "items" in menu[0]:
            # Grouped structure: search through all items in all categories
            for group in menu:
                for item in group.get("items", []):
                    if item["id"] == item_id:
                        if not item.get("availability", True) or not item.get("active", True):
                            raise ValueError(f"Menu item with ID {item_id} is not available")
                        return item
        else:
            # Flat structure: search directly
            menu_item = next((i for i in menu if i["id"] == item_id), None)
            if menu_item is not None:
                if not menu_item.get("availability", True) or not menu_item.get("active", True):
                    raise ValueError(f"Menu item with ID {item_id} is not available")
                return menu_item
        
        raise ValueError(f"Menu item with ID {item_id} not found in restaurant {restaurant_id}")

    def require_active_user(self, user_id: int) -> None:
        user = self.user_repository.get_user_by_id(user_id)
        if user is None:
            raise ValueError("User not found")
        if not user.get("is_active", True):
            raise ValueError("Inactive customers cannot modify their cart")
          
    def get_cart(self, user_id: int) -> Cart:
        user = self.user_repository.get_user_by_id(user_id)
        if user is None:
            raise ValueError("User not found")

        cart = Cart.model_validate(user.get("cart") or {})
        items: dict[tuple[int, int], CartItem] = {}
        for item in cart.items:
            key = (item.restaurant_id, item.item_id)
            if key in items:
                items[key].quantity += item.quantity
            else:
                items[key] = item
        cart.items = list(items.values())
        return cart

    def add_to_cart(self, user_id: int, item_id: int, restaurant_id: int, quantity: int) -> Cart:
        self.require_active_user(user_id)
        cart = self.get_cart(user_id)

        if cart.items and any(item.restaurant_id != restaurant_id for item in cart.items):
            raise ValueError("Cannot add items from different restaurants to the cart")
        
        self.get_available_menu_item(restaurant_id, item_id)
        item = CartItem(item_id=item_id, restaurant_id=restaurant_id, quantity=quantity)
        existing_item = next((i for i in cart.items if i.item_id == item_id), None)
        if existing_item is not None:
            existing_item.quantity += item.quantity
        else:
            cart.items.append(item)
        cart.subtotal = self.calculate_cart_subtotal(cart)
        if self.user_repository.update_cart(user_id, cart.model_dump(mode="json")) is None:
            raise ValueError("User not found")
        return cart

    def remove_from_cart(self, user_id: int, item_id: int) -> Cart:
        self.require_active_user(user_id)        
        cart = self.get_cart(user_id)
        cart.items = [item for item in cart.items if item.item_id != item_id]
        cart.subtotal = self.calculate_cart_subtotal(cart)
        if self.user_repository.update_cart(user_id, cart.model_dump(mode="json")) is None:
            raise ValueError("User not found")
        return cart

    def update_cart_item(self, user_id: int, item_id: int, new_quantity: int) -> Cart:
        self.require_active_user(user_id)        
        cart = self.get_cart(user_id)

        for item in cart.items:
            if item.item_id == item_id:
                if new_quantity > item.quantity:
                    self.get_available_menu_item(item.restaurant_id, item.item_id)
                item.quantity = CartItem(
                    item_id=item.item_id,
                    restaurant_id=item.restaurant_id,
                    quantity=new_quantity,
                ).quantity
                break
        else:
            raise ValueError("Item not found in cart")

        cart.subtotal = self.calculate_cart_subtotal(cart)
        if self.user_repository.update_cart(user_id, cart.model_dump(mode="json")) is None:
            raise ValueError("User not found")
        return cart

    def clear_cart(self, user_id: int) -> Cart:
        self.require_active_user(user_id)
        cart = self.get_cart(user_id)
        cart.items = []
        cart.subtotal = 0.0
        if self.user_repository.update_cart(user_id, cart.model_dump(mode="json")) is None:
            raise ValueError("User not found")
        return cart