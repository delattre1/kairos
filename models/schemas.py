"""Data models and validation schemas."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Transaction:
    """Transaction data model."""

    type: str
    description: str
    amount: float
    category_id: Optional[int]
    due_day: Optional[int]
    frequency: str
    id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def validate(self):
        """Validate transaction data.

        Raises:
            AssertionError: If validation fails
        """
        assert self.type in ['income', 'expense'], f"Invalid type: {self.type}"
        assert self.amount > 0, f"Amount must be positive: {self.amount}"
        assert self.frequency in ['one-time', 'monthly', 'yearly'], f"Invalid frequency: {self.frequency}"
        if self.due_day:
            assert 1 <= self.due_day <= 31, f"Due day must be between 1-31: {self.due_day}"


@dataclass
class Category:
    """Category data model."""

    name: str
    type: str
    id: Optional[int] = None
    created_at: Optional[datetime] = None

    def validate(self):
        """Validate category data.

        Raises:
            AssertionError: If validation fails
        """
        assert self.type in ['income', 'expense'], f"Invalid type: {self.type}"
        assert len(self.name) > 0, "Category name cannot be empty"
