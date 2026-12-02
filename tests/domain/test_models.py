import pytest
from decimal import Decimal
from datetime import datetime,timezone
from src.domain.models import LedgerEntry, AssetQuote, AccountBalance
from src.domain.exceptions import InvalidAmountError, InvalidCurrencyError, NaiveTimestampError, EmptyFieldError


@pytest.fixture
def valid_quote_data()->dict:
    return {
        "symbol":"AAPL",
        "price":Decimal("678.95"),
        "quote_currency":"INR",
        "as_of":datetime(2026,12,2,11,25,tzinfo=timezone.utc),
        "source":"Internet"
    }


def test_valid_creation(valid_ledger_data):
    ledger=LedgerEntry(**valid_ledger_data)
    assert ledger.source==valid_ledger_data["source"]
    assert ledger.currency==valid_ledger_data["currency"]
    assert ledger.timestamp==valid_ledger_data['timestamp']
    assert ledger.amount==valid_ledger_data['amount']
    assert ledger.account_id==valid_ledger_data['account_id']
    assert ledger.entry_id==valid_ledger_data['entry_id']

def test_valid_asset(valid_quote_data):
    asset=AssetQuote(**valid_quote_data)
    assert asset.symbol==valid_quote_data["symbol"]
    assert asset.source==valid_quote_data["source"]
    assert asset.as_of==valid_quote_data["as_of"]
    assert asset.price==valid_quote_data['price']
    assert asset.quote_currency==valid_quote_data["quote_currency"]

@pytest.fixture
def valid_ledger_data()->dict:
    return {
        "entry_id":'TXN-0001',
        "account_id":'ACC-01',
    "amount":Decimal("1780.986"),
    "currency":"USD",
    "timestamp":datetime(2026,12,2,11,25,tzinfo=timezone.utc),
    "source":'CSV'
    }



@pytest.mark.parametrize("bad_amount",[Decimal("0"),
Decimal("-10.50"),Decimal("NAN"),Decimal("Infinity")]
)
def test_ledger_entry_rejects_invalid_amounts(valid_ledger_data,bad_amount):
    valid_ledger_data["amount"]= bad_amount
    with pytest.raises(InvalidAmountError):
        LedgerEntry(**valid_ledger_data)

@pytest.mark.parametrize("amount",[float("10.5"),10,"10.5"])
def test_ledger_entry_wrong_format(valid_ledger_data,amount):
    valid_ledger_data["amount"]= amount
    with pytest.raises(TypeError):
        LedgerEntry(**valid_ledger_data)

@pytest.mark.parametrize("currency",["usd", "US", "USDD", "123", 123])
def test_ledger_entry_wrong_fmtcurrency(valid_ledger_data,currency):
    valid_ledger_data["currency"]= currency
    with pytest.raises(InvalidCurrencyError):
        LedgerEntry(**valid_ledger_data)

@pytest.mark.parametrize("timestamp",[datetime(2026, 12, 2, 11, 25)])
def test_ledger_entry_wrong_formatts(valid_ledger_data,timestamp):
    valid_ledger_data["timestamp"]= timestamp
    with pytest.raises(NaiveTimestampError):
        LedgerEntry(**valid_ledger_data)


@pytest.mark.parametrize("timestamp",["2026-12-02",""])
def test_ledger_entry_wrongts_formatts(valid_ledger_data,timestamp):
    valid_ledger_data["timestamp"]= timestamp
    with pytest.raises(TypeError):
        LedgerEntry(**valid_ledger_data)

@pytest.fixture()
def valid_account_balance()->dict:
    return{
        "account_id":'ACCT_001',
        "currency":"USD",
         "available_balance":Decimal("10000"),
         "as_of":datetime(2026,2,21,12,12,45,500,tzinfo=timezone.utc),
         "source":"CSV"
    }


def test_validate_account_balance(valid_account_balance:dict)->None:
    account=AccountBalance(**valid_account_balance)

    assert account.account_id == "ACCT_001"
    assert account.currency == "USD"
    assert account.available_balance == Decimal("10000")
    assert account.source == "CSV"
    assert account.is_funded is True
    assert account.as_of==valid_account_balance["as_of"]


def test_account_balance_creation_with_zero_decimal(valid_account_balance:dict)->None:

    data=valid_account_balance.copy()
    data["available_balance"]=Decimal("0")

    account=AccountBalance(**data)
    assert account.available_balance==Decimal("0")
    assert account.is_funded is False
     

@pytest.mark.parametrize("field",["account_id","source"])
def test_account_balance_empty_fields(valid_account_balance,field:str):
    data=valid_account_balance.copy()

    data[field]=""

    with pytest.raises(EmptyFieldError):
        AccountBalance(**data)

# Invalid currency

@pytest.mark.parametrize(
    "currency",
    ["usd", 123, "1233"]
)
def test_account_balance_invalid_currency(
    valid_account_balance,
    currency: object
):
    data = valid_account_balance.copy()
    data["currency"] = currency

    with pytest.raises(InvalidCurrencyError):
        AccountBalance(**data)



@pytest.mark.parametrize(
    "available_balance",
    [
        Decimal("-123"),
        Decimal("NaN"),
        Decimal("Infinity"),
    ]
)
def test_account_balance_invalid_amount(
    valid_account_balance,
    available_balance: Decimal
):
    data = valid_account_balance.copy()
    data["available_balance"] = available_balance

    with pytest.raises(InvalidAmountError):
        AccountBalance(**data)


# Invalid available_balance types

@pytest.mark.parametrize(
    "available_balance",
    [
        "123",
        123.00,
        "1233.00",
    ]
)
def test_account_balance_invalid_balance_type(
    valid_account_balance,
    available_balance: object
):
    data = valid_account_balance.copy()
    data["available_balance"] = available_balance

    with pytest.raises(TypeError):
        AccountBalance(**data)


@pytest.mark.parametrize(
    "as_of",
    [
        datetime(2026, 2, 21, 12, 30),
        datetime(2026, 2, 21),
        datetime(2026, 2, 21, 12, 30, 45, 500),
    ],
)
def test_account_balance_naive_timestamp(
    valid_account_balance,
    as_of: datetime,
):
    data = valid_account_balance.copy()
    data["as_of"] = as_of

    with pytest.raises(NaiveTimestampError):
        AccountBalance(**data)

from dataclasses import FrozenInstanceError


def test_account_balance_is_immutable(
    valid_account_balance,
):
    account = AccountBalance(**valid_account_balance)

    with pytest.raises(FrozenInstanceError):
        account.available_balance = Decimal("5000")

