#!/usr/bin/env python3
"""দেশের শিক্ষার খবর (প্রাথমিক থেকে বিশ্ববিদ্যালয়) public/education.json-এ রাখে, সাধ্যমতো বাংলা সারাংশসহ।"""
import json
import os
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

from fetch_news import article_text, needs_critique, summarize
from politics import ROOT, allowed, get, load_config, parse_sitemap

OUT = ROOT / "public" / "education.json"
KEEP_DAYS = 14
SUMMARIES_PER_RUN = 30  # ফ্রি Gemini-র সীমার জন্য; বাকিগুলো পরের বার

# উপর থেকে নিচে মিলানো হয়, প্রথম যেটা মেলে সেটাই বিভাগ
LEVELS = [
    ("জাতীয় বিশ্ববিদ্যালয়", ["জাতীয় বিশ্ববিদ্যালয়", "অনার্স", "ডিগ্রি", "স্নাতক (পাস)"]),
    ("উচ্চ মাধ্যমিক", ["উচ্চ মাধ্যমিক", "উচ্চমাধ্যমিক", "এইচএসসি", "একাদশ", "দ্বাদশ", "আলিম"]),
    ("প্রাথমিক", ["প্রাথমিক বিদ্যালয়", "প্রাথমিক শিক্ষা", "প্রাথমিকের", "প্রাথমিকে", "প্রাইমারি", "প্রাক্-প্রাথমিক"]),
    ("মাধ্যমিক", ["মাধ্যমিক", "এসএসসি", "মাউশি", "স্কুল", "নবম শ্রেণি", "দশম শ্রেণি", "দাখিল", "পাঠ্যবই"]),
    ("বিশ্ববিদ্যালয় ও ভর্তি", ["বিশ্ববিদ্যালয়", "ভর্তি পরীক্ষা", "ভর্তি আবেদন", "ইউজিসি", "মেডিকেল ভর্তি", "গুচ্ছ"]),
]
OTHER = "অন্যান্য"
GENERAL = ["শিক্ষা মন্ত্র", "শিক্ষামন্ত্রী", "শিক্ষা বোর্ড", "শিক্ষক", "শিক্ষার্থী", "শিক্ষাপ্রতিষ্ঠান", "মাদ্রাসা",
           "কারিগরি শিক্ষা", "কলেজ", "এনটিআরসিএ", "বৃত্তি", "এমপিও"]
UNWANTED = ["News that is not about education in Bangladesh: e.g. crime, accidents, deaths or party politics that "
            "merely involve a student or teacher, or education news only about another country"]


def norm(text):
    """য় দুইভাবে লেখা যায়; মেলানোর আগে এক রূপে আনা হয়।"""
    return text.replace("\u09df", "\u09af\u09bc")


def level_of(title, link):
    """শিক্ষার খবর হলে বিভাগের নাম, না হলে None।"""
    text = norm(title)
    for name, words in LEVELS:
        if any(norm(w) in text for w in words):
            return name
    section = urlsplit(link).path.lower().split("/")[1:-1]
    if any(s.startswith(("education", "campus", "admission")) for s in section) or any(norm(w) in text for w in GENERAL):
        return OTHER
    return None


def merge(old, found, skipped, now):
    items = {i["link"]: i for i in old}
    for x in found:
        level = level_of(x["title"], x["link"])
        if level and x["link"] not in items and x["link"] not in skipped:
            items[x["link"]] = dict(x, level=level, title=" ".join(x["title"].split()))
    since = now - timedelta(days=KEEP_DAYS)
    kept = [i for i in items.values() if datetime.fromisoformat(i["published"]) >= since]
    return sorted(kept, key=lambda i: datetime.fromisoformat(i["published"]), reverse=True)


def main():
    now = datetime.now(timezone.utc)
    found = []
    for src in load_config()["education_sources"]:
        try:
            if not allowed(src["sitemap"]):
                print(f"::warning::{src['name']}: অনুমতি নেই")
                continue
            found += parse_sitemap(get(src["sitemap"]), src["name"], now - timedelta(days=3), limit=None)
        except Exception as e:
            print(f"::warning::{src['name']}: {e}")
    data = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    skipped = data.get("skipped", [])
    items = merge(data.get("items", []), found, set(skipped), now)

    if os.environ.get("GEMINI_API_KEY"):
        todo = [i for i in items if ("summary" not in i or needs_critique(i)) and allowed(i["link"])][:SUMMARIES_PER_RUN]
        for start in range(0, len(todo), 5):
            batch = todo[start:start + 5]
            for x in batch:
                x["_text"] = article_text(x["link"], "")
            for x in summarize(batch, UNWANTED):
                x.pop("title_bn")
                summary, drop = x.pop("summary_bn"), x.pop("_drop")
                if "summary" in x:  # আগের খবর: শুধু সমালোচনা যোগ হয়েছে
                    continue
                x["summary"] = summary
                if drop:
                    skipped.append(x["link"])
            for x in batch:
                x.pop("_text", None)
            time.sleep(5)
        items = [i for i in items if i["link"] not in set(skipped)]

    print(f"শিক্ষার খবর: {len(items)}টি, সারাংশসহ {sum('summary' in i for i in items)}টি")
    OUT.write_text(json.dumps({"last_updated": now.isoformat(), "items": items, "skipped": skipped[-1000:]},
                              ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
