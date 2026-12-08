import unittest
from datetime import date

from bist_constituents import (
    CURRENT_BIST100_STOCKS,
    PREVIOUS_BIST100_STOCKS,
    stocks_for_settlement_date,
)


class BistConstituentTests(unittest.TestCase):
    def test_each_list_contains_exactly_100_unique_stocks(self):
        for stocks in (PREVIOUS_BIST100_STOCKS, CURRENT_BIST100_STOCKS):
            self.assertEqual(len(stocks), 100)
            self.assertEqual(len(set(stocks)), 100)

    def test_official_q4_change_has_27_entries_and_exits(self):
        old = set(PREVIOUS_BIST100_STOCKS)
        new = set(CURRENT_BIST100_STOCKS)
        self.assertEqual(len(new - old), 27)
        self.assertEqual(len(old - new), 27)

    def test_rollout_preserves_only_historical_poll_days(self):
        self.assertIs(
            stocks_for_settlement_date(date(2026, 12, 7)),
            PREVIOUS_BIST100_STOCKS,
        )
        self.assertIs(
            stocks_for_settlement_date(date(2026, 12, 8)),
            CURRENT_BIST100_STOCKS,
        )


if __name__ == '__main__':
    unittest.main()
