from datetime import UTC, datetime

from app.core.security import get_password_hash
from app.repositories.user_repository import UserRepository
from app.schemas.user import User, UserCreate, UserRole, UserUpdate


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
            raise ValueError("User not found")
        if user.get("is_active") is False:
            raise ValueError("User is already deactivated")
        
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