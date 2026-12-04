from app.core.security import decode_access_token
from app.repositories.user_repository import UserRepository
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer_scheme = HTTPBearer(auto_error=False)
bearer_credentials_dependency = Depends(bearer_scheme)

def get_user_repository() -> UserRepository:
    return UserRepository()

user_repository_dependency = Depends(get_user_repository)

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = bearer_credentials_dependency,
    user_repository: UserRepository = user_repository_dependency,
):
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user_id = decode_access_token(credentials.credentials)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
            headers={"WWW-Authenticate": "Bearer"},
        ) from error

    user = user_repository.get_user_by_id(user_id)
    if user is None or user.get("is_active") is False:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or inactive account",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user

current_user_dependency = Depends(get_current_user)

def require_any_role(*allowed_roles: str):
    def role_dependency(current_user=current_user_dependency):
        if current_user.get("role") not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource",
            )
        return current_user

    return role_dependency

def require_role(required_role: str):
    return require_any_role(required_role)

def require_same_user(user_id: int, current_user=current_user_dependency):
    if current_user.get("id") != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own profile",
        )
    return current_user


def _owned_restaurant_ids(user: dict) -> set[int]:
    ids: set[int] = set()
    if user.get("restaurant_id") is not None:
        ids.add(user["restaurant_id"])
    for rid in user.get("restaurant_ids") or []:
        ids.add(rid)
    return ids


def require_restaurant_creator(current_user=current_user_dependency):
    if current_user.get("role") not in ("restaurant", "admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only restaurant owners can manage restaurants",
        )
    return current_user


def require_restaurant_owner(restaurant_id: int, current_user=current_user_dependency):
    role = current_user.get("role")
    if role == "admin":
        return current_user
    if role == "restaurant":
        if restaurant_id in _owned_restaurant_ids(current_user):
            return current_user
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only manage your own restaurant",
        )
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Only restaurant owners can manage restaurants",
    )

def require_driver_self(user_id: int, current_user=current_user_dependency):
    if current_user.get("role") != "driver":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only drivers can access deliveries",
        )
    if current_user.get("id") != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own deliveries",
        )
    return current_user