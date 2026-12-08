import json
from datetime import datetime
from decimal import Decimal, InvalidOperation
from src.domain.exceptions import EmptyFieldError, LedgerDomainError,InvalidAmountError
from urllib.error import HTTPError, URLError
import urllib.request
from src.domain.models import AssetQuote
from collections.abc import Iterator
from src.connectors.base import BaseDataSource

class ApiQuoteSource(BaseDataSource):

    def __init__(self,source:str,url:str)->None:
        self.source=source
        self.url=url
    @property
    def source_name(self)->str:
        return self.source

    def fetch(self)->Iterator[dict[str,object]]:
        try:
          with urllib.request.urlopen(self.url,timeout=30) as response:
              data=response.read().decode('utf-8')
              records=json.loads(data,parse_float=Decimal)
              
              if(isinstance(records,dict)):
                  yield records
              elif(isinstance(records,list)):
                  for record in records:
                      if not isinstance(record,dict):
                        raise TypeError("Each record must be a dictionary")
                      yield record
              else:
                  raise json.JSONDecodeError("Expected a JSON object or list",data,0)


        except HTTPError as e:
          raise RuntimeError(
            "Error while connecting to target system"
        ) from e

        except URLError as e:
         raise RuntimeError(
            "Error while accessing the URL"
        ) from e

        except TimeoutError as e:
         raise RuntimeError(
            "Request timed out after 30 seconds"
        ) from e


    def normalize(self,raw_records:dict[str,object])->AssetQuote:
        symbol=raw_records.get('symbol')
        price=raw_records.get('price')
        quote_currency= raw_records.get('quote_currency')
        as_of= raw_records.get('as_of')
        

        if not isinstance(symbol, str):
            raise EmptyFieldError("symbol", symbol)

        symbol = symbol.strip().upper()

        if not symbol:
            raise EmptyFieldError("symbol", symbol)

        if price is None:
            raise EmptyFieldError("price", price)

        if isinstance(price, bool):
            raise TypeError("price must not be a boolean")

        if isinstance(price, str):
            price = price.strip()

            if not price:
                raise EmptyFieldError("price", price)

        elif not isinstance(price, (Decimal, int)):
            raise TypeError("price must be Decimal, int or str")

        try:
            price = Decimal(price)

            if not price.is_finite():
                raise InvalidOperation("Price must be finite")

        except (InvalidOperation, TypeError, ValueError) as e:
            raise InvalidAmountError(price) from e


        if not isinstance(quote_currency, str):
            raise EmptyFieldError(
                "quote_currency", quote_currency
            )

        quote_currency = quote_currency.strip().upper()

        if not quote_currency:
            raise EmptyFieldError(
                "quote_currency", quote_currency
            )


        if not isinstance(as_of, str) or not as_of.strip():
            raise EmptyFieldError("as_of", as_of)

        try:
            as_of = datetime.fromisoformat(as_of.strip())

        except ValueError as e:
            raise LedgerDomainError(as_of) from e


        return AssetQuote(
            symbol=symbol,
            price=price,
            quote_currency=quote_currency,
            as_of=as_of,
            source=self.source_name
        )
