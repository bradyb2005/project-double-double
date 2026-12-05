from app.core.dependencies import require_role, require_same_user
from app.schemas.error import ErrorResponse
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services.user_service import UserNotFoundError, UserService
from fastapi import APIRouter, Depends, HTTPException, Path, status

router = APIRouter()
UserId = Path(description="ID of the user")

def get_user_service() -> UserService:
    return UserService()

user_service_dependency = Depends(get_user_service)
admin_role_dependency = Depends(require_role("admin"))
same_user_dependency = Depends(require_same_user)

@router.get(
    "/users",
    tags=["Users"],
    summary="List all users",
    description="Returns a list of all users.",
    status_code=status.HTTP_200_OK,
    response_model=list[UserResponse],
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "model": ErrorResponse,
            "description": "User data could not be read",
        },
        status.HTTP_401_UNAUTHORIZED: {"description": "Authentication required"},
        status.HTTP_403_FORBIDDEN: {"description": "Admin role required"},
    },
)
def get_users(
    current_user=admin_role_dependency,
    user_service: UserService = user_service_dependency,
):
    return user_service.get_all_users()

@router.post(
    "/users",
    tags=["Users"],
    summary="Create a user",
    description="Creates a user with the provided details and returns it with its new ID.",
    status_code=status.HTTP_201_CREATED,
    response_model=UserResponse,
    responses={400: {"model": ErrorResponse, "description": "Invalid user details"}},
)
def create_user(user: UserCreate, user_service: UserService = user_service_dependency):
    try:
        return user_service.create_user(user)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.put(
    "/users/{user_id}",
    tags=["Users"],
    summary="Update a user",
    description="Partially updates a user: only the fields sent are changed.",
    status_code=status.HTTP_200_OK,
    response_model=UserResponse,
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponse,
            "description": "User not found",
        },
        status.HTTP_401_UNAUTHORIZED: {"description": "Authentication required"},
        status.HTTP_403_FORBIDDEN: {"description": "Own profile access required"},
    },
)
def update_user(
    update_data: UserUpdate,
    user_id: int = UserId,
    current_user=same_user_dependency,
    user_service: UserService = user_service_dependency,
):
    try:
        return user_service.update_user(user_id, update_data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

@router.put(
    "/users/{user_id}/deactivate",
    tags=["Users"],
    summary="Deactivate a user",
    description=(
        "Deactivates your own account. Deactivated users cannot log in; only an admin can reactivate them. "
        "The last active admin cannot deactivate their account."
    ),
    status_code=status.HTTP_200_OK,
    response_model=UserResponse,
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "model": ErrorResponse,
            "description": "The only active admin cannot be deactivated",
        },
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponse,
            "description": "User not found",
        },
        status.HTTP_401_UNAUTHORIZED: {"description": "Authentication required"},
        status.HTTP_403_FORBIDDEN: {"description": "Own profile access required"},
    },
)
def deactivate_user(
    user_id: int = UserId,
    current_user=same_user_dependency,
    user_service: UserService = user_service_dependency,
):
    try:
        return user_service.deactivate_user(user_id)
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.get(
    "/users/{user_id}",
    tags=["Users"],
    summary="Get user details",
    description="Returns one user's details.",
    status_code=status.HTTP_200_OK,
    response_model=UserResponse,
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponse,
            "description": "User not found",
        },
        status.HTTP_401_UNAUTHORIZED: {"description": "Authentication required"},
        status.HTTP_403_FORBIDDEN: {"description": "Own profile access required"},
    },
)
def view_user(
    user_id: int = UserId,
    current_user=same_user_dependency,
    user_service: UserService = user_service_dependency,
):
    try:
        return user_service.view_user(user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))