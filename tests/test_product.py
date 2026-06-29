"""Tests for the Product model."""

import pytest

from src.models.product import Product, ProductStatus


class TestProductCreation:
    def test_basic_creation(self):
        product = Product(name="Widget", price=9.99, sku="WGT-001")
        assert product.name == "Widget"
        assert product.price == 9.99
        assert product.sku == "WGT-001"
        assert product.status == ProductStatus.DRAFT
        assert product.quantity == 0

    def test_full_creation(self):
        product = Product(
            name="Widget",
            price=19.99,
            sku="WGT-001",
            description="A fine widget",
            quantity=50,
            status=ProductStatus.ACTIVE,
            categories=["tools"],
            discount_percent=10.0,
        )
        assert product.description == "A fine widget"
        assert product.quantity == 50
        assert product.categories == ["tools"]

    def test_empty_name_raises(self):
        with pytest.raises(ValueError, match="Product name cannot be empty"):
            Product(name="", price=9.99, sku="WGT-001")

    def test_negative_price_raises(self):
        with pytest.raises(ValueError, match="Price cannot be negative"):
            Product(name="Widget", price=-1.0, sku="WGT-001")

    def test_empty_sku_raises(self):
        with pytest.raises(ValueError, match="SKU cannot be empty"):
            Product(name="Widget", price=9.99, sku="")

    def test_negative_quantity_raises(self):
        with pytest.raises(ValueError, match="Quantity cannot be negative"):
            Product(name="Widget", price=9.99, sku="WGT-001", quantity=-1)

    def test_invalid_discount_raises(self):
        with pytest.raises(ValueError, match="Discount must be between 0 and 100"):
            Product(name="Widget", price=9.99, sku="WGT-001", discount_percent=150)


class TestProductProperties:
    def test_discounted_price(self):
        product = Product(name="Widget", price=100.0, sku="WGT-001", discount_percent=25)
        assert product.discounted_price == 75.0

    def test_discounted_price_no_discount(self):
        product = Product(name="Widget", price=100.0, sku="WGT-001")
        assert product.discounted_price == 100.0

    def test_is_available_active_with_stock(self):
        product = Product(
            name="Widget", price=9.99, sku="WGT-001", quantity=5, status=ProductStatus.ACTIVE
        )
        assert product.is_available is True

    def test_is_available_draft(self):
        product = Product(name="Widget", price=9.99, sku="WGT-001", quantity=5)
        assert product.is_available is False

    def test_is_available_no_stock(self):
        product = Product(
            name="Widget", price=9.99, sku="WGT-001", quantity=0, status=ProductStatus.ACTIVE
        )
        assert product.is_available is False


class TestProductCategories:
    def test_add_category(self):
        product = Product(name="Widget", price=9.99, sku="WGT-001")
        product.add_category("tools")
        assert "tools" in product.categories

    def test_add_duplicate_category(self):
        product = Product(name="Widget", price=9.99, sku="WGT-001")
        product.add_category("tools")
        product.add_category("tools")
        assert product.categories.count("tools") == 1

    def test_add_empty_category_raises(self):
        product = Product(name="Widget", price=9.99, sku="WGT-001")
        with pytest.raises(ValueError, match="Category cannot be empty"):
            product.add_category("")

    def test_remove_category(self):
        product = Product(name="Widget", price=9.99, sku="WGT-001", categories=["tools", "gadgets"])
        product.remove_category("tools")
        assert "tools" not in product.categories
        assert "gadgets" in product.categories

    def test_remove_nonexistent_category(self):
        product = Product(name="Widget", price=9.99, sku="WGT-001")
        product.remove_category("tools")  # Should not raise


class TestProductQuantity:
    def test_update_quantity_positive(self):
        product = Product(name="Widget", price=9.99, sku="WGT-001", quantity=10)
        product.update_quantity(5)
        assert product.quantity == 15

    def test_update_quantity_negative(self):
        product = Product(name="Widget", price=9.99, sku="WGT-001", quantity=10)
        product.update_quantity(-3)
        assert product.quantity == 7

    def test_update_quantity_to_zero_changes_status(self):
        product = Product(
            name="Widget", price=9.99, sku="WGT-001", quantity=5, status=ProductStatus.ACTIVE
        )
        product.update_quantity(-5)
        assert product.quantity == 0
        assert product.status == ProductStatus.OUT_OF_STOCK

    def test_update_quantity_below_zero_raises(self):
        product = Product(name="Widget", price=9.99, sku="WGT-001", quantity=5)
        with pytest.raises(ValueError, match="Quantity cannot go below zero"):
            product.update_quantity(-10)


class TestProductStatusChanges:
    def test_activate(self):
        product = Product(name="Widget", price=9.99, sku="WGT-001", quantity=5)
        product.activate()
        assert product.status == ProductStatus.ACTIVE

    def test_activate_zero_quantity_raises(self):
        product = Product(name="Widget", price=9.99, sku="WGT-001", quantity=0)
        with pytest.raises(ValueError, match="Cannot activate product with zero quantity"):
            product.activate()

    def test_archive(self):
        product = Product(name="Widget", price=9.99, sku="WGT-001")
        product.archive()
        assert product.status == ProductStatus.ARCHIVED

    def test_apply_discount(self):
        product = Product(name="Widget", price=100.0, sku="WGT-001")
        product.apply_discount(15.0)
        assert product.discount_percent == 15.0
        assert product.discounted_price == 85.0

    def test_apply_invalid_discount_raises(self):
        product = Product(name="Widget", price=100.0, sku="WGT-001")
        with pytest.raises(ValueError, match="Discount must be between 0 and 100"):
            product.apply_discount(110.0)


class TestProductSerialization:
    def test_to_dict(self):
        product = Product(
            name="Widget",
            price=100.0,
            sku="WGT-001",
            description="Nice",
            quantity=10,
            status=ProductStatus.ACTIVE,
            categories=["tools"],
            discount_percent=20,
        )
        data = product.to_dict()
        assert data["name"] == "Widget"
        assert data["price"] == 100.0
        assert data["sku"] == "WGT-001"
        assert data["status"] == "active"
        assert data["discounted_price"] == 80.0
        assert data["categories"] == ["tools"]
        assert "created_at" in data

    def test_to_dict_categories_not_shared_reference(self):
        product = Product(name="Widget", price=9.99, sku="WGT-001", categories=["tools"])
        data = product.to_dict()
        data["categories"].append("hacked")
        assert "hacked" not in product.categories
