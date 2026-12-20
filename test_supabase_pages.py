import unittest

from supabase_pages import fetch_all


class FakeQuery:
    """PostgREST gibi istek başına en fazla ``cap`` satır döndürür."""

    def __init__(self, rows, cap=1000):
        self.rows, self.cap = rows, cap

    def range(self, start, end):
        self.start, self.end = start, end
        return self

    def execute(self):
        page = self.rows[self.start:self.end + 1][:self.cap]
        return type("Response", (), {"data": page})()


class FetchAllTests(unittest.TestCase):
    def test_reads_every_page(self):
        for count in (0, 1, 999, 1000, 1001, 2000, 2575):
            rows = [{"id": index} for index in range(count)]
            self.assertEqual(fetch_all(lambda: FakeQuery(rows)), rows)

    def test_lower_server_cap_does_not_lose_rows(self):
        rows = [{"id": index} for index in range(1250)]
        self.assertEqual(fetch_all(lambda: FakeQuery(rows, cap=500)), rows)


if __name__ == "__main__":
    unittest.main()
