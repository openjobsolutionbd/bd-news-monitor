#!/usr/bin/env python3
"""প্রথম আলোর সম্পাদকীয়র শিরোনাম, তারিখ ও লিংক public/editorial.json-এ রাখে (পুরো লেখা আনা হয় না, AI লাগে না)।"""
import json
from datetime import datetime, timedelta, timezone

from politics import ROOT, allowed, get, parse_sitemap_all

SITEMAP = "https://www.prothomalo.com/news_sitemap.xml"
PATH = "/opinion/editorial/"
OUT = ROOT / "public" / "editorial.json"
KEEP_DAYS = 60


def merge(old, new, now):
    items = {i["link"]: i for i in old + new if PATH in i["link"]}
    since = now - timedelta(days=KEEP_DAYS)
    kept = [i for i in items.values() if datetime.fromisoformat(i["published"]) >= since]
    return sorted(kept, key=lambda i: datetime.fromisoformat(i["published"]), reverse=True)


def main():
    if not allowed(SITEMAP):
        raise SystemExit("robots.txt অনুমতি দেয় না বা পড়া যায়নি")
    now = datetime.now(timezone.utc)
    old = json.loads(OUT.read_text(encoding="utf-8"))["items"] if OUT.exists() else []
    new = parse_sitemap_all(get(SITEMAP), now - timedelta(days=KEEP_DAYS))
    items = merge(old, new, now)
    print(f"সম্পাদকীয়: {len(items)}টি")
    OUT.write_text(json.dumps({"last_updated": now.isoformat(), "items": items}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
