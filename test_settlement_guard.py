import unittest
from datetime import date
from unittest.mock import Mock

from settlement_guard import expected_symbols, inspect_price_set


class SettlementGuardTests(unittest.TestCase):
    def test_expected_symbols_include_required_benchmarks(self):
        symbols = expected_symbols(date(2026, 12, 10))
        self.assertTrue({"XU100", "XU030", "XTUMY"}.issubset(symbols))

    def test_inspection_rejects_unknown_sources_and_symbols(self):
        target = date(2026, 12, 10)
        expected = expected_symbols(target)
        valid_symbol = next(iter(expected - {"XU100", "XU030", "XTUMY"}))
        response = Mock()
        response.data = [
            {"symbol": "XU100", "source": "yahoo_finance"},
            {"symbol": valid_symbol, "source": "bigpara"},
            {"symbol": "XU030", "source": "unknown"},
            {"symbol": "NOTREAL", "source": "yahoo_finance"},
        ]
        client = Mock()
        client.table.return_value.select.return_value.eq.return_value.execute.return_value = response

        returned_expected, present = inspect_price_set(client, target)

        self.assertEqual(expected, returned_expected)
        self.assertEqual({"XU100", valid_symbol}, present)


if __name__ == "__main__":
    unittest.main()
