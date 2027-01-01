#!/usr/bin/env python3
"""Add one episode page to the site, from the details of its YouTube video.

    python3 -I tools/add_episode.py --next          prints the next episode number that needs a page
    python3 -I tools/add_episode.py details.json    writes the page and links it everywhere

details.json: {"videoId": "...", "title": "Public title | Ep 31", "uploadDate": "2027-01-02T07:00:00-08:00",
               "lengthSeconds": 527, "description": "the full YouTube description"}

It writes episodes/ep-NN-slug.html and updates the page before it, episodes/index.html, sitemap.xml and the
newest-episode number in ask/index.html. If anything looks wrong it stops and changes nothing.
"""
import datetime, glob, html, json, os, re, sys

SITE = "https://thebetterdailylife.com/episodes/"
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def stop(why):
    sys.exit("STOPPED, nothing was changed: " + why)


def read(p):
    with open(p, encoding="utf-8", newline="") as f:
        return f.read()


def sub1(pattern, new, s, what, flags=0):
    s, n = re.subn(pattern, lambda m: new, s, flags=flags)
    if n != 1:
        stop(f"expected one {what} in the page, found {n}")
    return s


def h(s):
    return html.escape(s, quote=True)


pages = {int(re.search(r"ep-(\d+)-", p)[1]): p for p in glob.glob("episodes/ep-*.html")}
last = max(pages)
if sys.argv[1:] == ["--next"]:
    print(last + 1)
    print(f'Look for a public video whose title ends in "| Ep {last + 1}" or starts with "Ep {last + 1} |".')
    sys.exit()
if len(sys.argv) != 2:
    sys.exit(__doc__)

d = json.loads(read(sys.argv[1]))
m = re.fullmatch(r"\s*(?P<t>.+?)\s*\|\s*Ep\.?\s*(?P<n>\d+)\s*", d["title"]) or re.fullmatch(r"\s*Ep\.?\s*(?P<n>\d+)\s*\|\s*(?P<t>.+?)\s*", d["title"])
if not m:
    stop('the video title has no "| Ep N" at the end or "Ep N |" at the start: ' + d["title"])
title, num = m["t"], int(m["n"])
if num != last + 1:
    stop(f"this is episode {num}, but the next page needed is episode {last + 1}")
vid = d["videoId"]
if not re.fullmatch(r"[\w-]{11}", vid):
    stop("the video id is not valid: " + vid)
if any(vid in read(p) for p in pages.values()):
    stop("another episode page already uses video " + vid)
datetime.datetime.fromisoformat(d["uploadDate"])
mins, secs = divmod(int(d["lengthSeconds"]), 60)

# ---- split the description into its parts
part = {"intro": [], "points": [], "moves": [], "end": []}
now = "intro"
for line in (x.strip() for x in d["description"].replace("\r", "").split("\n")):
    if not line:
        continue
    if re.match(r"(website|newsletter|listen\b.*|subscribe\b.*|disclaimer)\s*:|the better daily podcast with|#\w|https?:|\[url\]", line, re.I):
        break
    if re.fullmatch(r"in this episode\s*:?", line, re.I):
        now = "points"
    elif re.fullmatch(r"your three moves( this week)?\s*:?", line, re.I):
        now = "moves"
    else:
        item = re.match(r"(?:[-•*]|\d+[.)])\s+(.*)", line)
        if item and now in ("points", "moves"):
            part[now].append(item[1])
        elif now == "intro":
            part["intro"].append(line)
        elif part["moves"]:
            now = "end"
            part["end"].append(line)
        else:
            stop("could not place this line of the description: " + line[:80])
if not part["intro"] or len(part["points"]) < 2 or len(part["moves"]) != 3:
    stop("the description does not follow the usual layout (opening, 'In this episode:' list, 'Your three moves this week:' with 3 items). "
         f"Found {len(part['intro'])} opening lines, {len(part['points'])} points, {len(part['moves'])} moves")
if re.search(r"https?:|\[url\]|<[a-z]", json.dumps(part), re.I):
    stop("there is a link or code inside the episode text")

short = part["intro"][0]
if len(short) > 155:
    short = short[:150].rsplit(" ", 1)[0].rstrip(" ,;:.") + "..."
slug = re.sub(r"[^a-z0-9]+", "-", re.sub(r"['’]", "", title.lower()).replace("%", " percent ").replace("&", " and ")).strip("-")
slug = f"ep-{num:02d}-{slug}"

# ---- the new page, made from the newest one
old = read(pages[last])
old_slug = os.path.basename(pages[last])[:-5]
old_title = html.unescape(re.search(r"<h1>(.*?)</h1>", old)[1])
ld = json.loads(re.search(r'ld\+json">(.*?)</script>', old, re.S)[1])
ld.update(name=title, episodeNumber=num, url=SITE + slug, description=short)
ld["associatedMedia"].update(name=title, embedUrl="https://www.youtube.com/embed/" + vid, thumbnailUrl=f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                             description=short, uploadDate=d["uploadDate"], duration=f"PT{mins}M{secs}S")
ul = lambda items: "<ul>\n" + "".join(f"<li>{h(x)}</li>\n" for x in items) + "</ul>\n"
ps = lambda items: "".join(f"<p>{h(x)}</p>\n" for x in items)
body = (ps(part["intro"]) + "<h2>In this episode</h2>\n" + ul(part["points"]) + "<h2>Your three moves this week</h2>\n" + ul(part["moves"]) + ps(part["end"]))

s = old
s = sub1(r"<title>.*?</title>", f"<title>{h(title)} | Ep {num} | The Better Daily Podcast</title>", s, "title")
for key, val in (('name="description"', short), ('property="og:title"', title), ('property="og:description"', short),
                 ('property="og:url"', SITE + slug), ('property="og:image"', f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg")):
    s = sub1(rf'<meta {key} content="[^"]*">', f'<meta {key} content="{h(val)}">', s, key)
s = sub1(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{SITE}{slug}">', s, "canonical link")
s = sub1(r'ld\+json">.*?</script>', 'ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>", s, "data block", re.S)
s = sub1(r"Episode \d+</p>", f"Episode {num}</p>", s, "episode number")
s = sub1(r"<h1>.*?</h1>", f"<h1>{h(title)}</h1>", s, "heading")
s = sub1(r'(?<=youtube-nocookie\.com/embed/)[\w-]{11}" title="[^"]*"', f'{vid}" title="{h(title)}"', s, "video")
s = sub1(r'(?<=href="https://www\.youtube\.com/watch\?v=)[\w-]{11}', vid, s, "YouTube button")
s = sub1(r'(?<=Spotify</a></div>\n).*?(?=<form class="letter")', body, s, "episode text", re.S)
s = sub1(r'<div class="pn">.*?</div>', f'<div class="pn"><a href="/episodes/{old_slug}">&larr; Ep {last}: {h(old_title)}</a><span></span></div>', s, "previous and next links")
if s.count(old_slug) != 1 or re.search(r"youtu[^\"']*" + re.escape(ld["associatedMedia"]["embedUrl"][-11:]), old):
    stop("details of the previous episode were left in the new page")

prev = sub1(r'<span></span></div>(?=\n<footer>)', f'<a href="/episodes/{slug}" style="text-align:right">Ep {num}: {h(title)} &rarr;</a></div>', old, "empty next link")
index = sub1(r'<div class="list">', f'<div class="list"><a href="/episodes/{slug}"><span class="n">{num}</span><span><span class="t">{h(title)}</span><span class="s">{h(short)}</span></span></a>\n',
             read("episodes/index.html"), "episode list")
today = datetime.date.today().isoformat()
site = sub1(r"</urlset>", f"  <url><loc>{SITE}{slug}</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>\n</urlset>", read("sitemap.xml"), "end of sitemap")
site = sub1(r"(?<=/episodes/</loc><lastmod>)[\d-]+", today, site, "episode list date in the sitemap")
ask = read("ask/index.html")
yt = re.findall(r"const YT=(\d+);", ask)
if len(yt) != 1:
    stop("could not find the newest-episode number in ask/index.html")
ask = ask.replace(f"const YT={yt[0]};", f"const YT={max(num, int(yt[0]))};")

for p, t in ((f"episodes/{slug}.html", s), (pages[last], prev), ("episodes/index.html", index), ("sitemap.xml", site), ("ask/index.html", ask)):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)
print(f"Episode {num} page written: /episodes/{slug}")
