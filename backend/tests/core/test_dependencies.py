import pytest
from app.core.dependencies import require_any_role, require_role
from fastapi import HTTPException, status


class TestRequireAnyRole:
    @pytest.mark.parametrize("role", ["admin", "restaurant"])
    def test_allows_listed_roles(self, role):
        user = {"id": 1, "role": role}

        assert require_any_role("admin", "restaurant")(current_user=user) == user

    @pytest.mark.parametrize("role", ["customer", None])
    def test_rejects_other_roles(self, role):
        user = {"id": 1, "role": role}

        with pytest.raises(HTTPException) as error:
            require_any_role("admin", "restaurant")(current_user=user)

        assert error.value.status_code == status.HTTP_403_FORBIDDEN

class TestRequireRole:
    def test_allows_matching_role(self):
        user = {"id": 1, "role": "admin"}

        assert require_role("admin")(current_user=user) == user

    def test_rejects_other_role(self):
        user = {"id": 1, "role": "restaurant"}

        with pytest.raises(HTTPException) as error:
            require_role("admin")(current_user=user)

        assert error.value.status_code == status.HTTP_403_FORBIDDEN
