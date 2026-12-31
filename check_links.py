"""Weekly check of every station link; writes report.md when something fails."""
import concurrent.futures as cf, http.client, json, sys, urllib.request

def ok(url):
    for _ in range(2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "QuranRadio/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                if r.read(2048):
                    return True
        except http.client.BadStatusLine as e:
            if "ICY 200" in str(e):   # old Shoutcast servers
                return True
        except Exception:
            pass
    return False

def links(s):
    return list(dict.fromkeys(u for u in [s.get("stream_url"), *s.get("urls", [])] if u))

stations = json.load(open(sys.argv[1], encoding="utf-8"))
urls = sorted({u for s in stations for u in links(s)})
with cf.ThreadPoolExecutor(20) as pool:
    result = dict(zip(urls, pool.map(ok, urls)))

dead, partial = [], []
for s in stations:
    bad = [u for u in links(s) if not result[u]]
    if bad:
        name = (s.get("names") or {}).get("ar") or s.get("name")
        row = f"- **{name}**\n" + "".join(f"  - {u}\n" for u in bad)
        (dead if len(bad) == len(links(s)) else partial).append(row)

print(f"{len(urls)} links, {len(dead)} stations down, {len(partial)} with a broken link")
if dead or partial:
    body = (f"فُحص {len(urls)} رابطاً.\n\n"
            f"## متوقفة تماماً ({len(dead)})\n{''.join(dead)}\n"
            f"## رابط واحد أو أكثر معطل ({len(partial)})\n{''.join(partial)}\n"
            "الفحص يجري من خوادم GitHub، وقد يُحجب بعضها هناك رغم أنه يعمل عندك. "
            "للتعديل: https://alfurqanacademie.nl/stations.html\n")
    open("report.md", "w", encoding="utf-8").write(body[:60000])
