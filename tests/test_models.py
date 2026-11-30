from src.domain.models import LedgerEntry
from datetime import timezone, datetime
from decimal import Decimal
from dataclasses import FrozenInstanceError
import pytest


@pytest.mark.parametrize("amount", [Decimal("0"), Decimal("-0.01"), Decimal("-1500.50")])
def test_non_positive_amount(amount: Decimal) -> None:
    created = datetime.now(timezone.utc)
    with pytest.raises(ValueError, match="Amount must be positive"):
        LedgerEntry(
            entry_id="TXN001",
            account_id="ACC001",
            amount=amount,
            currency="INR",
            timestamp=created,
            source="BANK",
        )


def test_naive_timestamp() -> None:
    naive_created = datetime(2026, 11, 30, 10, 0)
    with pytest.raises(ValueError, match="Timezone must be valid one"):
        LedgerEntry(
            entry_id="TXN001",
            account_id="ACC001",
            amount=Decimal("1500.50"),
            currency="INR",
            timestamp=naive_created,
            source="BANK",
        )


def test_ledger_entry_is_immutable() -> None:
    created = datetime.now(timezone.utc)
    entry = LedgerEntry(
        entry_id="TXN001",
        account_id="ACC001",
        amount=Decimal("1500.50"),
        currency="INR",
        timestamp=created,
        source="BANK",
    )
    with pytest.raises(FrozenInstanceError):
        entry.amount = Decimal("999.00")  # type: ignore[misc]