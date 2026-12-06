from src.domain.models import LedgerEntry
from src.domain.exceptions import EmptyFieldError, InvalidCurrencyError, NaiveTimestampError, LedgerDomainError
from pathlib import Path
from src.connectors.base import BaseDataSource
from collections.abc import Iterator
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
class CsvStatementSource(BaseDataSource):

    def __init__(self,filepath:str|Path)->None:
        self.filepath=filepath
    @property
    def source_name(self)->str:
        return "csv_statement"

    def fetch(self) -> Iterator[dict[str, object]]:
      with open(file=self.filepath, mode='r', encoding='utf-8', newline='') as f:
        reader = csv.reader(f)
        header=[h.strip().lower() for h in next(reader,[])]
        for row in reader:
            yield{
                header:value.strip()
                for header,value in zip(header,row)
            }


    def normalize(self,raw_record:dict[str,object])->LedgerEntry:
        entry_id  =raw_record.get('entry_id')
        account_id=raw_record.get('account_id')
        amount    =raw_record.get('amount')
        currency  =raw_record.get('currency')
        # timestamp =datetime.fromisoformat(raw_record['timestamp'])
        timestamp=raw_record.get('timestamp')
        # return LedgerEntry(entry_id,account_id,amount,
        # currency,timestamp,source=self.source_name)
        
        if entry_id is None:
            raise EmptyFieldError('entry_id',entry_id)

        if account_id is None:
            raise EmptyFieldError('account_id',account_id)
        if amount is None:
            raise EmptyFieldError('amount',amount)
        else:
            try:
               amount=Decimal(amount)
            except (InvalidOperation, TypeError, ValueError) as e:
                raise LedgerDomainError()
        if currency is None:
            raise EmptyFieldError('currency',currency)
        else:
            try:
                currency=currency.upper()
            except (InvalidCurrencyError, TypeError, ValueError,AttributeError) as exc:
                raise LedgerDomainError()
        if timestamp is None:
            raise EmptyFieldError('timestamp',timestamp)
        else:
            
            try:
                timestamp=datetime.fromisoformat(timestamp)
            except (ValueError, TypeError) as exc:
                raise LedgerDomainError

        return LedgerEntry(entry_id,account_id,amount,
        currency,timestamp,source=self.source_name)

