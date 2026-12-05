from src.domain.exceptions import InvalidAmountError
from src.domain.models import LedgerEntry
from src.connectors.csv_source import CsvStatementSource
from decimal import Decimal
from collections.abc import Iterator
from src.connectors.base import BaseDataSource
import pytest


class DummySource(BaseDataSource):

    @property
    def source_name(self) -> str:
        return "dummy"

    def fetch(self) -> Iterator[dict[str, object]]:
        return iter([])

    def normalize(self, raw_record):
        return raw_record

class DummySubclass(BaseDataSource):
    @property
    def source_name(self) -> str:
        return "dummy"

    def fetch(self) -> Iterator[dict[str, object]]:
        return iter([])



def test_base_data_source_cannot_be_instantiated():
    with pytest.raises(TypeError):
        BaseDataSource()  #type: ignore


def test_dummy_source_can_be_instantiated():
    source=DummySource()

    assert source.source_name=='dummy'
    assert isinstance(source,BaseDataSource)

def test_csv_ingestion_returns_two_ledger_entries(tmp_path):

    csv_file = tmp_path / "transactions.csv"

    csv_file.write_text(
        "entry_id,account_id,amount,currency,timestamp\n"
        "TXN001,ACC001,50000.00,INR,2026-12-01T10:00:00+05:30\n"
        "TXN002,ACC001,1500.00,INR,2026-12-02T11:30:00+05:30\n"
    )

    source = CsvStatementSource(csv_file)

    result = source.ingest()

    assert len(result) == 2
    assert all(isinstance(entry, LedgerEntry) for entry in result)

    assert result[0].entry_id == "TXN001"
    assert result[0].amount == Decimal("50000.00")
    assert result[0].source == "csv_statement"

    assert result[1].entry_id == "TXN002"
    assert result[1].amount == Decimal("1500.00")
    assert result[1].source == "csv_statement"

def test_csv_rejects_negative_amount(tmp_path):
    csv_file = tmp_path / "transactions.csv"
    csv_file.write_text(
        "entry_id,account_id,amount,currency,timestamp\n"
        "TXN001,ACC001,-50000.00,INR,2026-12-01T10:00:00+05:30\n"
    )
    with pytest.raises(InvalidAmountError):
        CsvStatementSource(csv_file).ingest()

def test_sub_class_implementation_error():
    with pytest.raises(TypeError):
         source=DummySubclass() #type:ignore
