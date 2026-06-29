"""Order model module."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class OrderStatus(Enum):
    """Order lifecycle status."""

    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


@dataclass
class OrderItem:
    """Represents a single item in an order."""

    product_name: str
    sku: str
    quantity: int
    unit_price: float

    def __post_init__(self):
        if self.quantity <= 0:
            raise ValueError("Quantity must be positive")
        if self.unit_price < 0:
            raise ValueError("Unit price cannot be negative")

    @property
    def subtotal(self) -> float:
        """Calculate subtotal for this line item."""
        return round(self.quantity * self.unit_price, 2)


@dataclass
class Order:
    """Represents a customer order."""

    order_id: str
    customer_email: str
    items: list[OrderItem] = field(default_factory=list)
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    shipping_address: str = ""
    notes: str = ""
    tax_rate: float = 0.0

    def __post_init__(self):
        if not self.order_id:
            raise ValueError("Order ID cannot be empty")
        if not self.customer_email:
            raise ValueError("Customer email cannot be empty")
        if not (0 <= self.tax_rate <= 1):
            raise ValueError("Tax rate must be between 0 and 1")

    @property
    def subtotal(self) -> float:
        """Calculate order subtotal before tax."""
        return round(sum(item.subtotal for item in self.items), 2)

    @property
    def tax_amount(self) -> float:
        """Calculate tax amount."""
        return round(self.subtotal * self.tax_rate, 2)

    @property
    def total(self) -> float:
        """Calculate order total including tax."""
        return round(self.subtotal + self.tax_amount, 2)

    @property
    def item_count(self) -> int:
        """Total number of items in the order."""
        return sum(item.quantity for item in self.items)

    def add_item(self, item: OrderItem) -> None:
        """Add an item to the order."""
        if self.status != OrderStatus.PENDING:
            raise ValueError("Cannot modify a non-pending order")
        for existing in self.items:
            if existing.sku == item.sku:
                existing.quantity += item.quantity
                return
        self.items.append(item)

    def remove_item(self, sku: str) -> None:
        """Remove an item from the order by SKU."""
        if self.status != OrderStatus.PENDING:
            raise ValueError("Cannot modify a non-pending order")
        self.items = [item for item in self.items if item.sku != sku]

    def confirm(self) -> None:
        """Confirm the order."""
        if self.status != OrderStatus.PENDING:
            raise ValueError("Only pending orders can be confirmed")
        if not self.items:
            raise ValueError("Cannot confirm an empty order")
        if not self.shipping_address:
            raise ValueError("Shipping address is required")
        self.status = OrderStatus.CONFIRMED

    def ship(self) -> None:
        """Mark order as shipped."""
        if self.status != OrderStatus.CONFIRMED:
            raise ValueError("Only confirmed orders can be shipped")
        self.status = OrderStatus.SHIPPED

    def deliver(self) -> None:
        """Mark order as delivered."""
        if self.status != OrderStatus.SHIPPED:
            raise ValueError("Only shipped orders can be delivered")
        self.status = OrderStatus.DELIVERED

    def cancel(self) -> None:
        """Cancel the order."""
        if self.status in (OrderStatus.DELIVERED, OrderStatus.REFUNDED):
            raise ValueError("Cannot cancel a delivered or refunded order")
        self.status = OrderStatus.CANCELLED

    def refund(self) -> None:
        """Refund the order."""
        if self.status not in (OrderStatus.DELIVERED, OrderStatus.CONFIRMED, OrderStatus.SHIPPED):
            raise ValueError("Can only refund confirmed, shipped, or delivered orders")
        self.status = OrderStatus.REFUNDED

    def to_dict(self) -> dict:
        """Serialize order to a dictionary."""
        return {
            "order_id": self.order_id,
            "customer_email": self.customer_email,
            "items": [
                {
                    "product_name": item.product_name,
                    "sku": item.sku,
                    "quantity": item.quantity,
                    "unit_price": item.unit_price,
                    "subtotal": item.subtotal,
                }
                for item in self.items
            ],
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "shipping_address": self.shipping_address,
            "notes": self.notes,
            "subtotal": self.subtotal,
            "tax_amount": self.tax_amount,
            "total": self.total,
        }
