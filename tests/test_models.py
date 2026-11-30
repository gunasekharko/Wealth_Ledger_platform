from dataclasses import FrozenInstanceError
from datetime import datetime, timezone
from decimal import Decimal

import pytest

from src.domain.exceptions import (
    EmptyFieldError,
    InvalidAmountError,
    InvalidCurrencyError,
    LedgerDomainError,
    NaiveTimestampError,
)
from src.domain.models import LedgerEntry


def _make_valid_entry(**overrides: object) -> LedgerEntry:
    defaults: dict[str, object] = {
        "entry_id": "entry-001",
        "account_id": "acct-001",
        "amount": Decimal("100.50"),
        "currency": "USD",
        "timestamp": datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc),
        "source": "bank_transfer",
    }
    defaults.update(overrides)
    return LedgerEntry(**defaults)  # type: ignore[arg-type]


def test_valid_ledger_entry() -> None:
    entry = _make_valid_entry()
    assert entry.entry_id == "entry-001"
    assert entry.account_id == "acct-001"
    assert entry.amount == Decimal("100.50")
    assert entry.currency == "USD"
    assert entry.source == "bank_transfer"


def test_ledger_entry_is_frozen() -> None:
    entry = _make_valid_entry()
    with pytest.raises(FrozenInstanceError):
        entry.amount = Decimal("200.00")  # type: ignore[misc]


def test_invalid_amount_exception() -> None:
    amount = Decimal("-100")
    with pytest.raises(InvalidAmountError) as exc_info:
        raise InvalidAmountError(amount)

    assert exc_info.value.amount == Decimal("-100")
    assert isinstance(exc_info.value, LedgerDomainError)
    assert str(exc_info.value) == f"Invalid amount: {amount}"


@pytest.mark.parametrize("field", ["entry_id", "account_id", "source"])
@pytest.mark.parametrize("bad_value", ["", "   ", None, 123])
def test_empty_or_non_string_fields(field: str, bad_value: object) -> None:
    with pytest.raises(EmptyFieldError) as exc_info:
        _make_valid_entry(**{field: bad_value})

    assert exc_info.value.field_name == field
    assert exc_info.value.value == bad_value


@pytest.mark.parametrize("bad_amount", [100, 100.5, "100.50", None])
def test_non_decimal_amount_raises_type_error(bad_amount: object) -> None:
    with pytest.raises(TypeError):
        _make_valid_entry(amount=bad_amount)


@pytest.mark.parametrize(
    "bad_amount",
    [
        Decimal("0"),
        Decimal("-10.00"),
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_invalid_amount_raises_error(bad_amount: Decimal) -> None:
    with pytest.raises(InvalidAmountError):
        _make_valid_entry(amount=bad_amount)


@pytest.mark.parametrize(
    "bad_currency",
    ["", "US", "USDD", "usd", "U$D", "123", "ÜSD", None, 840],
)
def test_invalid_currency_raises_error(bad_currency: object) -> None:
    with pytest.raises(InvalidCurrencyError) as exc_info:
        _make_valid_entry(currency=bad_currency)

    assert exc_info.value.currency == bad_currency


@pytest.mark.parametrize("bad_timestamp", ["2026-01-15T12:00:00Z", 1700000000, None])
def test_non_datetime_timestamp_raises_type_error(bad_timestamp: object) -> None:
    with pytest.raises(TypeError):
        _make_valid_entry(timestamp=bad_timestamp)


def test_naive_timestamp_raises_error() -> None:
    naive_ts = datetime(2026, 1, 15, 12, 0)
    with pytest.raises(NaiveTimestampError) as exc_info:
        _make_valid_entry(timestamp=naive_ts)

    assert exc_info.value.timestamp == naive_ts
