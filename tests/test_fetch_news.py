import unittest
from datetime import datetime, timezone
import time

from fetch_news import classify_entry, matched_keywords, parse_date


class NewsClassificationTests(unittest.TestCase):
    def test_daily_star_technology_section_is_included_by_path(self):
        result = classify_entry(
            {"title": "A new report", "link": "https://www.thedailystar.net/tech-startup/news/example"},
            ["/technology", "/tech-startup"],
            ["প্রযুক্তি"],
        )
        self.assertEqual(result, (True, "বিভাগ", []))

    def test_english_keyword_is_detected(self):
        result = classify_entry(
            {"title": "New cybersecurity tools announced", "link": "https://example.com/news/123"},
            [],
            ["cybersecurity"],
        )
        self.assertEqual(result, (True, "কীওয়ার্ড", ["cybersecurity"]))

    def test_ai_is_matched_as_a_separate_word(self):
        self.assertEqual(matched_keywords("AI tools improve software", ["AI"]), ["AI"])
        self.assertEqual(matched_keywords("Email tools improve software", ["AI"]), [])

    def test_prothom_alo_allowlist_cannot_be_bypassed_by_keyword(self):
        result = classify_entry(
            {"title": "প্রযুক্তি সংবাদ", "link": "https://www.prothomalo.com/technology/news/example"},
            ["/technology"],
            ["প্রযুক্তি"],
            ["/technology/artificial-intelligence"],
        )
        self.assertEqual(result, (False, None, []))

    def test_iso_date_is_parsed(self):
        expected = datetime(2026, 12, 29, 12, 30, tzinfo=timezone.utc)
        self.assertEqual(parse_date({"published": "2026-12-29T12:30:00Z"}), expected)

    def test_feedparser_parsed_date_is_used(self):
        expected = datetime(2026, 12, 29, 12, 30, tzinfo=timezone.utc)
        value = time.gmtime(expected.timestamp())
        self.assertEqual(parse_date({"published_parsed": value}), expected)


if __name__ == "__main__":
    unittest.main()
