# Tech News — প্রকল্পের পূর্ণ বিবরণ (মানুষ ও AI সহকারীর জন্য)

কোনো AI বা ডেভেলপার কাজ শুরুর আগে এই ফাইল ও `DESIGN.md` পড়বেন। কোড আর এই ফাইলে অমিল হলে কোডই সত্য; তখন ফাইলটি ঠিক করুন। শেষ হালনাগাদ: ১ জানুয়ারি ২০২৭ (অ্যাপ সংস্করণ ১.০২০)।

## ১. কী বানানো হয়েছে, কেন

বাংলায় এআই প্রযুক্তি, আইসিটি ও শিক্ষা বিষয়ক খবরের একটি ব্যক্তিগত PWA। উদ্দেশ্য: বাছাই করা উৎসের খবর বিভাগ অনুযায়ী দেখা, সময় ও মনোযোগ বাঁচানো, জ্ঞান বাড়ানো।

## ২. মালিকের চাওয়া (বদলানোর আগে মাথায় রাখুন)

- মালিক কোডিং জানেন না। সহজ বাংলায় বোঝাতে হবে।
- কোনো খরচ নয় (ফ্রি সেবা), GitHub Actions মিনিট কম।
- পুরো খবর নয়, মাঝারি বাংলা সারাংশ। নাটকীয়তা, ভয় বা আশা দেখানো ভাষা নয়।
- দিন গোনা হবে বাংলাদেশ সময়ে (রাত ১২টা থেকে)।
- প্রধান আগ্রহ: বাংলাদেশে AI কোথায় যাচ্ছে; কোড না জেনে AI দিয়ে ওয়েবসাইট/অ্যাপ বানানো; উন্নত দেশের নতুন ধারণা আগে জানা; AI-এর বাস্তব ব্যবহার ও মূল্য।
- সাপ্তাহিক তালিকায় শুধু যাচাই করা গুরুত্বপূর্ণ খবর; কম হলেও সমস্যা নেই; সব লিংক রাখতে হবে।
- ট্যাব কম, উপরের অংশ পাতলা।
- প্রথম আলো ও ডেইলি স্টার একবার বাদ দেওয়া হয়েছিল (উপস্থাপনার ধরন অপছন্দ), পরে বাংলাদেশের AI খবরের জন্য আবার অনুমতি দেওয়া হয়।
- শিক্ষা বিষয়ক আলাদা উৎস এখনো যোগ হয়নি।

## ৩. কীভাবে চলে

```
GitHub Actions (.github/workflows/daily-news.yml)
  ├─ unit test
  ├─ fetch_news.py → public/news.json, dropped_news.json
  ├─ politics.py   → public/politics.json
  └─ deploy key দিয়ে কমিট ও push
Cloudflare Pages → public/ ফোল্ডার প্রকাশ করে
```

- সময়সূচি: cron `7 0,6,12,18 * * *` (UTC) = বাংলাদেশে ১২:০৭, ০৬:০৭, ১২:০৭ (দুপুর), ১৮:০৭। GitHub দেরি করতে পারে। হাতে চালাতে: Actions → Daily News Fetch → Run workflow।
- Secrets (মান কখনো ফাইলে বা চ্যাটে নয়): `GEMINI_API_KEY` (সারাংশ), `NEWS_DEPLOY_KEY` (বট সরাসরি main-এ push করে)।
- `main`-এ মানুষের/AI-এর পরিবর্তন যাবে **শাখা + Pull Request** দিয়ে।

## ৪. fetch_news.py

1. `config.json`-এর প্রতিটি ফিড পড়ে, ছাঁকে:
   - `use_rules` + `only_path_contains`: শুধু নির্দিষ্ট URL অংশের খবর (প্রথম আলো, Daily Star)।
   - `ai_filter`: শিরোনাম/বিবরণে AI শব্দ থাকতে হবে।
   - `build_filter`: app/website/no-code/build/tool ইত্যাদি শব্দ।
   - `tech_filter`: প্রযুক্তি শব্দ।
   - `bd_ai`: AI এবং বাংলাদেশ/ঢাকা দুটোই।
2. `per_day`: প্রতি উৎস থেকে দৈনিক সীমা। `days`: কত পুরনো লেখা নেওয়া যায় (ডিফল্ট ৩)।
3. একই রকম শিরোনাম (মিল ≥ ০.৬) একত্র হয় (`also_from`)।
4. `translate` খবরের জন্য মূল পাতার অনুচ্ছেদ পড়ে Gemini-তে ৫টা করে পাঠায় (`gemini-3.1-flash-lite`, না হলে `gemini-3.5-flash-lite`)। ফেরত আসে `title_bn`, `summary_bn`, `keep`।
5. `unwanted_news`-এ মিললে (`keep=false`) খবর বাদ; `dropped_news.json`-এ ৩০ দিন থাকে।
6. `retain_days` (১৪) ও `max_items_per_run` (৬০০) মেনে `news.json` লেখে। `feed_status` = প্রতি ফিডে ছাঁকনি পেরোনো খবরের সংখ্যা (০ হলে ফিড নষ্ট বা মিল নেই)।

## ৫. politics.py (দেশের খবর)

প্রথম আলো, যুগান্তর, bdnews24-এর news sitemap থেকে গত ৩০ ঘণ্টার শিরোনাম নেয় (robots.txt মেনে)। Gemini একই ঘটনার খবর দল করে (আগে `gemini-3.5-flash`); অন্তত দুই পত্রিকায় থাকলে নিরপেক্ষ বাংলা সারসংক্ষেপ হয়, সর্বোচ্চ ৮টি ঘটনা। ব্যর্থ হলে আগের ফাইল থাকে।

## ৬. ডেটা ফাইল

| ফাইল | কে লেখে | গঠন |
|---|---|---|
| `public/news.json` | বট | `last_updated, keywords, feed_status, items[]` (`category, source, title, title_bn, summary_bn, link, published, added, also_from, matched_by, matched_keywords`) |
| `public/politics.json` | বট | `last_updated, topics[]` (`title, summary, articles[]`) |
| `public/weekly.json` | হাতে | `weeks[]` → `label, items[]` (`section, title, text, links[{name,url}]`)। নতুন সপ্তাহ সবার ওপরে |
| `public/bd.json` | হাতে | `title, updated, items[]` (`title, text, links[]`) — "বাংলাদেশে AI কোন দিকে" |

## ৭. অ্যাপের পর্দা (public/index.html, বাড়তি লাইব্রেরি ছাড়া)

- **টেকনোলজি নিউজ** (ড্রপডাউন): বাংলাদেশ (`category` = বাংলাদেশ, নিচে bd.json), আন্তর্জাতিক (`AI`, `প্রযুক্তি`), নিজে বানাও।
- **সাপ্তাহিক**: weekly.json।
- **দেশের খবর**: politics.json।
- **সম্পাদকীয়**: editorial.json (`editorial.py`, প্রথম আলোর news sitemap থেকে শুধু শিরোনাম, তারিখ, লিংক; ৬০ দিন থাকে; পুরো লেখা আনা হয় না)। পড়া লেখার চিহ্ন `localStorage` কী `read-editorials`।
- দিন/রাত থিম (`localStorage` কী `theme`), নিচে সংস্করণ নম্বর।
- `public/sw.js` অ্যাপের স্থির ফাইল ক্যাশ করে।

## ৮. পরিবর্তনের নিয়ম

- ডিজাইন বদলালে `DESIGN.md`-ও হালনাগাদ।
- অ্যাপের ফাইল বদলালে `index.html`-এর সংস্করণ নম্বর ও `sw.js`-এর `CACHE_VERSION` বাড়ান।
- পরীক্ষা: `pip install -r requirements.txt && python -m unittest discover -s tests`
- সাপ্তাহিক তালিকা নিজে তৈরি হয় না; মালিক চাইলে কোনো AI সহকারী খোঁজ করে, যাচাই করে `weekly.json`-এ যোগ করবে। Reuters/AP/BBC, প্রতিষ্ঠানের ঘোষণা বা গবেষণা সাময়িকী অগ্রাধিকার পাবে।

## ৯. জানা সীমাবদ্ধতা

- ফ্রি Gemini-র সীমা বদলাতে পারে; AI সারাংশে ভুল হতে পারে।
- পেওয়াল থাকা সাইটে সারাংশ ছোট বা অসম্পূর্ণ হতে পারে।
- কীওয়ার্ড ছাঁকনিতে অপ্রাসঙ্গিক খবর ঢুকতে পারে, বিশেষ করে "নিজে বানাও"-এ।
- The Business Standard, Dhaka Tribune, Financial Express, bdnews24, BSS-এর যে RSS ঠিকানা পরীক্ষা করা হয়েছিল, সেগুলো থেকে কিছু আসেনি।
- `bd.json` ও `weekly.json` নিজে থেকে হালনাগাদ হয় না।
