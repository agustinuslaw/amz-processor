"""Pydantic models for Amazon order data."""

from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field, field_validator


class OrderItem(BaseModel):
    """Represents a single item in an Amazon order."""

    title: str = Field(..., description="Product title/name")
    asin: str | None = Field(default=None, description="Amazon Standard Identification Number")
    quantity: int = Field(default=1, ge=1)
    unit_price: Decimal | None = Field(default=None, description="Price per unit")
    total_price: Decimal | None = Field(default=None, description="Total price for this item")

    @field_validator("title", mode="before")
    @classmethod
    def clean_title(cls, v: Any) -> str:
        """Ensure title is a non-empty string."""
        if not isinstance(v, str):
            v = str(v)
        v = v.strip()
        if not v:
            raise ValueError("Title cannot be empty")
        return v

    @field_validator("unit_price", "total_price", mode="before")
    @classmethod
    def parse_price(cls, v: Any) -> Decimal | None:
        """Parse price from string or number."""
        if v is None:
            return None
        if isinstance(v, str):
            # Remove currency symbols and whitespace
            v = v.replace("$", "").replace("£", "").replace("€", "").strip()
            if not v:
                return None
        return Decimal(str(v))


class Order(BaseModel):
    """Represents an Amazon order containing one or more items."""

    order_id: str = Field(..., description="Amazon order ID")
    order_date: datetime | None = Field(default=None, description="Date the order was placed")
    items: list[OrderItem] = Field(default_factory=list)
    total: Decimal | None = Field(default=None, description="Order total")
    source_file: str | None = Field(default=None, description="Source JSON file path")

    @field_validator("order_id", mode="before")
    @classmethod
    def clean_order_id(cls, v: Any) -> str:
        """Ensure order_id is a non-empty string."""
        if not isinstance(v, str):
            v = str(v)
        v = v.strip()
        if not v:
            raise ValueError("Order ID cannot be empty")
        return v

    @field_validator("total", mode="before")
    @classmethod
    def parse_total(cls, v: Any) -> Decimal | None:
        """Parse total from string or number."""
        if v is None:
            return None
        if isinstance(v, str):
            # Remove currency symbols and whitespace
            v = v.replace("$", "").replace("£", "").replace("€", "").strip()
            if not v:
                return None
        return Decimal(str(v))

    @field_validator("order_date", mode="before")
    @classmethod
    def parse_date(cls, v: Any) -> datetime | None:
        """Parse date from various formats."""
        if v is None:
            return None
        if isinstance(v, datetime):
            return v
        if isinstance(v, str):
            v = v.strip()
            if not v:
                return None
            # Try common date formats
            formats = [
                "%Y-%m-%d",
                "%Y-%m-%dT%H:%M:%S",
                "%Y-%m-%dT%H:%M:%SZ",
                "%Y-%m-%dT%H:%M:%S.%f",
                "%d %B %Y",  # "30 December 2030"
                "%d %b %Y",  # "30 Dec 2030"
                "%B %d, %Y",  # "January 15, 2024"
                "%b %d, %Y",  # "Jan 15, 2024"
                "%m/%d/%Y",
                "%d/%m/%Y",
            ]
            for fmt in formats:
                try:
                    return datetime.strptime(v, fmt)
                except ValueError:
                    continue
            raise ValueError(f"Unable to parse date: {v}")
        return None

    @property
    def item_count(self) -> int:
        """Total number of items in the order."""
        return sum(item.quantity for item in self.items)
