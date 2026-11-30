from datetime import datetime,timezone
from decimal import Decimal
from dataclasses import dataclass


@dataclass(frozen=True)
class LedgerEntry:
    entry_id: str
    account_id: str
    amount: Decimal
    currency: str
    timestamp: datetime
    source: str
    def __post_init__(self)->None:
        if self.entry_id is None or (isinstance(self.entry_id,str) and not self.entry_id.strip()):
            raise ValueError(f'entry_id must have value')
        if self.account_id is None or (isinstance(self.account_id,str) and not self.account_id.strip()):
            raise ValueError(f'account id must have value')
        if self.source is None or (isinstance(self.source,str) and not self.source.strip()):
            raise ValueError(f'source must have value')
        if not isinstance(self.amount,Decimal):
            raise TypeError('Amount must be in Decimal format')
        if self.amount<=Decimal("0"):
            raise ValueError('Amount must be positive')
        
        if (
            not isinstance(self.currency, str)
            or len(self.currency) != 3
            or not self.currency.isalpha()
            or not self.currency.isupper()
        ):
            raise ValueError("Currency must be a 3-letter uppercase code")
        if(self.timestamp.tzinfo is  None or self.timestamp.tzinfo.utcoffset(self.timestamp) is  None ):
            raise ValueError('Timezone must be valid one')

        