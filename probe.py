import urllib.request, urllib.robotparser, feedparser, re
UA='bd-news-monitor/1.0 (+https://github.com/openjobsolutionbd/bd-news-monitor)'
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=25) as r: return r.read()
sites={'https://www.prothomalo.com':['/feed/','/stories.rss'],
 'https://www.bd-pratidin.com':['/rss.xml','/feed','/rss'],
 'https://www.kalerkantho.com':['/rss.xml','/feed','/rss'],
 'https://bangla.bdnews24.com':['/?widgetName=rssfeed','/feed'],
 'https://www.jugantor.com':['/feed/rss.xml','/rss.xml','/feed']}
for base,paths in sites.items():
    try: robots=get(base+'/robots.txt').decode('utf-8','ignore')
    except Exception as e: print('RES',base,'robots-unreadable',str(e)[:60]); continue
    rp=urllib.robotparser.RobotFileParser(); rp.parse(robots.splitlines())
    maps=[l.split(':',1)[1].strip() for l in robots.splitlines() if l.lower().startswith('sitemap:')]
    print('RES',base,'sitemaps',maps[:8])
    for u in [base+p for p in paths]+[m for m in maps if 'news' in m.lower()][:2]:
        if not rp.can_fetch(UA,u): print('RES',u,'robots-disallow'); continue
        try:
            raw=get(u); f=feedparser.parse(raw)
            if f.entries: print('RES',u,len(f.entries),[(e.get('published','')[:22],e.get('link',''),e.get('title','')[:40],[t.term for t in e.get('tags',[])][:2]) for e in f.entries[:4]])
            else:
                x=raw.decode('utf-8','ignore'); print('RES',u,'nofeed',len(re.findall('<url>',x)),re.findall('<loc>(.*?)</loc>',x)[:3],re.findall('<news:title>(.*?)</news:title>',x)[:3])
        except Exception as e: print('RES',u,'ERR',str(e)[:60])
