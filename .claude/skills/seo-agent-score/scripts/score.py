#!/usr/bin/env python3
"""Gets a site's Is Agentic report (free, made by Vercel, scans run by Ora) and sorts it into what matters.

    python3 score.py https://their-site.com --type local --out SITE

It only reads a report that already exists. It never starts a new one.
Needs Python 3.8+ and nothing else.
"""
import argparse
import json
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

for _out in (sys.stdout, sys.stderr):  # Windows can stop on characters it doesn't know
    if hasattr(_out, "reconfigure"):
        _out.reconfigure(encoding="utf-8", errors="replace")

API = "https://is-agentic.com/api/v1/report?url="
# helps people find you, or trust you, on normal search too
BOTH = {
    "agent-crawler-reachability": "Your site is turning AI tools away at the door",
    "content-no-js": "AI may not see all the words on your page",
    "redirect-hygiene": "Some old links forward people in a way AI can't follow",
    "sitemap": "The list of your pages for search engines is missing or broken",
    "trust-anchors": "Your about, contact or privacy page is missing or thin",
    "metadata-completeness": "A few basic hidden labels are missing from your home page",
    "json-ld": "The hidden label saying what kind of business you are is missing or incomplete",
    "org-schema-completeness": "The hidden label about your business is missing contact details or an address",
    "pricing-info": "Your prices are hard to find",
    "brand-search-accuracy": "Your site is hard to find by name",
}
# only for AI tools that visit the site. Google says its search doesn't use these
EXTRA = {
    "agent-friendly-404": "A plain-text 'page not found' for AI tools",
    "markdown-negotiation-vary": "A plain-text copy of your home page for AI tools",
    "agent-instruction": "A note telling AI tools when to send people to you",
}


def secure():
    """A fresh Python install can come without the certificates it needs, so borrow the computer's."""
    ctx = ssl.create_default_context()
    if not ctx.get_ca_certs():
        for path in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt"):
            try:
                ctx.load_verify_locations(path)
                break
            except (OSError, ssl.SSLError):
                continue
    return ctx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("--type", default="", help="local, service, b2b, software, store or content")
    ap.add_argument("--out", help="the site's folder, for example seo/example.com")
    a = ap.parse_args()
    site = a.site if "://" in a.site else "https://" + a.site
    p = urllib.parse.urlsplit(site)
    host = p.hostname or ""
    if p.username or p.password or "." not in host or host.endswith((".test", ".local", ".localhost")) or host.replace(".", "").isdigit():
        sys.exit("NOT PUBLIC: this only works on a site anyone can open on the web.")
    target = "https://" + host + p.path.rstrip("/")  # anything after a ? is left out on purpose
    page = "https://is-agentic.com/scan/" + host + p.path.rstrip("/")
    req = urllib.request.Request(API + urllib.parse.quote(target, safe=""), headers={"User-Agent": "seo-agent-score/1.0", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30, context=secure()) as r:
            d = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            twin = host[4:] if host.startswith("www.") else "www." + host
            print("NO REPORT YET for %s. Start one at https://is-agentic.com, then run this again. Reports for %s are kept separately, so use the address the site really opens on." % (host, twin))
            return
        sys.exit("TRY AGAIN SOON: the scoring site answered with code %d." % e.code)
    except (OSError, ValueError) as e:
        sys.exit("COULDN'T REACH the scoring site from here (%s). Read the report in a browser instead: %s" % (e, page))
    if d.get("score") is None:
        print("NO SCORE: %s\nREPORT %s" % (d.get("score_label", ""), d.get("report_url", page)))
        return
    when = d.get("scanned_at", "")
    try:
        age = (datetime.now(timezone.utc) - datetime.fromisoformat(when.replace("Z", "+00:00"))).days
    except ValueError:
        age = None
    print("SCORE %s/100 for %s, checked %s%s" % (d["score"], d.get("display_target", host), when[:10], " (%d days old: offer a fresh one)" % age if age and age > 6 else ""))
    print("REPORT %s" % d.get("report_url", page))
    groups = {"both": [], "extra": [], "software": []}
    for i in d.get("issues", []):
        k = i.get("id", "")
        # a missing page that doesn't say "not found" confuses Google too
        if k == "agent-friendly-404" and "correctly returns HTTP 404" not in i.get("details", ""):
            groups["both"].append((i, "Missing pages may not say 'not found'"))
        elif k in BOTH:
            groups["both"].append((i, BOTH[k]))
        elif k in EXTRA:
            groups["extra"].append((i, EXTRA[k]))
        else:
            groups["software"].append((i, i.get("name", k)))
    for g, label in (("both", "WORTH A LOOK: helps with normal search or trust too"), ("extra", "OPTIONAL: only for AI tools that visit. Google Search doesn't use these"),
                     ("software", "FOR SOFTWARE COMPANIES: about connecting other programs to theirs" + ("" if a.type == "software" else ". Skip it unless they have that"))):
        if groups[g]:
            print("\n" + label)
        for i, plain in groups[g]:
            print("- %s [%s, %s]" % (plain, i.get("id"), i.get("result")))
            if g == "both" or a.type == "software":
                print("    saw: %s" % " ".join(i.get("details", "").split())[:400])
    if a.out:
        f = Path(a.out) / "agent-score.json"
        try:
            old = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
        except ValueError:
            old = []
        last = next((x for x in reversed(old) if x["checked"] != when), None)
        if last:
            print("\nLAST TIME %s/100, checked %s" % (last["score"], last["checked"][:10]))
        if not any(x["checked"] == when for x in old):
            old.append({"saved": date.today().isoformat(), "checked": when, "score": d["score"], "report": d.get("report_url", page), "open": [i.get("id") for i in d.get("issues", [])]})
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(old, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
