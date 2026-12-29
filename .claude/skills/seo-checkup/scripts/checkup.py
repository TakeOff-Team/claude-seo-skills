#!/usr/bin/env python3
"""Reads a live website and writes down what helps or hurts it in Google and AI search.

    python3 checkup.py https://www.example.com --out seo/example.com

Read-only: it opens pages like a visitor would and never changes anything.
Needs Python 3.8+ and nothing else. Writes <out>/runs/<date>/findings.json and pages.csv.
"""
import argparse
import csv
import datetime as dt
import fnmatch
import json
import os
import re
import socket
import ssl
import sys
import time
import urllib.parse
import zlib
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seolib as s  # noqa: E402

for _out in (sys.stdout, sys.stderr):  # Windows can stop on characters it doesn't know
    if hasattr(_out, "reconfigure"):
        _out.reconfigure(encoding="utf-8", errors="replace")

SEARCH_BOTS = {
    "OAI-SearchBot": "ChatGPT search",
    "Claude-SearchBot": "Claude search",
    "Claude-User": "Claude, when someone asks it to open a page",
    "PerplexityBot": "Perplexity",
    "Bingbot": "Bing and Copilot",
}
TRAINING_BOTS = ["GPTBot", "ClaudeBot", "Google-Extended", "CCBot", "Applebot-Extended", "meta-externalagent"]
AI_UA = "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; OAI-SearchBot/1.3; +https://openai.com/searchbot)"
PLACEHOLDER = re.compile(
    r"lorem ipsum|just another wordpress site|your (business|company) name( here)?\b|insert (your )?text here|add your text here|this is placeholder|"
    r"i'm a paragraph\. click here|sample page this is an example page",
    re.I,
)
EMPTY_TITLES = {"home", "homepage", "home page", "untitled", "index", "new page", "page", "welcome", "my site", "my wordpress site", "document", "react app", "vite app", "create next app", "about", "about us", "blog", "pricing", "services", "products"}
PLATFORMS = [
    ("Shopify", r"cdn\.shopify\.com|Shopify\.theme"), ("Wix", r"static\.wixstatic\.com|wix-warmup-data"),
    ("Squarespace", r"static1\.squarespace\.com|squarespace-cdn"), ("Webflow", r"data-wf-(page|site)=|website-files\.com"),
    ("Framer", r"framerusercontent\.com|data-framer-"), ("GoHighLevel", r"leadconnectorhq\.com|msgsndr\.com|filesafe\.space"),
    ("WordPress", r"/wp-content/|/wp-includes/|/wp-json"), ("GoDaddy", r"img1\.wsimg\.com"), ("Duda", r"irp\.cdn-website\.com|dudaone"),
    ("Kajabi", r"kajabi-cdn|kajabi-storefronts"), ("Ghost", r'content="Ghost '), ("beehiiv", r"media\.beehiiv\.com"),
    ("Lovable", r"lovable\.(app|dev)|gpteng\.co"), ("Next.js (code)", r"/_next/static"), ("Astro (code)", r'content="Astro |astro-island|/_astro/'),
]
# which findings each scored check is made of, so things done on purpose don't cost points
MADE_OF = {
    "Google is allowed in": ("blocked-pages",), "Important pages aren't hidden": ("hidden",), "Each page points at itself as the main version": ("main-version", "main-version-mixed"),
    "No links to missing pages": ("broken-link", "key-page-gone"), "Sitemap is there and correct": ("sitemap-dead", "sitemap-moved", "sitemap-wrong-site", "sitemap-none"), "Every page has a link to it": ("no-links-in",),
    "AI search tools are allowed in": ("ai-search-blocked",), "Words are in the page itself": ("no-text",), "One secure address": ("not-secure-open", "no-https", "two-addresses"), "Missing pages say 'not found'": ("fake-ok",),
    "Every page has a real title": ("title-missing", "title-vague"), "Every title is different": ("title-same", "twin-pages"), "Pages have a main heading": ("heading-missing",), "Main pages have a description": ("description-missing",),
    "No leftover template text": ("filler",), "Images are described": ("image-text",), "Behind-the-scenes labels work": ("label-code-broken",), "Pages fit a phone": ("not-phone-ready",), "There's a way to reach you": ("no-contact", "phone-not-tappable"),
}
LEVELS = {"first": 0, "worth": 1, "nice": 2}


class Run:
    def __init__(self):
        self.findings, self.checks, self.skipped, self.notes = [], [], [], []

    def add(self, id_, level, q, title, what, why, fix, urls=(), sure=True, scored=True, extra=None):
        f = {"id": id_, "check": id_.split(":")[0], "level": level, "question": q, "title": title, "what": plain(what), "why": why, "fix": fix, "urls": list(urls)[:600], "count": len(list(urls)) or 1, "sure": sure, "scored": scored}
        if extra:
            f.update(extra)
        self.findings.append(f)

    def check(self, name, q, weight, credit, detail=""):
        """credit: 1 = all good, 0 = not there, None = couldn't look."""
        self.checks.append({"name": name, "question": q, "weight": weight, "credit": None if credit is None else round(max(0.0, min(1.0, credit)), 3), "detail": detail})


def share(bad, total):
    """A check with a problem earns half its points at most, and fewer the more pages it touches.
    A slip on 1 page in 100 or less costs little."""
    if not total:
        return None
    if bad and bad / total <= 0.01:
        return 0.85
    return 1.0 if not bad else 0.5 * (1 - min(1, bad / total))


ONE = {"have": "has", "open": "opens", "are": "is", "can": "can", "carry": "carries", "name": "names", "label": "labels", "tell": "tells", "forward": "forwards", "use": "uses", "link": "links"}


def plain(t):
    """'1 page(s) have' becomes '1 page has', '3 page(s)' becomes '3 pages'."""
    t = re.sub(r"\b1 (\w+?)\((?:s|es)\)((?: in the sitemap| on \d+ \S+)?) (\w+)", lambda m: "1 %s%s %s" % (m.group(1), m.group(2), ONE.get(m.group(3), m.group(3))), t)
    t = re.sub(r"\b1 (\w+?)\((?:s|es)\)", r"1 \1", t)
    t = re.sub(r"(\w+)\((s|es)\)", r"\1\2", t)
    return re.sub(r"\b1 of your (\w+) link\b", r"1 of your \1 links", t)


def slug(t, n=60):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:n] or "blank"


def cert_days(host):
    try:
        with socket.create_connection((host, 443), timeout=8) as sock:
            with s.CTX.wrap_socket(sock, server_hostname=host) as w:
                end = ssl.cert_time_to_seconds(w.getpeercert()["notAfter"])
        return int((end - time.time()) / 86400)
    except (OSError, KeyError, ValueError, ssl.SSLError):
        return None


def page_speed(url, api_key):
    q = {"url": url, "strategy": "mobile", "category": "performance"}
    if api_key:
        q["key"] = api_key
    res = s.fetch("https://www.googleapis.com/pagespeedonline/v5/runPagespeed?" + urllib.parse.urlencode(q), timeout=75, retries=0)
    if res["status"] != 200:
        return {"url": url, "ok": False, "why": "over Google's free daily limit" if res["status"] == 429 else "no answer (%s)" % (res["status"] or res["error"])}
    d = json.loads(s.text_of(res))
    out = {"url": url, "ok": True}
    for src, name in (("loadingExperience", "page"), ("originLoadingExperience", "site")):
        ex = d.get(src) or {}
        m = ex.get("metrics") or {}
        if name == "page" and ex.get("origin_fallback"):
            continue
        real = {}
        for k, short, div in (("LARGEST_CONTENTFUL_PAINT_MS", "lcp", 1000), ("INTERACTION_TO_NEXT_PAINT", "inp", 1), ("CUMULATIVE_LAYOUT_SHIFT_SCORE", "cls", 100)):
            if k in m:
                real[short] = m[k]["percentile"] / div
        if real:
            out[name] = real
    a = (d.get("lighthouseResult") or {}).get("audits") or {}
    if a.get("largest-contentful-paint", {}).get("numericValue"):
        out["lab_lcp"] = round(a["largest-contentful-paint"]["numericValue"] / 1000, 1)
    return out


def crawl(home, origin, robots, seeds, max_pages, budget, ua):
    """Breadth-first from the home page, then anything in the sitemap that no link reached."""
    host = s.bare(urllib.parse.urlsplit(origin).netloc)
    results, parsed, inbound, depth = {}, {}, defaultdict(set), {s.key(home): 0}
    blocked, others, started = {}, defaultdict(set), time.time()
    queue, queued, queries, cut = [home], {s.key(home)}, 0, False
    waiting = [u for u in seeds if s.key(u) not in queued]
    linked, slashed = {s.key(home)}, defaultdict(set)

    def take(url, k):
        if not robots.allowed("Googlebot", url):
            blocked[k] = url
            return None
        return url

    with ThreadPoolExecutor(max_workers=6) as pool:
        running = {}
        while queue or running or waiting:
            if time.time() - started > budget or len(results) + len(running) >= max_pages:
                if queue or waiting:
                    cut = True
                queue, waiting = [], []
            if not queue and not running and waiting:
                for u in waiting:
                    if s.key(u) not in queued:
                        queued.add(s.key(u))
                        queue.append(u)
                waiting = []
            while queue and len(running) < 6 and len(results) + len(running) < max_pages:
                u = queue.pop(0)
                k = s.key(u)
                if take(u, k):
                    running[pool.submit(s.fetch, u, ua)] = (k, u)
            if not running:
                if queue and len(results) < max_pages:
                    continue
                if queue or waiting:
                    continue
                break
            for fut in as_completed(list(running)):
                k, u = running.pop(fut)
                res = fut.result()
                results[k] = res
                fk = s.key(res["final"])
                if s.bare(urllib.parse.urlsplit(res["final"]).netloc) != host:
                    break
                if res["status"] == 200 and s.is_html(res):
                    if fk in parsed:
                        break
                    if fk != k:
                        results.setdefault(fk, dict(res, url=res["final"], hops=[]))
                        queued.add(fk)
                    page = s.Page(res["final"], s.text_of(res))
                    parsed[fk] = page
                    d = depth.get(k, 99)
                    depth[fk] = min(depth.get(fk, 99), d)
                    for link in page.links:
                        t = page.absolute(link["href"])
                        if not t:
                            continue
                        if s.bare(urllib.parse.urlsplit(t).netloc) != host:
                            others[t].add(fk)
                            continue
                        if s.SKIP_EXT.search(urllib.parse.urlsplit(t).path) or "/cdn-cgi/" in t:
                            continue
                        tk = s.key(t)
                        if tk != fk:
                            inbound[tk].add(fk)
                        linked.add(tk)
                        slashed[tk].add(urllib.parse.urlsplit(t).path.endswith("/"))
                        depth[tk] = min(depth.get(tk, 99), d + 1)
                        if tk not in queued:
                            if "?" in t:
                                queries += 1
                                if queries > 30:
                                    continue
                            queued.add(tk)
                            queue.append(t)
                break
    for k, r in list(results.items()):  # one calm second look before calling anything broken
        if r["status"] in (0, 429) or r["status"] >= 500:
            if time.time() - started > budget + 30:
                break
            time.sleep(0.5)
            again = s.fetch(r["url"], ua, timeout=20)
            results[k] = again
            if again["status"] == 200 and s.is_html(again):
                parsed.setdefault(s.key(again["final"]), s.Page(again["final"], s.text_of(again)))
    return {"results": results, "pages": parsed, "inbound": inbound, "depth": depth, "blocked": blocked, "others": others, "linked": linked, "slashed": slashed, "complete": not cut and queries <= 30}


def weigh(page, res, ua):
    """How heavy a page is and how fast the server answers. A rough check that never depends on Google's speed test."""
    secs = []
    for _ in range(3):
        got = s.fetch(page.url, ua, timeout=15, retries=0)
        if got["status"] == 200:
            secs.append(got["secs"])
    srcs = list(dict.fromkeys(urllib.parse.urljoin(page.url, i["src"]) for i in page.images if i["src"] and not i["src"].startswith("data:")))[:30]
    srcs = [u for u in srcs if u.startswith("http")]

    def size(u):
        h = s.fetch(u, ua, timeout=8, retries=0, method="HEAD")
        n = h["headers"].get("content-length", "")
        return int(n) if h["status"] == 200 and n.isdigit() else None
    with ThreadPoolExecutor(max_workers=8) as pool:
        sizes = list(pool.map(size, srcs))
    known = [x for x in sizes if x is not None]
    return {"page": s.path_id(page.url), "ms": int(min(secs) * 1000) if secs else None, "words": page.words, "kb": round((len(res.get("body") or b"") + sum(known)) / 1024), "all_sizes": len(known) == len(srcs)}


def history(out, skip=None):
    """Every earlier run, oldest first."""
    old = []
    for p in sorted((out / "runs").glob("*/findings.json"), key=lambda p: p.stat().st_mtime) if (out / "runs").exists() else []:
        if skip and p.parent == skip:
            continue
        try:
            old.append(json.loads(p.read_text(encoding="utf-8")))
        except ValueError:
            pass
    return old


def main_paint(run, url):
    x = next((x for x in run.get("speed") or [] if x.get("ok") and x["url"] == url), {})
    return (x.get("page") or x.get("site") or {}).get("lcp"), x.get("lab_lcp")


def slipping(now, old):
    """What got worse, against the best earlier run, so a slow slide shows up too."""
    out = []
    if not old:
        return out
    old = old[-26:]
    best = max(old, key=lambda d: (d["score"], d["date"]))
    if now["score"] <= best["score"] - 5:
        was = {x["name"]: x["credit"] for x in best["checks"]}
        worse = [x["name"] for x in now["checks"] if x["credit"] is not None and was.get(x["name"]) is not None and x["credit"] < was[x["name"]] - 0.05]
        out.append({"what": "score", "say": "The score is %d. It was %d on %s." % (now["score"], best["score"], best["date"]), "look": worse[:6]})
    for w in now["weight"]:
        past = [(d["date"], x) for d in old for x in d.get("weight", []) if x["page"] == w["page"]]
        if not past:
            continue
        day, light = min(((d, x) for d, x in past if x["all_sizes"]), key=lambda z: z[1]["kb"], default=(None, None))
        if light and w["all_sizes"] and w["kb"] > light["kb"] * 1.5 and w["kb"] - light["kb"] > 500:
            out.append({"what": "heavy", "page": w["page"], "say": "%s got heavier: %.1f MB now, %.1f MB on %s." % (w["page"], w["kb"] / 1024, light["kb"] / 1024, day)})
        quick = sorted(x["ms"] for _, x in past if x["ms"] is not None)
        if quick and w["ms"] is not None:
            usual = quick[len(quick) // 2]
            if w["ms"] > usual * 2.5 and w["ms"] - usual > 800:
                out.append({"what": "slow-answer", "page": w["page"], "say": "%s takes %.1f seconds to answer. It's usually %.1f. Run it again before you believe it." % (w["page"], w["ms"] / 1000, usual / 1000)})
        day, full = max(past, key=lambda z: z[1]["words"])
        if full["words"] >= 40 and w["words"] < full["words"] * 0.6:
            out.append({"what": "words", "page": w["page"], "say": "%s lost words: %d now, %d on %s." % (w["page"], w["words"], full["words"], day)})
    for x in now["speed"]:
        if not x.get("ok"):
            continue
        for i, label in ((0, "for real visitors"), (1, "in Google's test")):
            cur = main_paint(now, x["url"])[i]
            past = [(v, d["date"]) for d in old for v in [main_paint(d, x["url"])[i]] if v]
            if cur and past:
                low, day = min(past)
                if cur > low * 1.25 and cur - low > 0.5 and cur > 2.5:
                    out.append({"what": "speed", "page": s.path_id(x["url"]), "say": "%s loads slower %s: %.1f seconds now, %.1f on %s." % (s.path_id(x["url"]), label, cur, low, day)})
                    break
    return out


def load_previous(out, again=False):
    """The most recent earlier run, and where it lives. With again, that run is being redone, so use the one before it."""
    runs = sorted((out / "runs").glob("*/findings.json"), key=lambda p: p.stat().st_mtime) if (out / "runs").exists() else []
    redo = runs.pop().parent if again and runs else None
    if not runs:
        return None, redo
    try:
        return json.loads(runs[-1].read_text(encoding="utf-8")), redo
    except ValueError:
        return None, redo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("--out", required=True, help="the site's folder, for example seo/example.com")
    ap.add_argument("--max-pages", type=int, default=600)
    ap.add_argument("--budget", type=int, default=80, help="seconds to spend reading pages")
    ap.add_argument("--no-speed", action="store_true")
    ap.add_argument("--again", action="store_true", help="redo the last run in the same folder, after clearing false alarms")
    ap.add_argument("--look", action="store_true", help="only learn about the site: saves first-look.json, no score")
    ap.add_argument("--ua", default=s.UA, help=argparse.SUPPRESS)
    a = ap.parse_args()
    out = Path(a.out)
    cfg = {}
    if (out / "site.json").exists():
        try:
            cfg = json.loads((out / "site.json").read_text(encoding="utf-8"))
        except ValueError as e:
            sys.exit("site.json has a typo and can't be read: %s" % e)
    r = Run()
    now = dt.datetime.now()
    site = a.site if "://" in a.site else "https://" + a.site
    first = s.fetch(site, a.ua)
    if first["status"] == 0 and site.startswith("https://") and "://" not in a.site:
        first = s.fetch("http://" + a.site, a.ua)
    if s.cloud_block(first):
        sys.exit(s.CLOUD_NOTE % site)
    if first["status"] == 0 and re.search(r"closed connection|reset|RemoteDisconnected|BadStatusLine", str(first["error"]), re.I):
        sys.exit("BLOCKED: %s hung up on this checker. The site's security is probably stopping automated visits. See 'If the site won't let the checker in' in SKILL.md." % site)
    if first["status"] == 0:
        sys.exit("Couldn't open %s: %s. Check the address, or your internet." % (site, first["error"]))
    if first["status"] in (401, 403, 429, 503) or (first["status"] == 200 and re.search(rb"(just a moment\.\.\.|cf-chl-|attention required! \| cloudflare)", first["body"][:6000], re.I)):
        sys.exit("BLOCKED: %s answered but wouldn't let this checker in (code %s). The site's security is stopping automated visits. See 'If the site won't let the checker in' in SKILL.md." % (site, first["status"]))
    fp = urllib.parse.urlsplit(first["final"])
    origin = "%s://%s" % (fp.scheme, fp.netloc)
    home = first["final"] if first["status"] == 200 else site
    hk = s.key(home)
    local = s.bare(fp.netloc) in ("localhost", "127.0.0.1")
    year = now.year

    rb = s.fetch(origin + "/robots.txt", a.ua)
    rtxt = s.text_of(rb) if rb["status"] == 200 and not s.is_html(rb) else ""
    robots = s.Robots(rtxt)
    sm_pages, sm_files, sm_bad = s.read_sitemaps(origin, robots)
    prev, redo = load_previous(out, a.again)
    keys = [urllib.parse.urljoin(origin + "/", p) for p in cfg.get("key_pages", [])]
    host = s.bare(fp.netloc)
    same = [u for u in sm_pages if s.bare(urllib.parse.urlsplit(u).netloc) == host]
    recheck = [u for f in (prev or {}).get("findings", []) for u in f["urls"] if u.startswith("http") and s.bare(urllib.parse.urlsplit(u).netloc) == host]
    c = crawl(home, origin, robots, keys + recheck + same, a.max_pages, a.budget, a.ua)
    res, pages, inbound = c["results"], c["pages"], c["inbound"]
    sm_keys = {s.key(u) for u in same}
    important = {hk} | {s.key(u) for u in keys}

    was_visible = set((prev or {}).get("visible", []))

    # ---------- 1. Can they find you? ----------
    hp = pages.get(hk) or next(iter(pages.values()), None)
    ok_home = first["status"] == 200
    if not ok_home:
        r.add("home-down", "first", "found", "Your home page doesn't open", "It answered with code %s." % first["status"], "Nobody can reach the site, and neither can Google.", "Get the site back up before anything else.", [home])
    r.check("Home page opens", "found", 10, 1 if ok_home else 0)

    g_home = robots.allowed("Googlebot", home)
    if not g_home:
        r.add("google-blocked", "first", "found", "Your site tells Google to stay out", "robots.txt blocks Google from the home page.", "Google can't read the site, so it can't rank it.", "Remove the line that blocks everything in robots.txt.", [origin + "/robots.txt"])
    if rb["status"] >= 500:
        r.add("robots-error", "first", "found", "Your robots.txt file is throwing an error", "It answered with code %s." % rb["status"], "Google can stop reading a site when this file errors.", "Make robots.txt load normally, or remove it so it says 'not found'.", [origin + "/robots.txt"])
    blocked_sm = [u for k, u in c["blocked"].items() if k in sm_keys or k in important]
    if blocked_sm and g_home:
        r.add("blocked-pages", "first" if any(s.key(u) in important for u in blocked_sm) else "worth", "found", "Pages you want found are blocked", "%d page(s) in your sitemap or key pages are blocked in robots.txt." % len(blocked_sm), "You're asking Google to list pages it isn't allowed to open.", "Unblock them in robots.txt, or take them out of the sitemap.", blocked_sm)
    r.check("Google is allowed in", "found", 10, 0 if not g_home or rb["status"] >= 500 else share(len(blocked_sm), max(1, len(sm_keys | important))))

    dirs = {k: s.directives(p, res.get(k, {"headers": {}})["headers"]) for k, p in pages.items()}
    noindex = {k for k, d in dirs.items() if "noindex" in d}
    bad_hidden = [k for k in noindex if k in important or k in sm_keys]
    def on_purpose(id_):
        return any(fnmatch.fnmatch(id_, pat) for pat in cfg.get("on_purpose", []))

    vanished = [k for k in noindex if k in was_visible]
    bad_hidden = [k for k in dict.fromkeys(vanished + bad_hidden)]
    for k in bad_hidden:
        if k in vanished:
            r.add("hidden:" + s.path_id(pages[k].url), "first", "found", "A page just got hidden from Google", "Last time %s could show in Google. Now it carries a 'noindex' tag." % s.path_id(pages[k].url), "It will drop out of Google and its AI answers.", "If you didn't mean to do this, take the noindex tag off today.", [pages[k].url])
            continue
        imp = k in important
        r.add("hidden:" + s.path_id(pages[k].url), "first" if imp else "worth", "found", "A page is hidden from Google", "%s carries a 'noindex' tag, which keeps it out of Google%s." % (s.path_id(pages[k].url), "" if imp else ", but it's also in your sitemap"), "A hidden page can't show up in Google or its AI answers.", "Take the noindex tag off." + (" If you hid it on purpose, take it out of the sitemap instead." if k in sm_keys else " If you hid it on purpose, leave it."), [pages[k].url])
    r.check("Important pages aren't hidden", "found", 8, share(sum(1 for k in bad_hidden if not on_purpose("hidden:" + s.path_id(pages[k].url))), len(pages)) if hk not in noindex else 0)
    quiet = sorted(s.path_id(pages[k].url) for k in noindex if k not in bad_hidden)
    if quiet:
        r.notes.append({"kind": "hidden-on-purpose", "say": plain("%d page(s) are hidden from Google. That's normal for thank-you and ad pages." % len(quiet)), "pages": quiet[:30]})
    nosnip = [pages[k].url for k, d in dirs.items() if k not in noindex and ({"nosnippet", "max-snippet:0"} & {x.replace(" ", "") for x in d})]
    if nosnip:
        r.add("no-preview", "worth", "found", "Pages tell Google not to show a preview", "%d page(s) carry a 'nosnippet' tag." % len(nosnip), "Google can't use these pages in AI Overviews or AI Mode, and the listing shows no text.", "Remove the nosnippet tag unless you added it on purpose.", nosnip)

    canon_bad = 0
    indexable = {}
    for k, p in pages.items():
        if k in noindex:
            continue
        cs = list(dict.fromkeys(p.canonicals))
        ck = s.key(cs[0]) if cs else k
        if len({s.key(x) for x in cs}) > 1:
            canon_bad += 1
            r.add("main-version-mixed:" + s.path_id(p.url), "worth", "found", "A page names two different main versions", "%s lists more than one canonical address." % s.path_id(p.url), "Google may ignore both and guess.", "Keep one canonical tag, pointing at the page itself.", [p.url])
        elif ck != k:
            chost = urllib.parse.urlsplit(cs[0]).netloc.lower()
            target = res.get(ck)
            if s.bare(chost) == host and target is None and s.key(cs[0]) not in c["blocked"]:
                target = s.fetch(cs[0], a.ua)
                res[ck] = target
            dead = target is not None and target["status"] in (404, 410)
            loops = target is not None and target["status"] == 200 and s.key(target["final"]) == k
            if s.bare(chost) != host and not local:
                canon_bad += 1
                r.add("main-version:" + s.path_id(p.url), "first" if k in important else "worth", "found", "A page tells Google the real version is on another site", "%s points at %s." % (s.path_id(p.url), cs[0]), "Google may list the other address instead of yours.", "Point the canonical tag at the page itself, unless this page is a copy on purpose.", [p.url])
            elif dead or loops or k in sm_keys or k in important:
                canon_bad += 1
                r.add("main-version:" + s.path_id(p.url), "first" if dead or k in important else "worth", "found", "A page points Google at a different address", "%s says its main version is %s%s." % (s.path_id(p.url), cs[0], ", which doesn't exist" if dead else ", which sends people back here" if loops else ""), "Google may skip this page and look at the other one.", "Point the canonical tag at the page itself.", [p.url])
        if ck == k or not cs:
            indexable[k] = p
    r.check("Each page points at itself as the main version", "found", 5, share(canon_bad, len(pages)))

    broken, unsure = 0, []
    broke_src = set()
    for k, x in res.items():
        st = x["status"]
        if st in (401, 403, 429) or st == 0:
            unsure.append(x["url"])
            continue
        if st < 400 or k == hk:
            continue
        src = [pages[i].url for i in inbound.get(k, ()) if i in pages]
        pid = s.path_id(x["url"])
        if src:
            broken += 1
            broke_src |= set(src)
            r.add("broken-link:" + pid, "first" if k in important or len(src) >= max(5, len(pages) * 0.5) else "worth", "found", "A link goes to a page that isn't there", "%s answers with code %s. %d of your pages link to it." % (pid, st, len(src)), "Visitors hit a dead end, and so does Google.", "Point the link at the right page, or bring the page back.", src, extra={"target": x["url"]})
        elif k in important:
            broken += 1
            r.add("key-page-gone:" + pid, "first", "found", "One of your key pages doesn't open", "%s answers with code %s." % (pid, st), "This is a page you said matters most.", "Bring it back, or send its address to the closest page.", [x["url"]])
    if unsure:
        r.skipped.append("%d page(s) didn't answer or wouldn't let the checker in: %s" % (len(unsure), ", ".join(s.path_id(u) for u in unsure[:5])))
    r.check("No links to missing pages", "found", 5, share(len(broke_src) or broken, len(pages)))

    # the same page name in two folders with the same title, like /guide and /free/guide
    by_name = defaultdict(list)
    for k, p in indexable.items():
        last = urllib.parse.urlsplit(p.url).path.rstrip("/").rsplit("/", 1)[-1].lower()
        if p.title and last and "?" not in p.url:
            by_name[(last, p.title.strip().lower())].append(k)
    pairs_of = [ks for ks in by_name.values() if len(ks) > 1]
    pairs_of = pairs_of if len(pairs_of) >= 3 else []
    twin_ok = {k for ks in pairs_of if any(x in c["linked"] for x in ks) for k in ks}

    def not_meant(check, urls):
        """Leaves out single pages listed in on_purpose, like 'no-links-in:/thank-you'."""
        return [u for u in urls if not on_purpose(check + ":" + s.path_id(u))]

    if sm_files:
        dead = [u for u in same if s.key(u) in res and res[s.key(u)]["status"] in (404, 410, 500, 502, 503, 504)]
        moved = [u for u in same if s.key(u) in res and res[s.key(u)]["hops"] and s.key(res[s.key(u)]["final"]) != s.key(u) and res[s.key(u)]["status"] == 200]
        if dead:
            r.add("sitemap-dead", "worth", "found", "Your sitemap lists pages that don't open", "%d address(es) in the sitemap are gone." % len(dead), "The sitemap is the list you hand Google. Dead addresses waste its time.", "Rebuild the sitemap, or remove those addresses.", dead)
        if moved:
            r.add("sitemap-moved", "nice", "found", "Your sitemap lists old addresses", "%d address(es) forward to a different page." % len(moved), "Google has to take an extra step to find the real page.", "List the final addresses instead.", moved)
        off = [u for u in sm_pages if s.bare(urllib.parse.urlsplit(u).netloc) != host]
        if off and not local:
            r.add("sitemap-wrong-site", "worth", "found", "Your sitemap points at a different website", "%d address(es) use another domain, like %s." % (len(off), off[0]), "Google ignores addresses that aren't on your site.", "Set your site address in the website's settings, then rebuild the sitemap.", off)
        r.check("Sitemap is there and correct", "found", 4, share(len(dead) + len(moved) + len(off), len(sm_pages)) if sm_pages else 0.5)
        if c["complete"]:
            alone = not_meant("no-links-in", [pages[k].url for k in indexable if k in sm_keys and k not in c["linked"] and k not in twin_ok])
            if alone:
                r.add("no-links-in", "worth", "found", "Pages nothing links to", "%d page(s) in your sitemap can't be reached by clicking around your site." % len(alone), "People can't click to them, and Google treats linked pages as more important.", "Add a link from a related page. Put it in a sentence, not the footer.", alone)
            r.check("Every page has a link to it", "found", 3, share(len(alone), len(indexable)))
        else:
            r.check("Every page has a link to it", "found", 3, None, "only part of the site was read")
    else:
        big = len(pages) > 30
        r.add("sitemap-none", "worth" if big else "nice", "found", "No sitemap found", "There's no sitemap at the usual addresses or in robots.txt.", "A sitemap is a list of your pages for Google. Small, well-linked sites get found without one. It still helps.", "Turn it on in your website's settings. Most platforms make it for you.", [origin + "/sitemap.xml"])
        r.check("Sitemap is there and correct", "found", 4, 0.5 if not big else 0)

    shut = [b for b in SEARCH_BOTS if not robots.allowed(b, home)]
    if shut:
        r.add("ai-search-blocked", "worth", "found", "AI search tools are told to stay out", "robots.txt blocks: %s." % ", ".join("%s (%s)" % (b, SEARCH_BOTS[b]) for b in shut), "These are the readers that find pages to show and link in AI answers.", "Allow them in robots.txt. You can still block the training ones.", [origin + "/robots.txt"])
    r.check("AI search tools are allowed in", "found", 5, share(len(shut), len(SEARCH_BOTS)))
    train = [b for b in TRAINING_BOTS if not robots.allowed(b, home)]
    if train:
        r.notes.append({"kind": "training-blocked", "say": "You block AI training: %s. That's your choice, and it doesn't stop AI search from finding you." % ", ".join(train)})
    if not local and ok_home:
        t = s.fetch(home, AI_UA, retries=0)
        if t["status"] in (401, 403, 406, 429, 503):
            r.add("ai-firewall", "worth", "found", "Your site's security may be blocking AI search", "A normal visit works, but one labeled as ChatGPT's search reader got code %s." % t["status"], "If the real one gets blocked too, ChatGPT can't read your pages.", "Look in your firewall or Cloudflare settings for 'block AI bots' and allow the search ones.", [home], sure=False, scored=False)

    thin = [k for k, p in indexable.items() if p.words < 40 and not re.search(r"/(tag|category|author|page|cart|login|account|search)(/|$)", s.path_id(p.url))]
    for k in thin:
        r.add("no-text:" + s.path_id(pages[k].url), "first" if k in important else "worth", "found", "A page shows almost no words to a search engine", "%s has %d words in the page itself." % (s.path_id(pages[k].url), pages[k].words), "If the text only shows up after code runs, AI tools may see an empty page.", "Open the page. If you see plenty of text, it needs to be in the page itself, not loaded afterward. If the page really is that short, say what it's about.", [pages[k].url], sure=False)
    r.check("Words are in the page itself", "found", 6, share(len(thin), len(indexable)) if hk not in thin else 0)

    if not local:
        alt_bad = 0
        if fp.scheme == "https":
            h = s.fetch("http://" + fp.netloc + "/", a.ua, retries=0)
            if h["status"] == 200 and h["final"].startswith("http://"):
                alt_bad += 1
                r.add("not-secure-open", "worth", "found", "The non-secure version of your site still opens", "http://%s loads without moving people to https." % fp.netloc, "There are two copies of your site, and browsers call one of them not secure.", "Turn on 'force HTTPS' in your website or hosting settings.", ["http://" + fp.netloc + "/"])
            d = cert_days(fp.hostname)
            if d is not None and d < 14:
                r.add("certificate-ending", "first" if d < 5 else "worth", "found", "Your security certificate runs out soon", "%d day(s) left." % d, "When it ends, browsers show a full-page warning.", "Most hosts renew it for you. Check that yours is set to renew.", [origin])
        else:
            alt_bad += 1
            r.add("no-https", "first", "found", "Your site isn't secure", "It loads on http, not https.", "Browsers mark it 'Not secure', and people leave.", "Turn on the free SSL certificate in your hosting settings.", [origin])
        if fp.hostname.startswith("www.") or fp.hostname.count(".") == 1:
            other = fp.netloc[4:] if fp.hostname.startswith("www.") else "www." + fp.netloc
            o = s.fetch(fp.scheme + "://" + other + "/", a.ua, retries=1)
            if o["status"] == 200 and urllib.parse.urlsplit(o["final"]).netloc == other:
                op = s.Page(o["final"], s.text_of(o))
                if not op.canonicals or urllib.parse.urlsplit(op.canonicals[0]).netloc != fp.netloc:
                    alt_bad += 1
                    r.add("two-addresses", "worth", "found", "Your site opens at two addresses", "Both %s and %s load, and neither sends people to the other." % (fp.netloc, other), "Google sees two copies and has to pick one.", "Pick one as your main address and forward the other to it.", [fp.scheme + "://" + other + "/"])
            elif o["status"] == 0:
                r.add("other-address-dead", "nice", "found", "%s doesn't open" % other, "Your site works at %s, but not at %s." % (fp.netloc, other), "Anyone who types it that way gets an error.", "Add the other address in your domain settings and forward it.", [fp.scheme + "://" + other + "/"])
        r.check("One secure address", "found", 3, share(alt_bad, 2))
        z = s.fetch(origin + "/this-page-should-not-exist-checkup", a.ua, retries=0)
        if z["status"] == 200:
            r.add("fake-ok", "nice", "found", "Missing pages say everything is fine", "A made-up address on your site answers 'OK' instead of 'not found'.", "Google can end up listing empty pages.", "Set up a real 'page not found' page.", [z["url"]])
        r.check("Missing pages say 'not found'", "found", 1, None if z["status"] == 0 else 0 if z["status"] == 200 else 1)

    # the same page at /about and /about/
    probe = [p for k, p in sorted(indexable.items()) if k != hk and "?" not in p.url and "." not in p.url.rsplit("/", 1)[-1]][:3]
    twins, named = [], True
    for p in probe:
        alt = p.url[:-1] if p.url.endswith("/") else p.url + "/"
        t = s.fetch(alt, a.ua, retries=0)
        if t["status"] == 200 and not t["hops"]:
            twins.append(p.url)
            tp = s.Page(alt, s.text_of(t))
            named = named and bool(tp.canonicals) and tp.canonicals[:1] == p.canonicals[:1]
    odd = [p.url for k, p in indexable.items() if k != hk and p.canonicals and s.key(p.canonicals[0]) == k and (not urllib.parse.urlsplit(p.canonicals[0]).path.endswith("/")) in c["slashed"].get(k, ())]
    if probe and len(twins) == len(probe) and named and odd:
        r.add("slash-mismatch", "worth", "found", "Your links use a different address than your pages do", "%d page(s) open with and without a slash on the end. The page names one version, and your own links use the other." % len(odd), "Google can list both and split your numbers between them.", "Pick one style, forward the other to it, and use that style in your links.", odd, scored=False)
    elif probe and len(twins) == len(probe) and not named:
        r.add("slash-twins", "worth", "found", "Every page opens at two addresses", "Your pages load with and without a slash on the end, like %s and %s." % (twins[0].rstrip("/"), twins[0].rstrip("/") + "/"), "Google sees two copies of every page.", "Pick one style and forward the other to it.", twins)

    hop_links = [(k, x) for k, x in res.items() if x["hops"] and inbound.get(k) and x["status"] == 200 and s.key(x["final"]) != k]
    if hop_links:
        r.add("links-to-old-addresses", "nice", "found", "Links that take the long way", "%d of your links go to an old address that forwards to the real page." % len(hop_links), "It works, just slower than it needs to be.", "Point the links at the final address.", [x["url"] for _, x in hop_links], scored=False)

    # ---------- 2. Do you have the best answer? ----------
    no_title = [k for k, p in indexable.items() if not p.title]
    for k in no_title:
        r.add("title-missing:" + s.path_id(pages[k].url), "first" if k in important else "worth", "answer", "A page has no title", "%s has no title." % s.path_id(pages[k].url), "The title is the blue link people click in Google.", "Write one that says what the page is and who it's for.", [pages[k].url])
    vague = [k for k, p in indexable.items() if p.title and p.title.strip().lower() in EMPTY_TITLES]
    for k in vague:
        r.add("title-vague:" + s.path_id(pages[k].url), "first" if k in important else "worth", "answer", "A page title doesn't say anything", "%s is titled \"%s\"." % (s.path_id(pages[k].url), pages[k].title), "Nobody searches for that word, and it gives them no reason to click.", "Say what you do and where, or who it's for.", [pages[k].url])
    r.check("Every page has a real title", "answer", 5, share(len(no_title) + len(vague), len(indexable)))
    groups = defaultdict(list)
    for k, p in indexable.items():
        if p.title and k not in vague and not re.search(r"([?&]page=|/page/)\d+", p.url):
            groups[p.title.strip().lower()].append(p.url)
    dup = {t: u for t, u in groups.items() if len(u) > 1}
    in_pairs = {pages[k].url for ks in pairs_of for k in ks}
    pair_dup = {t: u for t, u in dup.items() if set(u) <= in_pairs}
    if pair_dup:
        ex = sorted(next(iter(sorted(pair_dup.values()))), key=len)
        lost = sum(1 for ks in pairs_of for k in ks if k not in c["linked"])
        r.add("twin-pages", "worth", "answer", "Pages that come in pairs with the same title", "%d pairs of pages share a name and a title, like %s and %s.%s" % (len(pair_dup), s.path_id(ex[0]), s.path_id(ex[1]), " %d of them can't be reached by clicking around your site." % lost if lost else ""), "Google may show the wrong one of the two.", "This is one job, not %d. If one is a sign-up page for the other, decide which one people should find in Google. Give the other a title that says what it is, or hide it from Google. Only combine them if they do the same job." % len(pair_dup), sorted(u for us in pair_dup.values() for u in us), sure=False)
    for t, u in dup.items():
        if t in pair_dup:
            continue
        r.add("title-same:" + slug(t), "worth", "answer", "Different pages share the same title", "%d pages are all titled \"%s\"." % (len(u), pages[s.key(u[0])].title[:90]), "Google can't tell which one to show.", "Give each page its own title. If the pages say the same thing, combine them.", sorted(u))
    r.check("Every title is different", "answer", 4, share(sum(len(u) for u in dup.values()), len(indexable)))
    no_h1 = not_meant("heading-missing", [p.url for p in indexable.values() if not any(p.h1)])
    if no_h1:
        r.add("heading-missing", "worth" if hk in {s.key(u) for u in no_h1} else "nice", "answer", "Pages with no main heading", "%d page(s) have no main heading (H1)." % len(no_h1), "It's the first thing that tells people and Google what the page is about.", "Open the page first. If you see a big line at the top, it may be added after the page loads, and that's usually fine. If not, make the top line a real heading.", no_h1, sure=False)
    r.check("Pages have a main heading", "answer", 3, share(len(no_h1), len(indexable)))
    no_desc = not_meant("description-missing", [p.url for p in indexable.values() if not p.description])
    if no_desc:
        r.add("description-missing", "nice", "answer", "Pages with no description", "%d page(s) have no description." % len(no_desc), "Google writes its own preview when there isn't one. On your main pages it's worth writing yours.", "Start with your home page and your best sellers. One or two plain sentences with real details, like price or area.", no_desc)
    r.check("Main pages have a description", "answer", 2, share(sum(1 for u in no_desc if s.key(u) in important), len([k for k in important if k in indexable])))

    def leftover(p):
        """Long pages can talk about template text, so there only the title, description and headings count."""
        spots = " . ".join([p.title, p.description] + p.h1 + p.h2) + (" . " + p.text if p.words < 400 else "")
        return PLACEHOLDER.search(spots)

    filler = [k for k, p in indexable.items() if leftover(p)]
    for k in filler:
        hit = leftover(pages[k]).group(0)
        r.add("filler:" + s.path_id(pages[k].url), "first" if k in important else "worth", "answer", "Template text is still on a page", "%s says \"%s\"." % (s.path_id(pages[k].url), hit), "It tells visitors the page isn't finished.", "Swap it for your own words, or take the page down.", [pages[k].url], sure=False)
    r.check("No leftover template text", "answer", 3, share(len(filler), len(indexable)))
    old = []
    for p in indexable.values():
        ys = [int(y) for y in re.findall(r"\b(20[12]\d)\b", p.title)]
        if ys and max(ys) < year and not re.search(r"/20[12]\d/", p.url):
            old.append(p.url)
    if old:
        r.add("title-old-year", "nice", "answer", "Titles with an old year in them", "%d page(s) name a past year in the title." % len(old), "People skip results that look out of date.", "Update the page for real, then change the year. Don't change only the year.", old, scored=False)
    img_n = sum(len(p.images) for p in indexable.values())
    no_alt = [(p.url, sum(1 for i in p.images if i["alt"] is None and not i["deco"])) for p in indexable.values()]
    no_alt = [(u, n) for u, n in no_alt if n]
    if no_alt:
        r.add("image-text", "nice", "answer", "Images with no description", "%d image(s) on %d page(s) have no alt text." % (sum(n for _, n in no_alt), len(no_alt)), "Screen readers and Google image search read this to know what the picture shows.", "Describe what's in the picture in a few words. Skip decorative ones.", [u for u, _ in sorted(no_alt, key=lambda x: -x[1])])
    r.check("Images are described", "answer", 1, share(sum(n for _, n in no_alt), img_n))
    if c["complete"] and len(indexable) >= 8:
        few = [(k, len(inbound.get(k, ()))) for k in indexable if k != hk and k in c["linked"]]
        few = sorted([(k, n) for k, n in few if n <= 1], key=lambda x: x[1])
        if few:
            r.add("few-links-in", "worth" if any(k in important for k, _ in few) else "nice", "answer", "Pages with one link or less pointing at them", "%d page(s) are linked from just one place on your site." % len(few), "Links from your own related pages are one of the best-tested ways to lift a page.", "Pick your best pages first. Link to each one from 2 or 3 related pages, inside a sentence.", [pages[k].url for k, _ in few], scored=False)

    # pages that say nearly the same thing, ignoring menus and footers
    prints, seen_in = {}, defaultdict(set)
    for k, p in indexable.items():
        w = re.findall(r"\w+", p.text.lower())
        if len(w) < 40 or re.search(r"([?&]page=|/page/|/tag/|/category/|/author/)", p.url):
            continue
        every = 1 if len(w) < 1500 else 8
        prints[k] = {h for h in (zlib.crc32(" ".join(w[i:i + 5]).encode()) for i in range(len(w) - 4)) if h % every == 0}
        for h in prints[k]:
            seen_in[h].add(k)
    common = {h for h, ks in seen_in.items() if len(prints) >= 6 and len(ks) > len(prints) * 0.5}
    pairs = defaultdict(int)
    for h, ks in seen_in.items():
        if h not in common and 1 < len(ks) <= 12:
            ks = sorted(ks)
            for i, x in enumerate(ks):
                for y in ks[i + 1:]:
                    pairs[(x, y)] += 1
    for (x, y), n in sorted(pairs.items()):
        ax, ay = prints[x] - common, prints[y] - common
        if min(len(ax), len(ay)) >= 15 and n / len(ax | ay) >= 0.8:
            r.add("near-copy:%s+%s" % (s.path_id(pages[x].url), s.path_id(pages[y].url)), "worth", "answer", "Two pages say nearly the same thing", "%s and %s are about %d%% the same." % (s.path_id(pages[x].url), s.path_id(pages[y].url), round(100 * n / len(ax | ay))), "They compete with each other in Google, so neither does as well. If they only differ by a town or a word, Google can also treat them as spam.", "Combine them into the better one and forward the other. Or make each one truly different.", [pages[x].url, pages[y].url], sure=False, scored=False)

    # ---------- 3. Does the internet back you up? ----------
    kinds, brk, own = defaultdict(int), [], []
    for p in pages.values():
        items, bad = s.schema_items(p)
        if bad:
            brk.append(p.url)
        for it in items:
            for t in s.types_of(it):
                kinds[t] += 1
            if it.get("aggregateRating") and re.search(r"Organization|LocalBusiness|Store|Contractor|Dentist|Attorney|Restaurant|ProfessionalService", " ".join(s.types_of(it))):
                own.append(p.url)
    if brk:
        r.add("label-code-broken", "worth", "backed", "Some behind-the-scenes labels are broken", "%d page(s) have structured data (code that labels your business, products or articles) with a typo in it." % len(brk), "Google skips labels it can't read, so you lose the extras like product prices in results.", "Fix or remove the broken block, then test the page in Google's Rich Results Test.", brk)
    if own:
        r.add("own-star-rating", "nice", "backed", "You're giving yourself stars in the code", "%d page(s) label your own business with a star rating." % len(own), "Google doesn't show stars a business gives itself, and made-up ones break its rules.", "Keep real reviews on the page for people. Take the rating out of the code.", own, scored=False)
    r.check("Behind-the-scenes labels work", "backed", 1, None if not kinds and not brk else share(len(brk), len(pages)))

    # ---------- 4. Is it making money? ----------
    phone_links = any(l["href"].lower().startswith("tel:") for p in pages.values() for l in p.links)
    reach = phone_links or any(p.forms or any(re.match(r"(mailto|sms|whatsapp):", l["href"], re.I) for l in p.links) for p in pages.values()) or any(re.search(r"contact|book|schedule|quote|cart|checkout|sign-?up|subscribe|calendly|cal\.com", l["href"], re.I) for p in pages.values() for l in p.links)
    if not reach:
        r.add("no-contact", "first", "money", "There's no way to reach you", "No tappable phone number, email, form, booking or checkout link on the %d page(s) we read." % len(pages), "Being found doesn't help if people can't take the next step.", "Put a phone number people can tap, or a short form, on every page.", [home], sure=False)
    elif cfg.get("type") == "local" and not phone_links:
        r.add("phone-not-tappable", "worth", "money", "People can't tap to call you", "None of your pages have a phone number that dials when you tap it.", "Most people looking for someone local are on their phone.", "Turn your phone number into a tap-to-call link, at the top of every page.", [home])
    r.check("There's a way to reach you", "money", 4, 0 if not reach else 0.5 if cfg.get("type") == "local" and not phone_links else 1)
    novp = [p.url for p in indexable.values() if "width" not in p.viewport.lower()]
    if novp:
        r.add("not-phone-ready", "first" if hk in {s.key(u) for u in novp} else "worth", "money", "Pages aren't set up for phones", "%d page(s) are missing the setting that makes them fit a phone screen." % len(novp), "Google reads the phone version of your site, and most people are on one.", "Turn on the mobile or responsive setting in your theme.", novp)
    r.check("Pages fit a phone", "money", 3, share(len(novp), len(indexable)))
    speed = []
    if a.no_speed or a.look or local:
        if not a.look:
            r.skipped.append("Speed wasn't tested this time.")
        r.check("Fast enough for real visitors", "money", 4, None, "speed wasn't tested")
    else:
        targets = list(dict.fromkeys([home] + keys))[:3]
        with ThreadPoolExecutor(max_workers=3) as pool:
            speed = list(pool.map(lambda u: page_speed(u, os.environ.get("PSI_API_KEY") or os.environ.get("PAGESPEED_API_KEY")), targets))
        good = [x for x in speed if x["ok"]]
        real = next((x.get("page") or x.get("site") for x in good if x.get("page") or x.get("site")), None)
        if real:
            slow = []
            if real.get("lcp", 0) > 2.5:
                slow.append("the main content takes %.1f seconds (Google wants 2.5 or less)" % real["lcp"])
            if real.get("inp", 0) > 200:
                slow.append("taps take %d milliseconds to respond (Google wants 200 or less)" % real["inp"])
            if real.get("cls", 0) > 0.1:
                slow.append("things jump around while it loads (%.2f, Google wants 0.1 or less)" % real["cls"])
            if slow:
                r.add("slow", "worth", "money", "Your site is slow for real visitors", "On phones, %s." % ", and ".join(slow), "Slow pages lose people before they call or buy.", "Start with your biggest images. Shrink them, then test again.", [home])
            r.check("Fast enough for real visitors", "money", 4, share(len(slow), 3))
        else:
            why = "Google doesn't have enough visitors to measure" if good else (speed[0]["why"] if speed else "not tested")
            r.check("Fast enough for real visitors", "money", 4, None, why)
            r.skipped.append("Speed: %s. Free test: https://pagespeed.web.dev/analysis?url=%s" % (why, urllib.parse.quote(home, safe="")))

    ext = [u for u in c["others"] if not re.search(r"(facebook|instagram|linkedin|twitter|x|tiktok|google|youtube|pinterest|wa|t)\.(com|me|co)$", s.bare(urllib.parse.urlsplit(u).netloc))][:40]
    if ext and not local and not a.look:
        with ThreadPoolExecutor(max_workers=10) as pool:
            got = list(pool.map(lambda u: (u, s.fetch(u, a.ua, timeout=8, retries=0)["status"]), ext))
        for u, st in got:
            if st in (404, 410):
                src = [pages[k].url for k in c["others"][u] if k in pages]
                r.add("dead-outside-link:" + s.key(u)[:90], "nice", "answer", "A link to another website is dead", "%s is gone." % u, "Visitors who click it hit a dead end.", "Swap it for a working link, or remove it.", src, scored=False, extra={"target": u})

    # ---------- leave out what they've said is on purpose ----------
    keep, meant = [], []
    for f in r.findings:
        (meant if on_purpose(f["id"]) else keep).append(f)
    for x in r.checks:
        parts = MADE_OF.get(x["name"], ())
        if x["credit"] is not None and x["credit"] < 1 and any(f["check"] in parts for f in meant) and not any(f["check"] in parts for f in keep):
            x["credit"] = 1
    r.findings = sorted(keep, key=lambda f: (LEVELS[f["level"]], ["found", "answer", "backed", "money"].index(f["question"]), -f["count"], f["id"]))

    # ---------- compare with last time ----------
    today = now.strftime("%Y-%m-%d")
    looked = set(res) | set(pages) | set(c["blocked"])
    ran = {x["name"] for x in r.checks if x["credit"] is not None}
    change = None
    if prev:
        before = {f["id"]: f for f in prev["findings"]}
        ids = {f["id"] for f in r.findings}
        meant_ids = {f["id"] for f in meant}
        gone, unseen = [], []
        for i, f in before.items():
            if i in ids or i in meant_ids:
                continue
            on_site = [u for u in f["urls"] if s.bare(urllib.parse.urlsplit(u).netloc) == host and s.SKIP_EXT.search(urllib.parse.urlsplit(u).path) is None]
            seen_all = all(s.key(u) in looked and s.key(u) not in {s.key(x) for x in unsure} for u in on_site)
            needs_full = f["check"] in ("no-links-in", "few-links-in") and not c["complete"]
            needs_speed = f["check"] == "slow" and "Fast enough for real visitors" not in ran
            needs_net = f["check"] in ("ai-firewall", "two-addresses", "slash-twins", "slash-mismatch", "not-secure-open", "other-address-dead", "fake-ok") and local
            (gone if seen_all and not needs_full and not needs_speed and not needs_net else unseen).append({k: f[k] for k in ("id", "title", "what", "level")})
        for f in r.findings:
            b = before.get(f["id"])
            f["first_seen"] = b.get("first_seen", prev["date"]) if b else today
            f["status"] = "still" if b else "new"
            if b and b["count"] != f["count"]:
                f["was"] = b["count"]
        change = {"cleared": sum(1 for i in before if i in meant_ids), "since": prev["date"], "score_before": prev["score"], "fixed": gone, "new": [f["id"] for f in r.findings if f["status"] == "new"], "still": [f["id"] for f in r.findings if f["status"] == "still"], "not_looked_at": unseen}
    else:
        for f in r.findings:
            f["first_seen"], f["status"] = today, "first"

    # ---------- how heavy the key pages are ----------
    weight = []
    if not a.look:
        for k in list(dict.fromkeys([hk] + [s.key(u) for u in keys]))[:6]:
            if k in pages:
                weight.append(weigh(pages[k], res.get(k, {}), a.ua))

    # ---------- score ----------
    done = [x for x in r.checks if x["credit"] is not None]
    total = sum(x["weight"] for x in done)
    score = round(100 * sum(x["weight"] * x["credit"] for x in done) / total) if total else 0
    if not ok_home or not g_home or hk in noindex:
        score = min(score, 20)
    by_q = {}
    for q in ("found", "answer", "backed", "money"):
        d = [x for x in done if x["question"] == q]
        by_q[q] = {"passed": sum(1 for x in d if x["credit"] == 1), "checked": len(d)}

    html = "".join((s.text_of(first)[:400000], str(first["headers"])))
    platform = next((n for n, rx in PLATFORMS if re.search(rx, html)), None)
    allp = list(pages.values())
    phones = sorted({l["href"][4:].strip() for p in allp for l in p.links if l["href"].lower().startswith("tel:")})
    in_text = sorted({m.strip() for p in allp for m in re.findall(r"(?<![\d-])(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}(?![\d-])", p.text)})
    made_up = re.compile(r"555\D?01\d\d\D*$")  # 555-0100 to 555-0199 are set aside for examples
    phones, in_text = [x for x in phones if not made_up.search(x)], [x for x in in_text if not made_up.search(x)]
    facts = {
        "platform": platform, "home_title": hp.title if hp else "", "home_description": hp.description if hp else "", "home_heading": (hp.h1 or [""])[0] if hp else "",
        "home_text": hp.text[:1500] if hp else "", "phones": phones[:5], "phones_in_text": in_text[:5], "pages_with_forms": sorted(s.path_id(p.url) for p in allp if p.forms)[:15],
        "about_or_contact": sorted(s.path_id(p.url) for p in allp if re.search(r"/(about|contact|team|our-story|our-team|who-we-are)([-_/.][^/]*)?/?$", urllib.parse.urlsplit(p.url).path, re.I))[:10], "schema_types": dict(sorted(kinds.items(), key=lambda x: -x[1])[:20]),
        "outside_profiles": [u for u in sorted(c["others"], key=lambda u: (-(hk in c["others"][u]), -len(c["others"][u]), u)) if re.search(r"^https?://([\w-]+\.)*(facebook\.com|instagram\.com|linkedin\.com|youtube\.com|tiktok\.com|x\.com|twitter\.com|threads\.(net|com)|yelp\.com|g\.page|maps\.app\.goo\.gl|google\.[a-z.]+/maps|trustpilot\.com|bbb\.org|angi\.com|nextdoor\.com|houzz\.com)(/|$)", u, re.I) and (hk in c["others"][u] or len(c["others"][u]) >= max(2, len(pages) * 0.3))][:15],
        "most_linked": [s.path_id(pages[k].url) for k in sorted(indexable, key=lambda k: -len(inbound.get(k, ())))[:12]],
    }
    data = {
        "site": origin, "home": home, "date": today, "time": now.strftime("%H:%M"), "score": score, "questions": by_q, "pages_read": len(pages), "whole_site": c["complete"],
        "in_sitemap": len(sm_pages), "checks": r.checks, "findings": r.findings, "on_purpose": [{"id": f["id"], "title": f["title"]} for f in meant], "notes": r.notes, "not_checked": [plain(x) for x in r.skipped],
        "speed": speed, "facts": facts, "change": change, "visible": sorted(indexable), "weight": weight,
    }
    lost, unsure_keys = [], {s.key(u) for u in unsure}
    past = [] if a.look else history(out, redo)
    ever = {k for d in past[-26:] for k in d.get("visible", [])}
    missing = [k for k in sorted(ever - set(indexable)) if k not in unsure_keys]
    alone = [k for k in missing if k not in res and k not in pages][:40] if c["complete"] and not a.look else []
    with ThreadPoolExecutor(max_workers=6) as pool:  # nothing links to these any more, so ask for them by name
        got = dict(zip(alone, pool.map(lambda k: s.fetch("%s://%s" % (fp.scheme, k), a.ua, timeout=12), alone)))
    for k in missing:
        pid = "/" + k.split("/", 1)[1]
        if k in got and (got[k]["status"] in (0, 429) or got[k]["status"] >= 500 or (got[k]["status"] == 200 and s.key(got[k]["final"]) == k)):
            continue
        end = got.get(k) or res.get(k)
        if end and end["status"] == 200 and s.key(end["final"]) != k and s.key(end["final"]) in indexable:
            continue  # moved, and the old address sends people to a page that works
        if (k in res or k in pages or k in got) and not on_purpose("hidden:" + pid) and not on_purpose("gone:" + pid):
            lost.append(pid)
    data["watch"] = [] if a.look else slipping(data, past)
    if lost:
        data["watch"].insert(0, {"what": "pages", "say": "%d page(s) that used to be able to show in Google can't now: %s%s." % (len(lost), ", ".join(lost[:5]), " and more" if len(lost) > 5 else "")})
    if not c["complete"]:
        data["not_checked"].append("Only the first %d pages were read, so page-by-page counts cover those." % len(pages))
    if a.look:
        out.mkdir(parents=True, exist_ok=True)
        (out / "first-look.json").write_text(json.dumps({"site": origin, "home": home, "date": today, "pages_read": len(pages), "whole_site": c["complete"], "facts": facts, "hidden_pages": sorted(s.path_id(pages[k].url) for k in noindex),
            "pages": [{"page": s.path_id(p.url), "title": p.title, "heading": (p.h1 or [""])[0], "words": p.words, "links_in": len(inbound.get(k, ()))} for k, p in sorted(pages.items())]}, indent=1, ensure_ascii=False), encoding="utf-8")
        print("SAVED %s | %d pages read | platform: %s" % (out / "first-look.json", len(pages), platform or "unknown"))
        print(json.dumps(facts, indent=1, ensure_ascii=False))
        return
    folder = redo or out / "runs" / today
    n = 2
    while not redo and (folder / "findings.json").exists():
        folder = out / "runs" / ("%s-%d" % (today, n))
        n += 1
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "findings.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    with open(folder / "pages.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["page", "title", "description", "main heading", "words", "pages linking to it", "clicks from home", "shows in google"])
        for k, p in sorted(pages.items(), key=lambda x: s.path_id(x[1].url)):
            dep = c["depth"].get(k, 99)
            w.writerow([p.url, p.title, p.description, " | ".join(p.h1), p.words, len(inbound.get(k, ())), "" if dep >= 99 else dep, "hidden" if k in noindex else "yes" if k in indexable else "points elsewhere"])

    print("SAVED %s" % folder)
    print("SITE %s | platform: %s | %d pages read%s | %d in sitemap" % (origin, platform or "unknown", len(pages), "" if c["complete"] else " (not the whole site)", len(sm_pages)))
    print("SCORE %d/100 (how ready the site is, not where it ranks)%s" % (score, " | last time %d" % prev["score"] if prev else ""))
    for q, label in (("found", "Can they find you?"), ("answer", "Do you have the best answer?"), ("backed", "Does the internet back you up?"), ("money", "Is it making money?")):
        print("  %s %d of %d technical checks good" % (label, by_q[q]["passed"], by_q[q]["checked"]))
    if change and change["cleared"] and score > prev["score"]:
        print("NOTE %d thing(s) from last time are now marked as fine, so part of the score change is that, not a fix." % change["cleared"])
    if change:
        print("SINCE %s: %d fixed, %d new, %d still open, %d not looked at" % (change["since"], len(change["fixed"]), len(change["new"]), len(change["still"]), len(change["not_looked_at"])))
        for f in change["fixed"]:
            print("  FIXED %s" % f["id"])
    for w in data["watch"]:
        print("WATCH %s%s" % (w["say"], " Look at: %s" % "; ".join(w["look"]) if w.get("look") else ""))
    kinds_seen = defaultdict(list)
    for f in r.findings:
        kinds_seen[(f["level"], f["check"])].append(f)
    for (level, chk), group in kinds_seen.items():
        for f in group[: 3 if len(group) > 6 else 6]:
            print("[%s%s%s] %s: %s%s" % (f["level"], "" if f["sure"] else ", check by eye", ", NEW" if f["status"] == "new" else "", f["id"], f["what"], " (was %d)" % f["was"] if "was" in f else ""))
        if len(group) > 6:
            print("   ...and %d more like this (%s). Treat them as one job, since they likely share a cause." % (len(group) - 3, chk))
    for x in data["not_checked"]:
        print("NOT CHECKED %s" % plain(x))


if __name__ == "__main__":
    main()
