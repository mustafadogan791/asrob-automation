import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from notification_schedule import is_notification_time


TZ = ZoneInfo("Europe/Istanbul")


class NotificationScheduleTests(unittest.TestCase):
    def test_morning_warning_is_allowed_at_scheduled_time(self):
        now = datetime(2026, 8, 27, 9, 20, tzinfo=TZ)
        self.assertTrue(is_notification_time("voting_closing", now))

    def test_morning_warning_is_blocked_when_hours_late(self):
        now = datetime(2026, 8, 27, 20, 41, tzinfo=TZ)
        self.assertFalse(is_notification_time("voting_closing", now))

    def test_poll_notification_is_blocked_after_window(self):
        now = datetime(2026, 8, 27, 19, 31, tzinfo=TZ)
        self.assertFalse(is_notification_time("poll_opened", now))

    def test_poll_notification_is_allowed_on_time(self):
        now = datetime(2026, 8, 27, 18, 40, tzinfo=TZ)
        self.assertTrue(is_notification_time("poll_opened", now))

    def test_weekend_notifications_are_blocked(self):
        now = datetime(2026, 8, 29, 18, 40, tzinfo=TZ)
        self.assertFalse(is_notification_time("poll_opened", now))

    def test_unscheduled_operator_alert_is_always_allowed(self):
        now = datetime(2026, 8, 29, 2, 0, tzinfo=TZ)
        self.assertTrue(is_notification_time("operations_alert", now))


if __name__ == "__main__":
    unittest.main()
