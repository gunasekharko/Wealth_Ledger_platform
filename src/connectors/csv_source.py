from src.domain.models import LedgerEntry
from src.domain.exceptions import EmptyFieldError, InvalidCurrencyError, NaiveTimestampError, LedgerDomainError, InvalidAmountError
from pathlib import Path
from src.connectors.base import BaseDataSource
from collections.abc import Iterator
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
class CsvStatementSource(BaseDataSource):

    def __init__(self,filepath:str|Path)->None:
        self.filepath=Path(filepath)
    @property
    def source_name(self)->str:
        return "csv_statement"

    def fetch(self) -> Iterator[dict[str, object]]:
      with open(file=self.filepath, mode='r', encoding='utf-8', newline='') as f:
        reader = csv.reader(f)
        header=[h.strip().lower() for h in next(reader,[])]
        for row in reader:
            if len(row) != len(header):
                raise LedgerDomainError(f"Expected {len(header)} column, got {len(row)}")
            yield{
                header:value.strip()
                for header,value in zip(header,row)
            }


    def normalize(self,raw_record:dict[str,object])->LedgerEntry:
        entry_id  =raw_record.get('entry_id')
        account_id=raw_record.get('account_id')
        amount    =raw_record.get('amount')
        currency  =raw_record.get('currency')
        timestamp=raw_record.get('timestamp')
        
        if entry_id is None or not isinstance(entry_id,str) or not entry_id.strip():
            raise EmptyFieldError('entry_id',entry_id)

        if account_id is None or not isinstance(account_id,str) or not account_id.strip():
            raise EmptyFieldError('account_id',account_id)
        if amount is None or (isinstance(amount, str) and not amount.strip()):
            raise EmptyFieldError('amount',amount)
        else:
            try:
               amount=Decimal(amount)
            except (InvalidOperation, TypeError, ValueError) as e:
                raise InvalidAmountError(amount)
        if currency is None or not isinstance(currency,str) or not currency.strip():
            raise EmptyFieldError('currency',currency)
        else:
            try:
                currency=currency.upper()
            except (InvalidCurrencyError, TypeError, ValueError,AttributeError) as exc:
                raise InvalidCurrencyError(currency)
        if timestamp is None or not isinstance(timestamp,str) or not timestamp.strip():
            raise EmptyFieldError('timestamp',timestamp)
        else:
            
            try:
                timestamp=datetime.fromisoformat(timestamp)
            except (ValueError, TypeError,NaiveTimestampError) as exc:
                raise LedgerDomainError(timestamp)

        return LedgerEntry(entry_id,account_id,amount,
        currency,timestamp,source=self.source_name)

