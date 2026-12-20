import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from settlement_calendar import latest_closed_business_day


ISTANBUL = ZoneInfo("Europe/Istanbul")


class SettlementCalendarTests(unittest.TestCase):
    def test_weekday_after_close_uses_today(self):
        now = datetime(2026, 12, 4, 18, 40, tzinfo=ISTANBUL)
        self.assertEqual(latest_closed_business_day(now).isoformat(), "2026-12-04")

    def test_delayed_run_after_midnight_uses_previous_day(self):
        now = datetime(2026, 12, 5, 1, 38, tzinfo=ISTANBUL)
        self.assertEqual(latest_closed_business_day(now).isoformat(), "2026-12-04")

    def test_morning_catchup_uses_previous_business_day(self):
        now = datetime(2026, 12, 8, 7, 30, tzinfo=ISTANBUL)
        self.assertEqual(latest_closed_business_day(now).isoformat(), "2026-12-07")

    def test_monday_morning_uses_friday(self):
        now = datetime(2026, 12, 7, 7, 30, tzinfo=ISTANBUL)
        self.assertEqual(latest_closed_business_day(now).isoformat(), "2026-12-04")


    def test_holiday_evening_keeps_previous_session(self):
        now = datetime(2027, 1, 1, 18, 40, tzinfo=ISTANBUL)
        self.assertEqual(latest_closed_business_day(now).isoformat(), "2026-12-31")

    def test_monday_after_holiday_weekend(self):
        now = datetime(2027, 1, 4, 7, 30, tzinfo=ISTANBUL)
        self.assertEqual(latest_closed_business_day(now).isoformat(), "2026-12-31")


if __name__ == "__main__":
    unittest.main()
