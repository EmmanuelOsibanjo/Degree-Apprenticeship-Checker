import sqlite3
import unittest
from datetime import date

import tracker


class TrackerTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        tracker.load(self.db)

    def tearDown(self):
        self.db.close()

    def test_closing_window_excludes_passed_dates(self):
        rows = tracker.closing_soon(self.db, 30, today=date(2027, 1, 1))
        self.assertTrue(rows)
        self.assertTrue(all("2027-01-01" <= r[3] <= "2027-01-31" for r in rows))

    def test_location_search(self):
        rows = tracker.by_location(self.db, "bristol")
        self.assertTrue(rows)
        self.assertTrue(all("Bristol" in r[2] for r in rows))


if __name__ == "__main__":
    unittest.main()