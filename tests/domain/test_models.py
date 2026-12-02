import pytest
from decimal import Decimal
from datetime import datetime,timezone
from src.domain.models import LedgerEntry, AssetQuote
from src.domain.exceptions import InvalidAmountError, InvalidCurrencyError, NaiveTimestampError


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
def test_ledger_entry_wrong_formatts(valid_ledger_data,timestamp):
    valid_ledger_data["timestamp"]= timestamp
    with pytest.raises(TypeError):
        LedgerEntry(**valid_ledger_data)

