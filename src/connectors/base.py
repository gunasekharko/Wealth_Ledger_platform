from pathlib import Path
from datetime import datetime
from decimal import Decimal
import csv
from src.domain.models import LedgerEntry, AssetQuote
from collections.abc import Iterator
from abc import ABC, abstractmethod

class BaseDataSource(ABC):
    @property
    @abstractmethod
    def source_name(self)->str:
        pass

    @abstractmethod
    def fetch(self)->Iterator[dict[str,object]]:
        pass
    
    @abstractmethod
    def normalize(self,raw_record:dict[str,object])-> LedgerEntry | AssetQuote:
        pass

    def ingest(self)->list[LedgerEntry|AssetQuote]:
        ingest_record=[]
        for data in self.fetch():
           normalised_record=self.normalize(data)
           ingest_record.append(normalised_record)
        return ingest_record


