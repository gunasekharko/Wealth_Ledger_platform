from datetime import datetime
from decimal import Decimal


class LedgerDomainError(ValueError):
    pass


class EmptyFieldError(LedgerDomainError):
    def __init__(self, field_name: str, value: object) -> None:
        self.field_name = field_name
        self.value = value
        super().__init__(
            f"Field '{field_name}' must not be empty"
        )


class InvalidAmountError(LedgerDomainError):
    def __init__(self, amount: Decimal) -> None:
        self.amount = amount
        super().__init__(f"Invalid amount: {amount}")


class InvalidCurrencyError(LedgerDomainError):
    def __init__(self, currency: object) -> None:
        self.currency = currency
        super().__init__(f"Invalid currency: {currency}")


class NaiveTimestampError(LedgerDomainError):
    def __init__(self, timestamp: datetime) -> None:
        self.timestamp = timestamp
        super().__init__(
            f"Timestamp must be timezone-aware: {timestamp}"
        )

class InvalidSymbolError(LedgerDomainError):
    def __init__(self,symbol:str)-> None:
        self.symbol=symbol
        super().__init__(
            f"Invalid symbol: {symbol}"
        )