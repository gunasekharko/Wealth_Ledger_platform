from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from src.domain.exceptions import (
    EmptyFieldError,
    InvalidAmountError,
    InvalidCurrencyError,
    NaiveTimestampError,
)


@dataclass(frozen=True)
class LedgerEntry:
    entry_id: str
    account_id: str
    amount: Decimal
    currency: str
    timestamp: datetime
    source: str

    def __post_init__(self) -> None:
        if not isinstance(self.entry_id, str) or not self.entry_id.strip():
            raise EmptyFieldError("entry_id", self.entry_id)

        if not isinstance(self.account_id, str) or not self.account_id.strip():
            raise EmptyFieldError("account_id", self.account_id)

        if not isinstance(self.source, str) or not self.source.strip():
            raise EmptyFieldError("source", self.source)

        if not isinstance(self.amount, Decimal):
            raise TypeError("Amount must be in Decimal format")

        if not self.amount.is_finite() or self.amount <= Decimal("0"):
            raise InvalidAmountError(self.amount)

        if (
            not isinstance(self.currency, str)
            or len(self.currency) != 3
            or not self.currency.isascii()
            or not self.currency.isalpha()
            or not self.currency.isupper()
        ):
            raise InvalidCurrencyError(self.currency)

        if not isinstance(self.timestamp, datetime):
            raise TypeError("timestamp must be a datetime object")

        if (
            self.timestamp.tzinfo is None
            or self.timestamp.utcoffset() is None
        ):
            raise NaiveTimestampError(self.timestamp)