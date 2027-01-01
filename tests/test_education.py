import unittest
from datetime import datetime, timezone

import education


class EducationTest(unittest.TestCase):
    def test_levels(self):
        x = "https://x.test/bangladesh/a"
        self.assertEqual(education.level_of("উচ্চ মাধ্যমিক পরীক্ষা", x), "উচ্চ মাধ্যমিক")
        self.assertEqual(education.level_of("মাধ্যমিক পর্যায়ে নতুন বই", x), "মাধ্যমিক")
        self.assertEqual(education.level_of("অনার্স ভর্তি শুরু", x), "জাতীয় বিশ্ববিদ্যালয়")
        # য় আলাদা দুই অক্ষরে লেখা থাকলেও মিলবে
        self.assertEqual(education.level_of("প্রাথমিক বিদ্যাল\u09af\u09bcে নিয়োগ", x), "প্রাথমিক")
        self.assertEqual(education.level_of("নতুন নির্দেশনা", "https://x.test/education/a"), "অন্যান্য")
        self.assertIsNone(education.level_of("বাজারে সবজির দাম", x))

    def test_merge_keeps_summary_and_drops_skipped_and_old(self):
        now = datetime(2027, 1, 2, tzinfo=timezone.utc)
        item = lambda n, d: {"link": f"https://x.test/education/{n}", "title": "খবর", "published": d}
        old = [dict(item("a", "2027-01-01T00:00:00+00:00"), summary="স"), item("o", "2026-12-01T00:00:00+00:00")]
        found = [item("a", "2027-01-01T00:00:00+00:00"), item("s", "2027-01-01T00:00:00+00:00")]
        got = education.merge(old, found, {"https://x.test/education/s"}, now)
        self.assertEqual([(i["link"][-1], i["summary"]) for i in got], [("a", "স")])


if __name__ == "__main__":
    unittest.main()
