import unittest
from datetime import datetime, timezone

import politics


class PoliticsTest(unittest.TestCase):
    def test_parse_sitemap_skips_sport_and_old(self):
        def url(path, date):
            return (f"<url><loc>https://x.test/{path}</loc><news:news><news:publication_date>{date}</news:publication_date>"
                    "<news:title><![CDATA[শিরোনাম]]></news:title></news:news></url>")
        xml = ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
               'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">'
               + url("politics/a", "2026-12-31T10:00:00+06:00") + url("cricket/b", "2026-12-31T10:00:00+06:00")
               + url("politics/c", "2026-12-01T10:00:00+06:00") + "</urlset>")
        got = politics.parse_sitemap(xml, "প", datetime(2026, 12, 30, tzinfo=timezone.utc))
        self.assertEqual([x["link"] for x in got], ["https://x.test/politics/a"])

    def test_pick_topics_needs_two_papers(self):
        items = [{"source": s} for s in ["ক", "ক", "খ", "গ"]]
        topics = politics.pick_topics([[0, 1], [0, 2, 1, 99], [2, 3]], items)
        self.assertEqual([[x["source"] for x in t] for t in topics], [["ক", "খ"]])

    def test_as_groups_accepts_other_shapes(self):
        self.assertEqual(politics.as_groups({"groups": [{"ids": ["1", 2]}, [3]]}), [[1, 2], [3]])
        self.assertEqual(politics.as_groups(None), [])


if __name__ == "__main__":
    unittest.main()
