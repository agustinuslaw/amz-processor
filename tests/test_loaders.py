"""Tests for the loaders module."""

from decimal import Decimal
from pathlib import Path

import pytest

from loaders import Order, OrderItem, load_orders, load_orders_from_directory


FIXTURES_DIR = Path(__file__).parent / "fixtures"


class TestOrderItem:
    """Tests for OrderItem model."""

    def test_basic_creation(self):
        item = OrderItem(title="Test Product")
        assert item.title == "Test Product"
        assert item.quantity == 1
        assert item.asin is None

    def test_with_all_fields(self):
        item = OrderItem(
            title="Test Product",
            asin="B07XYZ123",
            quantity=2,
            unit_price="19.99",
            total_price="39.98",
        )
        assert item.asin == "B07XYZ123"
        assert item.quantity == 2
        assert item.unit_price == Decimal("19.99")
        assert item.total_price == Decimal("39.98")

    def test_price_parsing_with_currency(self):
        item = OrderItem(title="Test", unit_price="$29.99", total_price="£15.00")
        assert item.unit_price == Decimal("29.99")
        assert item.total_price == Decimal("15.00")

    def test_title_stripped(self):
        item = OrderItem(title="  Product with spaces  ")
        assert item.title == "Product with spaces"

    def test_empty_title_raises(self):
        with pytest.raises(ValueError, match="empty"):
            OrderItem(title="   ")


class TestOrder:
    """Tests for Order model."""

    def test_basic_creation(self):
        order = Order(order_id="123-456")
        assert order.order_id == "123-456"
        assert order.items == []
        assert order.item_count == 0

    def test_with_items(self):
        items = [
            OrderItem(title="Item 1", quantity=2),
            OrderItem(title="Item 2", quantity=3),
        ]
        order = Order(order_id="123", items=items)
        assert len(order.items) == 2
        assert order.item_count == 5

    def test_date_parsing_iso(self):
        order = Order(order_id="123", order_date="2024-12-15")
        assert order.order_date is not None
        assert order.order_date.year == 2024
        assert order.order_date.month == 12
        assert order.order_date.day == 15

    def test_date_parsing_verbose(self):
        order = Order(order_id="123", order_date="January 15, 2024")
        assert order.order_date is not None
        assert order.order_date.month == 1


class TestLoadOrders:
    """Tests for load_orders function."""

    def test_load_sample_orders(self):
        orders = load_orders(FIXTURES_DIR / "sample_orders.json")
        assert len(orders) == 3  # 4th order has no items, so should be skipped

        # First order
        order1 = orders[0]
        assert order1.order_id == "028-1234567-0024351"
        assert len(order1.items) == 3
        assert order1.items[0].asin == "B07V6T1MH8"
        assert "apiker 4 Stück Schutzfolie" in order1.items[0].title
        assert order1.total == Decimal("23.93")

        # Second order
        order2 = orders[1]
        assert order2.order_id == "028-1234567-9137954"
        assert len(order2.items) == 1
        assert order2.total == Decimal("9.91")
        
        # Third order
        order3 = orders[2]
        assert order3.order_id == "028-1234567-2553157"
        assert len(order3.items) == 1

    def test_load_nonexistent_file(self):
        orders = load_orders(FIXTURES_DIR / "nonexistent.json")
        assert orders == []


class TestLoadOrdersFromDirectory:
    """Tests for load_orders_from_directory function."""

    def test_load_from_fixtures(self):
        orders = list(load_orders_from_directory(FIXTURES_DIR))
        assert len(orders) >= 3  # At least from sample_orders.json

    def test_load_from_nonexistent_dir(self):
        orders = list(load_orders_from_directory("/nonexistent/path"))
        assert orders == []
