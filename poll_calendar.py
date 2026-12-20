"""Poll creation calendar helpers."""

from datetime import date, timedelta

from market_holidays import is_market_day


def upcoming_business_days(day: date, count: int = 5) -> list[date]:
    """Return the next ``count`` trading days after ``day``."""
    if count < 0:
        raise ValueError("count negatif olamaz")

    result: list[date] = []
    candidate = day
    while len(result) < count:
        candidate += timedelta(days=1)
        if is_market_day(candidate):
            result.append(candidate)
    return result


def next_business_day(day: date) -> date:
    """Return the next trading day after ``day``."""
    return upcoming_business_days(day, count=1)[0]
