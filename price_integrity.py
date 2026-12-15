"""Price-source and trading-date integrity helpers."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any


@dataclass(frozen=True)
class PriceQuote:
    price: float
    source: str
    as_of_date: date


def to_float(value: Any) -> float | None:
    """Convert provider numbers, including Turkish-formatted strings."""
    if isinstance(value, (int, float)):
        return float(value)
    if not isinstance(value, str):
        return None

    normalized = value.strip().replace(' ', '')
    if not normalized:
        return None
    if ',' in normalized:
        normalized = normalized.replace('.', '').replace(',', '.')
    try:
        return float(normalized)
    except ValueError:
        return None


def parse_provider_date(value: Any) -> date | None:
    """Parse the date formats currently returned by market providers."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if not isinstance(value, str):
        return None

    raw = value.strip()
    if not raw:
        return None

    for candidate in (raw, raw.split()[0], raw[:10]):
        for pattern in ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y"):
            try:
                return datetime.strptime(candidate, pattern).date()
            except ValueError:
                pass
    return None


def same_price_series(previous_source: Any, current_source: Any) -> bool:
    """Only prices produced by the same provider form a comparable series."""
    return (
        isinstance(previous_source, str)
        and bool(previous_source)
        and previous_source == current_source
    )


def extract_bigpara_quotes(value: Any, symbol: str) -> list[PriceQuote]:
    """Extract dated quotes only from records for the exact symbol."""
    quotes: list[PriceQuote] = []
    if isinstance(value, dict):
        normalized = {str(key).lower(): child for key, child in value.items()}
        response_symbol = str(normalized.get('sembol', '')).upper()
        provider_date = parse_provider_date(normalized.get('tarih'))
        if response_symbol == symbol.upper() and provider_date is not None:
            for key in ('kapanis', 'son', 'fiyat'):
                price = to_float(normalized.get(key))
                if price is not None and price > 0:
                    quotes.append(PriceQuote(price, 'bigpara', provider_date))
                    break
        for child in value.values():
            quotes.extend(extract_bigpara_quotes(child, symbol))
    elif isinstance(value, list):
        for child in value:
            quotes.extend(extract_bigpara_quotes(child, symbol))
    return quotes


def extract_borsa_current_before_quote(
    value: Any,
    symbol: str,
    target_date: date,
) -> PriceQuote | None:
    """Extract an exact-date index close from Borsa Istanbul's public response."""
    if not isinstance(value, dict) or value.get('status') != 'success':
        return None

    data = value.get('data')
    if not isinstance(data, dict) or str(data.get('code', '')).upper() != symbol.upper():
        return None

    # During the session ``current`` is today's live index value, while
    # ``before`` is the previous close. Accept either only when its own date
    # exactly matches the settlement date.
    for key in ('current', 'before'):
        record = data.get(key)
        if not isinstance(record, dict):
            continue
        as_of_date = parse_provider_date(record.get('lastCalculatedDate'))
        price = to_float(record.get('value'))
        if as_of_date == target_date and price is not None and price > 0:
            return PriceQuote(price, 'borsa_istanbul', as_of_date)
    return None
