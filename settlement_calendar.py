"""Settlement date selection that is safe when GitHub schedules run late."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from market_holidays import is_market_day


ISTANBUL_TZ = ZoneInfo("Europe/Istanbul")
CLOSE_READY_TIME = time(18, 30)


def previous_business_day(day: date) -> date:
    """Return the latest trading day strictly before ``day``."""
    candidate = day - timedelta(days=1)
    while not is_market_day(candidate):
        candidate -= timedelta(days=1)
    return candidate


def latest_closed_business_day(now: datetime | None = None) -> date:
    """Return the latest trading day whose BIST close should already be available.

    Before 18:30 Istanbul time, today's market is not considered settled. This
    also makes a GitHub job delayed past midnight safely pick the prior session.
    """
    current = now or datetime.now(ISTANBUL_TZ)
    if current.tzinfo is None:
        current = current.replace(tzinfo=ISTANBUL_TZ)
    else:
        current = current.astimezone(ISTANBUL_TZ)

    today = current.date()
    if is_market_day(today) and current.time() >= CLOSE_READY_TIME:
        return today
    return previous_business_day(today)


if __name__ == "__main__":
    print(latest_closed_business_day().isoformat())
