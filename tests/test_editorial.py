import unittest
from datetime import datetime, timezone

import editorial


class EditorialTest(unittest.TestCase):
    def test_keeps_only_recent_unique_editorials(self):
        a = {"link": "https://www.prothomalo.com/opinion/editorial/a", "published": "2027-01-01T00:00:00+06:00"}
        old = {"link": "https://www.prothomalo.com/opinion/editorial/b", "published": "2026-09-01T00:00:00+06:00"}
        other = {"link": "https://www.prothomalo.com/opinion/column/c", "published": "2027-01-01T00:00:00+06:00"}
        now = datetime(2027, 1, 2, tzinfo=timezone.utc)
        self.assertEqual(editorial.merge([a, old], [a, other], now), [a])
