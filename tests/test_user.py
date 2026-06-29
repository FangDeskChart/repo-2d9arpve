"""Tests for the User model."""

import pytest

from src.models.user import User


class TestUserCreation:
    def test_basic_creation(self):
        user = User(username="jdoe", email="jdoe@example.com")
        assert user.username == "jdoe"
        assert user.email == "jdoe@example.com"
        assert user.is_active is True
        assert user.roles == []

    def test_full_creation(self):
        user = User(
            username="jdoe",
            email="jdoe@example.com",
            first_name="John",
            last_name="Doe",
        )
        assert user.first_name == "John"
        assert user.last_name == "Doe"

    def test_empty_username_raises(self):
        with pytest.raises(ValueError, match="Username cannot be empty"):
            User(username="", email="jdoe@example.com")

    def test_invalid_email_raises(self):
        with pytest.raises(ValueError, match="Invalid email"):
            User(username="jdoe", email="not-an-email")


class TestUserProperties:
    def test_full_name(self):
        user = User(username="jdoe", email="j@x.com", first_name="John", last_name="Doe")
        assert user.full_name == "John Doe"

    def test_full_name_first_only(self):
        user = User(username="jdoe", email="j@x.com", first_name="John")
        assert user.full_name == "John"

    def test_full_name_empty(self):
        user = User(username="jdoe", email="j@x.com")
        assert user.full_name == ""

    def test_display_name_with_full_name(self):
        user = User(username="jdoe", email="j@x.com", first_name="John", last_name="Doe")
        assert user.display_name == "John Doe"

    def test_display_name_fallback_to_username(self):
        user = User(username="jdoe", email="j@x.com")
        assert user.display_name == "jdoe"


class TestUserRoles:
    def test_add_role(self):
        user = User(username="jdoe", email="j@x.com")
        user.add_role("admin")
        assert "admin" in user.roles

    def test_add_duplicate_role(self):
        user = User(username="jdoe", email="j@x.com")
        user.add_role("admin")
        user.add_role("admin")
        assert user.roles.count("admin") == 1

    def test_add_empty_role_raises(self):
        user = User(username="jdoe", email="j@x.com")
        with pytest.raises(ValueError, match="Role cannot be empty"):
            user.add_role("")

    def test_remove_role(self):
        user = User(username="jdoe", email="j@x.com", roles=["admin", "editor"])
        user.remove_role("admin")
        assert "admin" not in user.roles
        assert "editor" in user.roles

    def test_remove_nonexistent_role(self):
        user = User(username="jdoe", email="j@x.com")
        user.remove_role("admin")  # Should not raise

    def test_has_role(self):
        user = User(username="jdoe", email="j@x.com", roles=["admin"])
        assert user.has_role("admin") is True
        assert user.has_role("editor") is False


class TestUserActivation:
    def test_deactivate(self):
        user = User(username="jdoe", email="j@x.com")
        user.deactivate()
        assert user.is_active is False

    def test_activate(self):
        user = User(username="jdoe", email="j@x.com", is_active=False)
        user.activate()
        assert user.is_active is True


class TestUserSerialization:
    def test_to_dict(self):
        user = User(
            username="jdoe",
            email="j@x.com",
            first_name="John",
            last_name="Doe",
            roles=["admin"],
        )
        data = user.to_dict()
        assert data["username"] == "jdoe"
        assert data["email"] == "j@x.com"
        assert data["first_name"] == "John"
        assert data["last_name"] == "Doe"
        assert data["is_active"] is True
        assert data["roles"] == ["admin"]
        assert "created_at" in data

    def test_to_dict_roles_not_shared_reference(self):
        user = User(username="jdoe", email="j@x.com", roles=["admin"])
        data = user.to_dict()
        data["roles"].append("hacker")
        assert "hacker" not in user.roles
