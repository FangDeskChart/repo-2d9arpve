"""User model module."""

from dataclasses import dataclass, field
from datetime import datetime

from src.utils.validators import validate_email


@dataclass
class User:
    """Represents a user in the system."""

    username: str
    email: str
    first_name: str = ""
    last_name: str = ""
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.now)
    roles: list[str] = field(default_factory=list)

    def __post_init__(self):
        if not self.username:
            raise ValueError("Username cannot be empty")
        if not validate_email(self.email):
            raise ValueError(f"Invalid email: {self.email}")

    @property
    def full_name(self) -> str:
        """Return the user's full name."""
        parts = [self.first_name, self.last_name]
        return " ".join(p for p in parts if p).strip()

    @property
    def display_name(self) -> str:
        """Return display name: full name if available, else username."""
        return self.full_name or self.username

    def add_role(self, role: str) -> None:
        """Add a role to the user if not already present."""
        if not role:
            raise ValueError("Role cannot be empty")
        if role not in self.roles:
            self.roles.append(role)

    def remove_role(self, role: str) -> None:
        """Remove a role from the user."""
        if role in self.roles:
            self.roles.remove(role)

    def has_role(self, role: str) -> bool:
        """Check if user has a specific role."""
        return role in self.roles

    def deactivate(self) -> None:
        """Deactivate the user account."""
        self.is_active = False

    def activate(self) -> None:
        """Activate the user account."""
        self.is_active = True

    def to_dict(self) -> dict:
        """Serialize user to a dictionary."""
        return {
            "username": self.username,
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
            "roles": self.roles.copy(),
        }
