
import re
from datetime import date
from decimal import Decimal


class Transaction:

    def __init__(
        self,
        transaction_id: int,
        description: str,
        amount: Decimal,
        transaction_type: str,
        category: str,
        date: str
    ):
        self.transaction_id = transaction_id
        self.description = description
        self.amount = amount
        self.transaction_type = transaction_type
        self.category = category
        self.date = date

    # Validation methods
    @staticmethod
    def validate_string(value: str, field: str) -> str:
        if not isinstance(value, str):
            raise TypeError(f"{field} must be a string.")

        if not value.strip():
            raise ValueError(f"{field} cannot be empty.")

        return value.strip()

    @staticmethod
    def validate_amount(value: Decimal) -> Decimal:
        if not isinstance(value, Decimal):
            raise TypeError("Amount must be a Decimal.")

        if not value.is_finite():
            raise ValueError("Amount must be a finite number.")

        if value <= 0:
            raise ValueError("Amount must be greater than zero.")

        if value.as_tuple().exponent < -2:
            raise ValueError("Amount cannot exceed two decimal places.")

        return value

    @staticmethod
    def validate_type(value: str) -> str:
        if not isinstance(value, str):
            raise TypeError("Transaction type must be a string.")

        value = value.strip().lower()

        if value not in ("income", "expense"):
            raise ValueError(
                "Transaction type must be either income or expense."
            )

        return value

    @staticmethod
    def validate_date(value: str) -> str:
        if not isinstance(value, str):
            raise TypeError("Date must be a string.")

        value = value.strip()

        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            raise ValueError("Date must follow the format YYYY-MM-DD.")

        try:
            date.fromisoformat(value)
        except ValueError:
            raise ValueError("This date is not on the calendar.") from None

        return value

    # ==============================
    # Getters and setters
    # ==============================

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str) -> None:
        self._description = self.validate_string(value, "Description")

    @property
    def amount(self) -> Decimal:
        return self._amount

    @amount.setter
    def amount(self, value: Decimal) -> None:
        self._amount = self.validate_amount(value)

    @property
    def transaction_type(self) -> str:
        return self._transaction_type

    @transaction_type.setter
    def transaction_type(self, value: str) -> None:
        self._transaction_type = self.validate_type(value)

    @property
    def category(self) -> str:
        return self._category

    @category.setter
    def category(self, value: str) -> None:
        self._category = self.validate_string(value, "Category")

    @property
    def date(self) -> str:
        return self._date

    @date.setter
    def date(self, value: str) -> None:
        self._date = self.validate_date(value)

    # ==============================
    # Serialization
    # ==============================

    def to_dict(self) -> dict:
        return {
            "id": self.transaction_id,
            "description": self.description,
            "amount": str(self.amount),
            "type": self.transaction_type,
            "category": self.category,
            "date": self.date
        }

    # ==============================
    # String representation
    # ==============================

    def __str__(self) -> str:
        return (
            f"Transaction ID: {self.transaction_id}\n"
            f"Description: {self.description}\n"
            f"Amount: JMD {self.amount:,.2f}\n"
            f"Type: {self.transaction_type.capitalize()}\n"
            f"Category: {self.category}\n"
            f"Date: {self.date}"
        )
