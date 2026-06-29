"""Tests for the Order model."""

import pytest

from src.models.order import Order, OrderItem, OrderStatus


class TestOrderItemCreation:
    def test_basic_creation(self):
        item = OrderItem(product_name="Widget", sku="WGT-001", quantity=2, unit_price=9.99)
        assert item.product_name == "Widget"
        assert item.sku == "WGT-001"
        assert item.quantity == 2
        assert item.unit_price == 9.99

    def test_subtotal(self):
        item = OrderItem(product_name="Widget", sku="WGT-001", quantity=3, unit_price=10.0)
        assert item.subtotal == 30.0

    def test_subtotal_rounding(self):
        item = OrderItem(product_name="Widget", sku="WGT-001", quantity=3, unit_price=3.33)
        assert item.subtotal == 9.99

    def test_zero_quantity_raises(self):
        with pytest.raises(ValueError, match="Quantity must be positive"):
            OrderItem(product_name="Widget", sku="WGT-001", quantity=0, unit_price=9.99)

    def test_negative_quantity_raises(self):
        with pytest.raises(ValueError, match="Quantity must be positive"):
            OrderItem(product_name="Widget", sku="WGT-001", quantity=-1, unit_price=9.99)

    def test_negative_price_raises(self):
        with pytest.raises(ValueError, match="Unit price cannot be negative"):
            OrderItem(product_name="Widget", sku="WGT-001", quantity=1, unit_price=-5.0)


class TestOrderCreation:
    def test_basic_creation(self):
        order = Order(order_id="ORD-001", customer_email="c@x.com")
        assert order.order_id == "ORD-001"
        assert order.customer_email == "c@x.com"
        assert order.status == OrderStatus.PENDING
        assert order.items == []

    def test_empty_order_id_raises(self):
        with pytest.raises(ValueError, match="Order ID cannot be empty"):
            Order(order_id="", customer_email="c@x.com")

    def test_empty_email_raises(self):
        with pytest.raises(ValueError, match="Customer email cannot be empty"):
            Order(order_id="ORD-001", customer_email="")

    def test_invalid_tax_rate_raises(self):
        with pytest.raises(ValueError, match="Tax rate must be between 0 and 1"):
            Order(order_id="ORD-001", customer_email="c@x.com", tax_rate=1.5)


class TestOrderCalculations:
    def test_subtotal(self):
        items = [
            OrderItem(product_name="A", sku="A-1", quantity=2, unit_price=10.0),
            OrderItem(product_name="B", sku="B-1", quantity=1, unit_price=5.0),
        ]
        order = Order(order_id="ORD-001", customer_email="c@x.com", items=items)
        assert order.subtotal == 25.0

    def test_subtotal_empty(self):
        order = Order(order_id="ORD-001", customer_email="c@x.com")
        assert order.subtotal == 0.0

    def test_tax_amount(self):
        items = [OrderItem(product_name="A", sku="A-1", quantity=1, unit_price=100.0)]
        order = Order(order_id="ORD-001", customer_email="c@x.com", items=items, tax_rate=0.08)
        assert order.tax_amount == 8.0

    def test_total(self):
        items = [OrderItem(product_name="A", sku="A-1", quantity=1, unit_price=100.0)]
        order = Order(order_id="ORD-001", customer_email="c@x.com", items=items, tax_rate=0.1)
        assert order.total == 110.0

    def test_item_count(self):
        items = [
            OrderItem(product_name="A", sku="A-1", quantity=2, unit_price=10.0),
            OrderItem(product_name="B", sku="B-1", quantity=3, unit_price=5.0),
        ]
        order = Order(order_id="ORD-001", customer_email="c@x.com", items=items)
        assert order.item_count == 5


class TestOrderItems:
    def test_add_item(self):
        order = Order(order_id="ORD-001", customer_email="c@x.com")
        item = OrderItem(product_name="Widget", sku="WGT-001", quantity=1, unit_price=9.99)
        order.add_item(item)
        assert len(order.items) == 1

    def test_add_item_same_sku_merges(self):
        order = Order(order_id="ORD-001", customer_email="c@x.com")
        order.add_item(OrderItem(product_name="Widget", sku="WGT-001", quantity=1, unit_price=9.99))
        order.add_item(OrderItem(product_name="Widget", sku="WGT-001", quantity=2, unit_price=9.99))
        assert len(order.items) == 1
        assert order.items[0].quantity == 3

    def test_add_item_non_pending_raises(self):
        order = Order(order_id="ORD-001", customer_email="c@x.com", status=OrderStatus.CONFIRMED)
        item = OrderItem(product_name="Widget", sku="WGT-001", quantity=1, unit_price=9.99)
        with pytest.raises(ValueError, match="Cannot modify a non-pending order"):
            order.add_item(item)

    def test_remove_item(self):
        items = [
            OrderItem(product_name="A", sku="A-1", quantity=1, unit_price=10.0),
            OrderItem(product_name="B", sku="B-1", quantity=1, unit_price=5.0),
        ]
        order = Order(order_id="ORD-001", customer_email="c@x.com", items=items)
        order.remove_item("A-1")
        assert len(order.items) == 1
        assert order.items[0].sku == "B-1"

    def test_remove_item_non_pending_raises(self):
        order = Order(order_id="ORD-001", customer_email="c@x.com", status=OrderStatus.CONFIRMED)
        with pytest.raises(ValueError, match="Cannot modify a non-pending order"):
            order.remove_item("A-1")


class TestOrderStatusTransitions:
    def _make_order_with_items(self, status=OrderStatus.PENDING):
        items = [OrderItem(product_name="A", sku="A-1", quantity=1, unit_price=10.0)]
        return Order(
            order_id="ORD-001",
            customer_email="c@x.com",
            items=items,
            status=status,
            shipping_address="123 Main St",
        )

    def test_confirm(self):
        order = self._make_order_with_items()
        order.confirm()
        assert order.status == OrderStatus.CONFIRMED

    def test_confirm_non_pending_raises(self):
        order = self._make_order_with_items(status=OrderStatus.CONFIRMED)
        with pytest.raises(ValueError, match="Only pending orders can be confirmed"):
            order.confirm()

    def test_confirm_empty_order_raises(self):
        order = Order(order_id="ORD-001", customer_email="c@x.com", shipping_address="123 Main St")
        with pytest.raises(ValueError, match="Cannot confirm an empty order"):
            order.confirm()

    def test_confirm_no_address_raises(self):
        items = [OrderItem(product_name="A", sku="A-1", quantity=1, unit_price=10.0)]
        order = Order(order_id="ORD-001", customer_email="c@x.com", items=items)
        with pytest.raises(ValueError, match="Shipping address is required"):
            order.confirm()

    def test_ship(self):
        order = self._make_order_with_items(status=OrderStatus.CONFIRMED)
        order.ship()
        assert order.status == OrderStatus.SHIPPED

    def test_ship_non_confirmed_raises(self):
        order = self._make_order_with_items(status=OrderStatus.PENDING)
        with pytest.raises(ValueError, match="Only confirmed orders can be shipped"):
            order.ship()

    def test_deliver(self):
        order = self._make_order_with_items(status=OrderStatus.SHIPPED)
        order.deliver()
        assert order.status == OrderStatus.DELIVERED

    def test_deliver_non_shipped_raises(self):
        order = self._make_order_with_items(status=OrderStatus.CONFIRMED)
        with pytest.raises(ValueError, match="Only shipped orders can be delivered"):
            order.deliver()

    def test_cancel_pending(self):
        order = self._make_order_with_items(status=OrderStatus.PENDING)
        order.cancel()
        assert order.status == OrderStatus.CANCELLED

    def test_cancel_confirmed(self):
        order = self._make_order_with_items(status=OrderStatus.CONFIRMED)
        order.cancel()
        assert order.status == OrderStatus.CANCELLED

    def test_cancel_delivered_raises(self):
        order = self._make_order_with_items(status=OrderStatus.DELIVERED)
        with pytest.raises(ValueError, match="Cannot cancel a delivered or refunded order"):
            order.cancel()

    def test_refund_delivered(self):
        order = self._make_order_with_items(status=OrderStatus.DELIVERED)
        order.refund()
        assert order.status == OrderStatus.REFUNDED

    def test_refund_confirmed(self):
        order = self._make_order_with_items(status=OrderStatus.CONFIRMED)
        order.refund()
        assert order.status == OrderStatus.REFUNDED

    def test_refund_pending_raises(self):
        order = self._make_order_with_items(status=OrderStatus.PENDING)
        with pytest.raises(ValueError, match="Can only refund"):
            order.refund()


class TestOrderSerialization:
    def test_to_dict(self):
        items = [OrderItem(product_name="Widget", sku="WGT-001", quantity=2, unit_price=10.0)]
        order = Order(
            order_id="ORD-001",
            customer_email="c@x.com",
            items=items,
            shipping_address="123 Main St",
            notes="Rush delivery",
            tax_rate=0.08,
        )
        data = order.to_dict()
        assert data["order_id"] == "ORD-001"
        assert data["customer_email"] == "c@x.com"
        assert data["status"] == "pending"
        assert data["shipping_address"] == "123 Main St"
        assert data["notes"] == "Rush delivery"
        assert data["subtotal"] == 20.0
        assert data["tax_amount"] == 1.6
        assert data["total"] == 21.6
        assert len(data["items"]) == 1
        assert data["items"][0]["subtotal"] == 20.0
