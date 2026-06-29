"""Product model module."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ProductStatus(Enum):
    """Product availability status."""

    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"
    OUT_OF_STOCK = "out_of_stock"


@dataclass
class Product:
    """Represents a product in the catalog."""

    name: str
    price: float
    sku: str
    description: str = ""
    quantity: int = 0
    status: ProductStatus = ProductStatus.DRAFT
    categories: list[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    discount_percent: float = 0.0

    def __post_init__(self):
        if not self.name:
            raise ValueError("Product name cannot be empty")
        if self.price < 0:
            raise ValueError("Price cannot be negative")
        if not self.sku:
            raise ValueError("SKU cannot be empty")
        if self.quantity < 0:
            raise ValueError("Quantity cannot be negative")
        if not (0 <= self.discount_percent <= 100):
            raise ValueError("Discount must be between 0 and 100")

    @property
    def discounted_price(self) -> float:
        """Calculate the price after discount."""
        return round(self.price * (1 - self.discount_percent / 100), 2)

    @property
    def is_available(self) -> bool:
        """Check if the product is available for purchase."""
        return self.status == ProductStatus.ACTIVE and self.quantity > 0

    def add_category(self, category: str) -> None:
        """Add a category to the product."""
        if not category:
            raise ValueError("Category cannot be empty")
        if category not in self.categories:
            self.categories.append(category)

    def remove_category(self, category: str) -> None:
        """Remove a category from the product."""
        if category in self.categories:
            self.categories.remove(category)

    def update_quantity(self, amount: int) -> None:
        """Update quantity by a relative amount (positive or negative)."""
        new_quantity = self.quantity + amount
        if new_quantity < 0:
            raise ValueError("Quantity cannot go below zero")
        self.quantity = new_quantity
        if self.quantity == 0 and self.status == ProductStatus.ACTIVE:
            self.status = ProductStatus.OUT_OF_STOCK

    def activate(self) -> None:
        """Set product status to active."""
        if self.quantity == 0:
            raise ValueError("Cannot activate product with zero quantity")
        self.status = ProductStatus.ACTIVE

    def archive(self) -> None:
        """Archive the product."""
        self.status = ProductStatus.ARCHIVED

    def apply_discount(self, percent: float) -> None:
        """Apply a discount percentage."""
        if not (0 <= percent <= 100):
            raise ValueError("Discount must be between 0 and 100")
        self.discount_percent = percent

    def to_dict(self) -> dict:
        """Serialize product to a dictionary."""
        return {
            "name": self.name,
            "price": self.price,
            "sku": self.sku,
            "description": self.description,
            "quantity": self.quantity,
            "status": self.status.value,
            "categories": self.categories.copy(),
            "created_at": self.created_at.isoformat(),
            "discount_percent": self.discount_percent,
            "discounted_price": self.discounted_price,
        }
