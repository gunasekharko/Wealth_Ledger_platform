
import pytest

from decimal import Decimal
from datetime import datetime, timezone

from src.connectors.csv_source import CsvStatementSource
from src.domain.models import LedgerEntry
from src.domain.exceptions import (
    EmptyFieldError,
    InvalidAmountError,
    LedgerDomainError,
)


def create_csv(tmp_path, content):
    file_path = tmp_path / "statement.csv"
    file_path.write_text(content, encoding="utf-8")
    return file_path


# --------------------------------------------------
# 1. Messy Valid CSV
# --------------------------------------------------

def test_csv_ingestion_handles_messy_valid_csv(tmp_path):

    csv_content = (
        " Entry_ID , ACCOUNT_ID , Amount , Currency , Timestamp \n"
        " TXN001 , ACC001 , 50000.00 , inr , 2026-12-01T10:30:00+00:00 \n"
        " TXN002 , ACC002 , 2500.50 , usd , 2026-12-02T11:45:00+00:00 \n"
    )

    file_path = create_csv(tmp_path, csv_content)

    source = CsvStatementSource(file_path)

    result = source.ingest()

    assert len(result) == 2

    assert all(isinstance(entry, LedgerEntry) for entry in result)

    assert result[0].entry_id == "TXN001"
    assert result[0].account_id == "ACC001"
    assert result[0].amount == Decimal("50000.00")
    assert result[0].currency == "INR"
    assert result[0].timestamp == datetime(
        2026, 12, 1, 10, 30, tzinfo=timezone.utc
    )

    assert result[1].entry_id == "TXN002"
    assert result[1].account_id == "ACC002"
    assert result[1].amount == Decimal("2500.50")
    assert result[1].currency == "USD"


# --------------------------------------------------
# 2. Corrupt CSV Rows
# --------------------------------------------------

@pytest.mark.parametrize(
    "corrupt_row",
    [
        # Missing column
        "TXN001,ACC001,50000.00,INR",

        # Extra column
        "TXN001,ACC001,50000.00,INR,2026-12-01T10:30:00+00:00,EXTRA",
    ],
)
def test_csv_ingestion_raises_error_for_invalid_column_count(
    tmp_path, corrupt_row
):

    csv_content = (
        "entry_id,account_id,amount,currency,timestamp\n"
        f"{corrupt_row}\n"
    )

    file_path = create_csv(tmp_path, csv_content)

    source = CsvStatementSource(file_path)

    with pytest.raises(LedgerDomainError):
        source.ingest()


# --------------------------------------------------
# 3. Empty Required Field
# --------------------------------------------------

def test_csv_ingestion_raises_error_for_empty_required_field(tmp_path):

    csv_content = (
        "entry_id,account_id,amount,currency,timestamp\n"
        "TXN001,,50000.00,INR,2026-12-01T10:30:00+00:00\n"
    )

    file_path = create_csv(tmp_path, csv_content)

    source = CsvStatementSource(file_path)

    with pytest.raises(EmptyFieldError):
        source.ingest()


# --------------------------------------------------
# 4. Invalid Amount
# --------------------------------------------------

def test_csv_ingestion_raises_error_for_invalid_amount(tmp_path):

    csv_content = (
        "entry_id,account_id,amount,currency,timestamp\n"
        "TXN001,ACC001,abc,INR,2026-12-01T10:30:00+00:00\n"
    )

    file_path = create_csv(tmp_path, csv_content)

    source = CsvStatementSource(file_path)

    with pytest.raises(InvalidAmountError):
        source.ingest()


# --------------------------------------------------
# 5. Invalid Timestamp
# --------------------------------------------------

def test_csv_ingestion_raises_error_for_invalid_timestamp(tmp_path):

    csv_content = (
        "entry_id,account_id,amount,currency,timestamp\n"
        "TXN001,ACC001,50000.00,INR,not-a-date\n"
    )

    file_path = create_csv(tmp_path, csv_content)

    source = CsvStatementSource(file_path)

    with pytest.raises(LedgerDomainError):
        source.ingest()
