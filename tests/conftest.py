from datetime import datetime,timezone
import pytest


@pytest.fixture()
def utc_timestamp()->datetime:
    return datetime(2026, 12, 2, 13, 30, 0, tzinfo=timezone.utc)
    
    