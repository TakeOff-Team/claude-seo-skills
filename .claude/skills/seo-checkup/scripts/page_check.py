#!/usr/bin/env python3
"""Look at one page the way a search engine does. Use it before and after a change.

    python3 page_check.py https://example.com/roofing --save before.json
    python3 page_check.py https://example.com/roofing --compare before.json --title "New title"
    python3 page_check.py https://example.com/old-page --goes-to https://example.com/new-page

Exit code 0 = everything asked for is live and nothing important broke. 1 = something needs a look.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seolib as s  # noqa: E402

for _out in (sys.stdout, sys.stderr):  # Windows can stop on characters it doesn't know
    if hasattr(_out, "reconfigure"):
        _out.reconfigure(encoding="utf-8", errors="replace")


def snapshot(url):
    r = s.fetch(url)
    if s.cloud_block(r):
        sys.exit(s.CLOUD_NOTE % url)
    p = s.Page(r["final"], s.text_of(r)) if r["status"] == 200 and s.is_html(r) else None
    out = {"url": url, "status": r["status"], "ends_at": r["final"], "steps": len(r["hops"]), "error": r["error"]}
    if not p and r["status"] == 200:
        out["raw"] = s.text_of(r)[:400000]
    if p:
        items, broken = s.schema_items(p)
        rob = s.fetch(s.urllib.parse.urljoin(r["final"], "/robots.txt"))
        rules = s.Robots(s.text_of(rob) if rob["status"] == 200 and not s.is_html(rob) else "")
        out.update({
            "title": p.title, "description": p.description, "headings": p.h1, "subheadings": p.h2[:40], "main_version": p.canonicals[0] if p.canonicals else "",
            "hidden_from_google": "noindex" in s.directives(p, r["headers"]), "google_allowed": rules.allowed("Googlebot", r["final"]), "chatgpt_allowed": rules.allowed("OAI-SearchBot", r["final"]),
            "words": p.words, "links": sorted({s.path_id(p.absolute(l["href"])) for l in p.links if p.absolute(l["href"]) and s.bare(s.urllib.parse.urlsplit(p.absolute(l["href"])).netloc) == s.bare(s.urllib.parse.urlsplit(r["final"]).netloc)}),
            "labels": sorted({t for i in items for t in s.types_of(i)}), "broken_labels": len(broken), "images_without_text": sum(1 for i in p.images if i["alt"] is None and not i["deco"]), "text": p.text[:60000],
        })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--save")
    ap.add_argument("--compare")
    ap.add_argument("--title")
    ap.add_argument("--description")
    ap.add_argument("--heading")
    ap.add_argument("--has", action="append", default=[], help="words that must be on the page")
    ap.add_argument("--links-to", action="append", default=[], help="a page this one must link to")
    ap.add_argument("--hidden", action="store_true", help="this page is meant to be hidden from Google")
    ap.add_argument("--lacks", action="append", default=[], help="words that must be gone")
    ap.add_argument("--dropped", action="append", default=[], help="a link you took out on purpose")
    ap.add_argument("--goes-to", help="where this address should forward")
    a = ap.parse_args()
    now, good, bad = snapshot(a.url), [], []

    def want(ok, yes, no):
        (good if ok else bad).append(yes if ok else no)

    if a.goes_to:
        want(now["status"] == 200 and s.key(now["ends_at"]) == s.key(a.goes_to), "Forwards to %s" % a.goes_to, "Ends at %s (code %s), not %s" % (now["ends_at"], now["status"], a.goes_to))
        if now["steps"] > 1:
            bad.append("Takes %d hops to get there. One is best" % now["steps"])
    else:
        want(now["status"] == 200, "The page opens", "The page doesn't open (code %s %s)" % (now["status"], now["error"] or ""))
    if now.get("title") is not None and not a.goes_to:
        if a.hidden:
            want(now["hidden_from_google"], "It's hidden from Google, as asked", "It's NOT hidden from Google yet")
        else:
            want(not now["hidden_from_google"], "Google can list it", "It's hidden from Google (noindex)")
        want(now["google_allowed"], "Google is allowed to read it", "robots.txt blocks Google from it")
        if now["main_version"]:
            want(s.key(now["main_version"]) == s.key(now["ends_at"]), "It names itself as the main version", "It names a different main version: %s" % now["main_version"])
        want(not now["broken_labels"], "Behind-the-scenes labels are readable", "%d block(s) of structured data are broken" % now["broken_labels"])
        for name, val, got in (("Title", a.title, now["title"]), ("Description", a.description, now["description"])):
            if val is not None:
                want(got.strip() == val.strip(), "%s is live" % name, "%s isn't live yet. The page still says: %s" % (name, got or "(nothing)"))
        if a.heading is not None:
            want(a.heading.strip() in now["headings"], "Heading is live", "Heading isn't live yet. The page says: %s" % (now["headings"] or "(nothing)"))
        for l in a.links_to:
            t = s.path_id(s.urllib.parse.urljoin(now["ends_at"], l))
            want(t in now["links"], "Links to %s" % t, "No link to %s yet" % t)
    if (a.has or a.lacks) and not a.goes_to:
        body = " ".join((now.get("text") or now.get("raw") or "").lower().split())
        for h in a.has:
            want(" ".join(h.lower().split()) in body, "Found on the page: %s" % h[:70], "Not on the page yet: %s" % h[:70])
        for h in a.lacks:
            want(" ".join(h.lower().split()) not in body, "Gone from the page: %s" % h[:70], "Still on the page: %s" % h[:70])
    if now.get("title") is None and now["status"] == 200 and not a.goes_to:
        for flag in ("title", "description", "heading", "links_to", "hidden"):
            if getattr(a, flag):
                bad.append("This isn't a web page, so --%s can't be checked. Use --has or --lacks" % flag.replace("_", "-"))
    if a.compare:
        was = json.loads(Path(a.compare).read_text(encoding="utf-8"))
        if was.get("title") is not None and now.get("title") is not None:
            if now["words"] < was["words"] * 0.7:
                bad.append("The page lost a lot of words: %d before, %d now. Check nothing got wiped" % (was["words"], now["words"]))
            meant = {s.path_id(s.urllib.parse.urljoin(now["ends_at"], x)) for x in a.dropped}
            lost = [x for x in was["links"] if x not in now["links"] and x not in meant]
            dead = [x for x in lost[:20] if s.fetch(s.urllib.parse.urljoin(now["ends_at"], x))["status"] in (404, 410)]
            lost = [x for x in lost if x not in dead]
            if dead:
                good.append("Dead links are gone: %s" % ", ".join(dead))
            if lost:
                bad.append("Links that were there before are gone: %s" % ", ".join(lost[:8]))
            gone = [x for x in was["labels"] if x not in now["labels"]]
            if gone:
                bad.append("Structured data that was there before is gone: %s" % ", ".join(gone))
            for name, k, asked in (("Title", "title", a.title), ("Description", "description", a.description), ("Heading", "headings", a.heading), ("Main version", "main_version", None)):
                if was[k] != now[k] and asked is None:
                    bad.append("%s changed and nobody asked for it. Before: %s | Now: %s" % (name, was[k], now[k]))
    if a.save:
        Path(a.save).parent.mkdir(parents=True, exist_ok=True)
        Path(a.save).write_text(json.dumps(now, indent=1, ensure_ascii=False), encoding="utf-8")
    for k in ("status", "ends_at", "title", "description", "headings", "main_version", "words", "labels"):
        if k in now:
            print("%s: %s" % (k, now[k]))
    print()
    for g in good:
        print("GOOD  " + g)
    for b in bad:
        print("LOOK  " + b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
