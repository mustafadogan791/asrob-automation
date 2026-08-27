import unittest
from datetime import date

from poll_calendar import next_business_day, upcoming_business_days


class PollCalendarTests(unittest.TestCase):
    def test_weekday_returns_following_weekdays(self):
        self.assertEqual(
            upcoming_business_days(date(2026, 8, 27), count=3),
            [date(2026, 8, 28), date(2026, 8, 31), date(2026, 9, 1)],
        )

    def test_friday_skips_weekend(self):
        self.assertEqual(
            next_business_day(date(2026, 8, 28)),
            date(2026, 8, 31),
        )

    def test_zero_count_returns_empty_list(self):
        self.assertEqual(upcoming_business_days(date(2026, 8, 27), 0), [])

    def test_negative_count_is_rejected(self):
        with self.assertRaises(ValueError):
            upcoming_business_days(date(2026, 8, 27), -1)


if __name__ == '__main__':
    unittest.main()
