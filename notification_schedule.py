"""Safety windows for user-facing scheduled notifications."""

from datetime import datetime, time
from typing import Optional
from zoneinfo import ZoneInfo


ISTANBUL_TZ = ZoneInfo("Europe/Istanbul")

NOTIFICATION_WINDOWS = {
    "voting_closing": (time(9, 10), time(9, 35)),
    "results_ready": (time(18, 20), time(19, 0)),
    "poll_opened": (time(18, 35), time(19, 0)),
}


def is_notification_time(
    notification_type: str,
    now: Optional[datetime] = None,
) -> bool:
    """Return whether a scheduled notification is still timely."""
    window = NOTIFICATION_WINDOWS.get(notification_type)
    if window is None:
        return True

    current = now or datetime.now(ISTANBUL_TZ)
    if current.tzinfo is None:
        current = current.replace(tzinfo=ISTANBUL_TZ)
    current = current.astimezone(ISTANBUL_TZ)
    if current.weekday() >= 5:
        return False

    start, end = window
    return start <= current.time().replace(tzinfo=None) <= end
