"""Load Amazon order data from JSON files."""

import logging
from pathlib import Path
from typing import Any, Iterator

import orjson

from .models import Order, OrderItem

logger = logging.getLogger(__name__)


def _extract_items_from_dict(data: dict[str, Any]) -> list[OrderItem]:
    """Extract OrderItem objects from orderItems array."""
    items: list[OrderItem] = []
    
    if "orderItems" not in data:
        return items
    
    order_items = data["orderItems"]
    if not isinstance(order_items, list):
        return items
    
    for item_data in order_items:
        if isinstance(item_data, dict):
            item = _parse_item(item_data)
            if item:
                items.append(item)
    
    return items


def _parse_item(data: dict[str, Any]) -> OrderItem | None:
    """Parse a single item dictionary into an OrderItem."""
    title = data.get("title")
    if not title:
        return None
    
    try:
        return OrderItem(
            title=title,
            asin=data.get("asin"),
            quantity=data.get("quantity", 1),
            unit_price=data.get("unitPrice"),
            total_price=None,
        )
    except Exception as e:
        logger.warning(f"Failed to parse item: {e}")
        return None


def _extract_order_id(data: dict[str, Any], fallback: str) -> str:
    """Extract order ID from dictionary."""
    order_id = data.get("id")
    return order_id if order_id else fallback


def _extract_order_date(data: dict[str, Any]) -> str | None:
    """Extract order date from dictionary."""
    date = data.get("date")
    return date if date else None


def _extract_total(data: dict[str, Any]) -> str | None:
    """Extract order total from dictionary."""
    total = data.get("totalAmount")
    return total if total else None


def load_orders(file_path: Path | str) -> list[Order]:
    """Load orders from a single JSON file.
    
    Handles multiple JSON formats:
    - Single order object: {"orderId": "...", "items": [...]}
    - Array of orders: [{"orderId": "...", ...}, ...]
    - Wrapper object: {"orders": [...]}
    
    Args:
        file_path: Path to the JSON file
        
    Returns:
        List of Order objects
    """
    file_path = Path(file_path)
    orders: list[Order] = []
    
    try:
        content = file_path.read_bytes()
        data = orjson.loads(content)
    except orjson.JSONDecodeError as e:
        logger.error(f"Invalid JSON in {file_path}: {e}")
        return orders
    except OSError as e:
        logger.error(f"Failed to read {file_path}: {e}")
        return orders
    
    # Normalize to list of order dicts
    order_dicts: list[dict[str, Any]] = []
    
    if isinstance(data, list):
        # Array of orders
        order_dicts = [d for d in data if isinstance(d, dict)]
    elif isinstance(data, dict):
        # Check for wrapper
        if "orders" in data and isinstance(data["orders"], list):
            order_dicts = [d for d in data["orders"] if isinstance(d, dict)]
        else:
            # Single order
            order_dicts = [data]
    
    # Parse each order
    for i, order_data in enumerate(order_dicts):
        fallback_id = f"{file_path.stem}_{i}"
        
        items = _extract_items_from_dict(order_data)
        if not items:
            logger.debug(f"No items found in order {i} of {file_path}")
            continue
        
        try:
            order = Order(
                order_id=_extract_order_id(order_data, fallback_id),
                order_date=_extract_order_date(order_data),
                items=items,
                total=_extract_total(order_data),
                source_file=str(file_path),
            )
            orders.append(order)
        except Exception as e:
            logger.warning(f"Failed to parse order {i} in {file_path}: {e}")
    
    return orders


def load_orders_from_directory(
    directory: Path | str,
    pattern: str = "*.json",
    recursive: bool = True,
) -> Iterator[Order]:
    """Load orders from all JSON files in a directory.
    
    Args:
        directory: Directory to search for JSON files
        pattern: Glob pattern for matching files (default: *.json)
        recursive: Whether to search subdirectories
        
    Yields:
        Order objects from all matched files
    """
    directory = Path(directory)
    
    if not directory.is_dir():
        logger.error(f"Directory not found: {directory}")
        return
    
    glob_method = directory.rglob if recursive else directory.glob
    json_files = sorted(glob_method(pattern))
    
    if not json_files:
        logger.warning(f"No JSON files found in {directory}")
        return
    
    logger.info(f"Found {len(json_files)} JSON file(s) in {directory}")
    
    for file_path in json_files:
        orders = load_orders(file_path)
        yield from orders
