from datetime import UTC, datetime

from app.core.security import get_password_hash
from app.repositories.user_repository import UserRepository
from app.schemas.user import AdminUserUpdate, User, UserCreate, UserRole, UserUpdate


class UserNotFoundError(ValueError):
    """Raised when a user ID does not match any user."""


def owned_restaurant_ids(user: dict) -> list[int]:
    """Every restaurant a user owns: `restaurant_id` first, then `restaurant_ids`."""
    ids = []
    for rid in [user.get("restaurant_id"), *(user.get("restaurant_ids") or [])]:
        if rid is not None and rid not in ids:
            ids.append(rid)
    return ids


def _set_owned_restaurant_ids(user: dict, ids: list[int]) -> None:
    """Stores the first ID as the primary `restaurant_id` and the rest in `restaurant_ids`."""
    user["restaurant_id"] = ids[0] if ids else None
    user["restaurant_ids"] = ids[1:]


class UserService:
    def __init__(self, user_repository: UserRepository | None = None):
        self.user_repository = user_repository or UserRepository()

    def get_all_users(self):
        return [
            User.model_validate(user).model_dump(mode="json")
            for user in self.user_repository.get_all_users()
        ]

    def create_user(self, user: UserCreate):
        if user.role == UserRole.ADMIN:
            raise ValueError("Admin role cannot be assigned during registration")

        users = self.user_repository.get_all_users()

        user_dict = user.model_dump()
        raw_password = user_dict.pop("password")
        
        user_dict["password_hash"] = get_password_hash(raw_password)
        
        new_id = max((u.get("id", 0) for u in users), default=0) + 1
        user_dict["id"] = new_id
        user_dict["created_at"] = datetime.now(UTC).isoformat()
        user_dict["last_updated"] = datetime.now(UTC).isoformat()
        user_dict = User.model_validate(user_dict).model_dump(mode="json")
        
        users.append(user_dict)
        self.user_repository.save_users(users)
        
        return user_dict

    def update_user(self, user_id: int, update_data: UserUpdate) -> dict:
        update_dict = update_data.model_dump(exclude_unset=True)
        update_dict.pop("role", None)
        updated_user = self.user_repository.update_user(user_id, update_dict)
        if updated_user is None:
            raise ValueError("User not found")
        return User.model_validate(updated_user).model_dump(mode="json")

    def deactivate_user(self, user_id: int) -> dict:
        user = self.user_repository.get_user_by_id(user_id)
        
        if user is None:
            raise UserNotFoundError("User not found")
        if user.get("is_active") is False:
            raise ValueError("User is already deactivated")
        if user.get("role") == UserRole.ADMIN.value and not any(
            u.get("id") != user_id and u.get("role") == UserRole.ADMIN.value and u.get("is_active") is not False
            for u in self.user_repository.get_all_users()
        ):
            raise ValueError("You are the only active admin, so this account cannot be deactivated")
        
        updated_user = self.user_repository.update_user(
            user_id,
            {"is_active": False},
        )
        return User.model_validate(updated_user).model_dump(mode="json")

    def view_user(self, user_id: int):
        user = self.user_repository.get_user_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        return User.model_validate(user).model_dump(mode="json")

    def admin_update_user(self, user_id: int, update_data: AdminUserUpdate, acting_user_id: int) -> dict:
        """Lets an admin change any user's details, role or active status.
        Admins cannot change their own role or deactivate themselves, so the
        system always keeps the admin who is making the change."""
        users = self.user_repository.get_all_users()
        user = next((u for u in users if u.get("id") == user_id), None)
        if user is None:
            raise UserNotFoundError("User not found")

        changes = {
            key: value
            for key, value in update_data.model_dump(mode="json", exclude_unset=True).items()
            if value is not None or key in ("phone", "address")
        }

        if user_id == acting_user_id:
            if "role" in changes and changes["role"] != user.get("role"):
                raise ValueError("You cannot change your own role")
            if changes.get("is_active") is False:
                raise ValueError("You cannot deactivate your own account")

        if "email" in changes:
            email = changes["email"].lower()
            if any(u.get("id") != user_id and str(u.get("email", "")).lower() == email for u in users):
                raise ValueError("Another account already uses that email")

        # Only restaurant accounts own restaurants, so any other role loses them.
        if changes.get("role", user.get("role")) != UserRole.RESTAURANT.value:
            _set_owned_restaurant_ids(user, [])

        user.update(changes)
        user["last_updated"] = datetime.now(UTC).isoformat()
        self.user_repository.save_users(users)
        return User.model_validate(user).model_dump(mode="json")

    def assign_restaurant_owner(self, restaurant_id: int, owner_id: int | None) -> int | None:
        """Makes `owner_id` the only owner of the restaurant, or removes its owner
        when `owner_id` is None. The owner must be an active restaurant account."""
        users = self.user_repository.get_all_users()
        owner = None
        if owner_id is not None:
            owner = next((u for u in users if u.get("id") == owner_id), None)
            if owner is None:
                raise UserNotFoundError("Owner not found")
            if owner.get("role") != UserRole.RESTAURANT.value:
                raise ValueError("Only restaurant owner accounts can own a restaurant")
            if owner.get("is_active") is False:
                raise ValueError("That account is deactivated")

        now = datetime.now(UTC).isoformat()
        for user in users:
            if user is owner:
                continue
            ids = owned_restaurant_ids(user)
            if restaurant_id in ids:
                _set_owned_restaurant_ids(user, [rid for rid in ids if rid != restaurant_id])
                user["last_updated"] = now

        if owner is not None:
            ids = owned_restaurant_ids(owner)
            if restaurant_id not in ids:
                _set_owned_restaurant_ids(owner, [*ids, restaurant_id])
                owner["last_updated"] = now

        self.user_repository.save_users(users)
        return owner_id
