from pathlib import Path
from src.connectors.base import BaseDataSource
from collections.abc import Iterator
import csv
from datetime import datetime
from src.domain.models import LedgerEntry
from decimal import Decimal
class CsvStatementSource(BaseDataSource):

    def __init__(self,filepath:str|Path)->None:
        self.filepath=filepath
    @property
    def source_name(self)->str:
        return "csv_statement"

    def fetch(self) -> Iterator[dict[str, object]]:
      with open(file=self.filepath, mode='r', encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield {
                'entry_id': row['entry_id'],
                'account_id': row['account_id'],
                'amount': row['amount'],
                'currency': row['currency'],
                'timestamp': row['timestamp']
            }

    def normalize(self,raw_record:dict[str,object])->LedgerEntry:
        entry_id  =raw_record['entry_id']
        account_id=raw_record['account_id']
        amount    =Decimal(raw_record['amount'])
        currency  =raw_record['currency']
        timestamp =datetime.fromisoformat(raw_record['timestamp'])
        return LedgerEntry(entry_id,account_id,amount,
        currency,timestamp,source=self.source_name)
