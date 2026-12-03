import json
import hashlib
from dataclasses import dataclass
from datetime import datetime,timezone
from decimal import Decimal

from src.domain.exceptions import (
    EmptyFieldError,
    InvalidAmountError,
    InvalidCurrencyError,
    NaiveTimestampError,
    InvalidSymbolError
)

def _validate_non_empty_str(value: object, field_name: str) -> None:
    if not isinstance(value,str) or not value.strip():
        raise EmptyFieldError(field_name,value)

def _validate_positive_decimal(value: object)-> None:
    if not isinstance(value,Decimal):
        raise TypeError(f"{value} should be in Decimal")
    if not value.is_finite() or value <= Decimal('0'):
        raise InvalidAmountError(value)
    

def _validate_currency(currency: object)->None:
    if not isinstance(currency,str):
        raise InvalidCurrencyError(currency)
    if not currency.isascii() or not len(currency)==3 or not currency.isupper() or  not currency.isalpha():
        raise InvalidCurrencyError(currency)

def _validate_aware_timestamp(ts:object)->None:
    if not isinstance(ts,datetime):
        raise TypeError(f"{ts} was not in timezone format")
    if(ts.tzinfo is None or ts.utcoffset() is None):
        raise NaiveTimestampError(ts)

def _validate_symbol(symbol:object)->None:
    if not isinstance(symbol,str) or not symbol.strip():
       raise EmptyFieldError("symbol",symbol)
    if symbol.strip() != symbol or len(symbol)>12 or not symbol.isascii() or symbol.strip() != symbol.upper() or not any(c.isalpha() for c in symbol) or not all(c.isalnum() or c in "/-." for c in symbol):
        raise InvalidSymbolError(symbol)

def _validate_account_balance(amount:object)->None:
    if not isinstance(amount,Decimal):
        raise TypeError(f"{amount} must be in decimal format")
    
    if not amount.is_finite() or  amount< Decimal("0"):
        raise InvalidAmountError(amount)

@dataclass(frozen=True)
class AssetQuote:
    symbol:str
    price:Decimal
    quote_currency:str
    as_of:datetime
    source:str

    def __post_init__(self)->None:
        _validate_non_empty_str(self.source,"source")
        _validate_aware_timestamp(self.as_of)
        _validate_positive_decimal(self.price)
        _validate_currency(self.quote_currency)
        _validate_symbol(self.symbol)
        


@dataclass(frozen=True)
class LedgerEntry:
    entry_id: str
    account_id: str
    amount: Decimal
    currency: str
    timestamp: datetime
    source: str

    def __post_init__(self) -> None:
        _validate_non_empty_str(self.entry_id,"entry_id")

        _validate_non_empty_str(self.account_id,"account_id")

        _validate_non_empty_str(self.source,"source")

        _validate_currency(self.currency,)

        _validate_positive_decimal(self.amount)

        _validate_aware_timestamp(self.timestamp)
    
    @property
    def idempotency_key(self)->str:
        amount=format(self.amount.normalize(),"f")
        timestamp=self.timestamp.astimezone(timezone.utc).isoformat()
        cononical=json.dumps([self.entry_id,self.account_id,amount,timestamp,self.currency,self.source]).encode('utf-8')
        return hashlib.sha256(cononical).hexdigest()




@dataclass(frozen=True)
class AccountBalance:
    account_id:str
    currency:str
    available_balance:Decimal
    as_of:datetime
    source:str


    def __post_init__(self)->None:
        _validate_non_empty_str(self.account_id,"account_id")

        _validate_non_empty_str(self.source,"source")

        _validate_currency(self.currency)

        _validate_aware_timestamp(self.as_of)

        _validate_account_balance(self.available_balance)

    @property
    def is_funded(self)-> bool:
        if self.available_balance > Decimal("0"):
            return True
        
        if self.available_balance==Decimal("0.0"):
            return False

