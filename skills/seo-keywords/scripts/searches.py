#!/usr/bin/env python3
"""Turns Google Search Console data into a short list of what to work on.

    python3 searches.py data/*.csv --brand "acme,acme roofing" --out seo/example.com/searches.json
    python3 searches.py export.zip --brand acme
    python3 searches.py now.json --before last-period.json --brand acme

Reads the zip or CSV you download from Search Console, or JSON rows from its data feed
({"keys": [query, page], "clicks", "impressions", "ctr", "position"}), or the short form
[[search, page, clicks, times seen, spot], ...]. Nothing to install.
"""
import argparse
import csv
import io
import json
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

for _out in (sys.stdout, sys.stderr):  # Windows can stop on characters it doesn't know
    if hasattr(_out, "reconfigure"):
        _out.reconfigure(encoding="utf-8", errors="replace")


def num(x):
    x = str(x).replace("%", "").replace("\u00a0", "").replace(" ", "").strip()
    if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", x):
        x = x.replace(",", "")
    try:
        return float(x.replace(",", "."))
    except ValueError:
        return 0.0


def rows_from_csv(text):
    rd = list(csv.reader(io.StringIO(text.lstrip("\ufeff"))))
    if len(rd) < 2 or len(rd[0]) < 5:
        return []
    head = [h.lower() for h in rd[0]]
    if len(head) == 5:
        body = [r for r in rd[1:] if len(r) == 5 and r[0]]
        out = [{"k": r[0], "clicks": num(r[1]), "imp": num(r[2]), "pos": num(r[4])} for r in body]
        if out and all(re.fullmatch(r"\d{4}-\d\d-\d\d", r["k"]) for r in out[:3]):
            return []
        kind = "page" if out and sum(r["k"].startswith("http") for r in out) > len(out) / 2 else "query"
        if kind == "query" and re.search(r"countr|device|appearance|date|pays|land|dispositi|gerät", head[0]):
            return []
        return [{"query": r["k"] if kind == "query" else None, "page": r["k"] if kind == "page" else None, "clicks": r["clicks"], "imp": r["imp"], "pos": r["pos"]} for r in out]
    return []


def rows_from_json(d):
    while isinstance(d, dict) and "rows" not in d:
        nxt = next((d[k] for k in ("data", "response_data", "result", "results") if k in d), None)
        if nxt is None:
            return []
        d = nxt
    out = []
    for r in d["rows"] if isinstance(d, dict) else d:
        if isinstance(r, list) and len(r) == 5:
            out.append({"query": str(r[0]), "page": str(r[1]) or None, "clicks": float(r[2]), "imp": float(r[3]), "pos": float(r[4])})
            continue
        ks = r.get("keys", [])
        out.append({"query": next((k for k in ks if not str(k).startswith(("http", "sc-"))), None), "page": next((k for k in ks if str(k).startswith("http")), None), "clicks": float(r.get("clicks", 0)), "imp": float(r.get("impressions", 0)), "pos": float(r.get("position", 0))})
    return out


def load(paths):
    rows = []
    for p in map(Path, paths):
        if p.suffix.lower() == ".zip":
            with zipfile.ZipFile(p) as z:
                for n in z.namelist():
                    if n.lower().endswith(".csv"):
                        rows += rows_from_csv(z.read(n).decode("utf-8", "replace"))
        elif p.suffix.lower() == ".json":
            rows += rows_from_json(json.loads(p.read_text(encoding="utf-8")))
        else:
            rows += rows_from_csv(p.read_text(encoding="utf-8", errors="replace"))
    return rows


def by_query(rows):
    """Prefer rows that name both the search and the page. Never add them to rows that name only one."""
    pairs = [r for r in rows if r["query"] and r["page"]]
    use = pairs or [r for r in rows if r["query"]]
    g = defaultdict(lambda: {"clicks": 0.0, "imp": 0.0, "w": 0.0, "pages": defaultdict(lambda: [0.0, 0.0, 0.0])})
    for r in use:
        x = g[r["query"].strip().lower()]
        x["clicks"] += r["clicks"]
        x["imp"] += r["imp"]
        x["w"] += r["pos"] * r["imp"]
        if r["page"]:
            pg = x["pages"][r["page"].split("#")[0].rstrip("/") + "/"]
            pg[0] += r["clicks"]
            pg[1] += r["imp"]
            pg[2] += r["pos"] * r["imp"]
    return {q: {"clicks": int(x["clicks"]), "imp": int(x["imp"]), "pos": round(x["w"] / x["imp"], 1) if x["imp"] else 0, "pages": sorted(({"page": p, "clicks": int(v[0]), "imp": int(v[1]), "pos": round(v[2] / v[1], 1) if v[1] else 0} for p, v in x["pages"].items()), key=lambda y: (-y["clicks"], -y["imp"]))} for q, x in g.items()}


SMALL = set("a an the to for of in on and or with is are be do does how what which who when where why can i my your you me it its this that from by at as vs best top free new use using get near".split())


def words_of(t):
    """The words that matter, with plurals folded together: 'plugins' and 'plugin' count as one."""
    out = []
    for w in re.findall(r"[\w']+", t.lower()):
        w = w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "is", "us")) else w
        if w not in SMALL and w not in out:
            out.append(w)
    return out


def topics(searches):
    """Many wordings of one idea look tiny one by one. This adds them up: pairs of words that keep showing up together."""
    left, out = dict(searches), []
    while left and len(out) < 25:
        size, names = defaultdict(float), defaultdict(set)
        for t, x in left.items():
            ws = sorted(words_of(t))[:8]
            for i, a in enumerate(ws):
                for b in ws[i + 1:]:
                    size[(a, b)] += x["imp"]
                    names[(a, b)].add(t)
        many = [k for k in size if len(names[k]) >= 3]
        if not many:
            break
        k = max(many, key=lambda z: (size[z], len(names[z]), z))
        got = {t: left.pop(t) for t in names[k]}
        imp = sum(x["imp"] for x in got.values())
        pages = defaultdict(int)
        for x in got.values():
            for p in x["pages"]:
                pages[p["page"]] += p["imp"]
        order = sorted(got, key=lambda t: -got[t]["imp"])
        out.append({"topic": " + ".join(sorted(k, key=lambda w: order[0].find(w))), "wordings": len(got), "imp": imp, "clicks": sum(x["clicks"] for x in got.values()), "pos": round(sum(x["pos"] * x["imp"] for x in got.values()) / imp, 1) if imp else 0,
                    "examples": order[:6], "pages": [{"page": p, "imp": n} for p, n in sorted(pages.items(), key=lambda y: -y[1])[:4]]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--before", nargs="+", default=[])
    ap.add_argument("--brand", default="", help="the business name and nicknames, comma separated")
    ap.add_argument("--out")
    ap.add_argument("--min", type=int, default=0, help="ignore searches seen fewer times than this")
    a = ap.parse_args()
    rows = load(a.files)
    q = by_query(rows)
    if not q:
        sys.exit("No searches found in those files. Export from Search Console > Performance > Search results > Export.")
    names = [b.strip().lower() for b in a.brand.split(",") if b.strip()]
    squash = lambda t: re.sub(r"[^a-z0-9]", "", t)

    def branded(t):
        return any(n in t or (len(squash(n)) > 4 and squash(n) in squash(t)) for n in names)

    def junk(t):
        """Pasted code, web addresses and search operators aren't things a customer types."""
        return len(t) > 90 or bool(re.search(r"https?://|site:|[{}()<>|\\=]|^[/@.&\"'\[?-]|\.(sh|ps1|py)\b", t))

    seen = sorted((x["imp"] for x in q.values()), reverse=True)
    floor = a.min or max(5, min(50, seen[len(seen) // 4] if len(seen) > 40 else 5))
    other = {t: x for t, x in q.items() if not branded(t) and not junk(t)}
    close = sorted(([t, x] for t, x in other.items() if 4 <= x["pos"] <= 20 and x["imp"] >= floor), key=lambda y: -(y[1]["imp"] / (y[1]["pos"] ** 0.5)))
    far = sorted(([t, x] for t, x in other.items() if x["pos"] > 20 and x["imp"] >= floor), key=lambda y: -y[1]["imp"])
    groups = [g for g in topics(other) if g["imp"] >= floor]
    split = []
    for t, x in other.items():
        big = [p for p in x["pages"] if p["imp"] >= max(floor, x["imp"] * 0.25)]
        if len(big) > 1:
            split.append([t, dict(x, pages=big)])
    split.sort(key=lambda y: -y[1]["imp"])
    drops = []
    if a.before:
        old = by_query(load(a.before))
        for t, b in old.items():
            n = q.get(t, {"clicks": 0, "imp": 0, "pos": 0, "pages": []})
            if b["clicks"] >= 5 and n["clicks"] <= b["clicks"] * 0.6:
                drops.append({"search": t, "clicks_before": b["clicks"], "clicks_now": n["clicks"], "spot_before": b["pos"], "spot_now": n["pos"] or None, "seen_before": b["imp"], "seen_now": n["imp"], "page": (n["pages"] or b["pages"] or [{}])[0].get("page")})
        drops.sort(key=lambda d: d["clicks_now"] - d["clicks_before"])
    pages = [r for r in rows if r["page"] and not r["query"]]
    tot = {"clicks": sum(x["clicks"] for x in q.values()), "imp": sum(x["imp"] for x in q.values()), "brand_clicks": sum(x["clicks"] for t, x in q.items() if branded(t))}
    flat = lambda items, n: [dict(search=t, **x) for t, x in items[:n]]
    data = {"total": tot, "searches": len(q), "ignored_below": floor, "names": names, "skipped": sum(1 for t in q if junk(t)), "topics": groups, "close": flat(close, 40), "far": flat(far, 40), "two_pages": flat(split, 20), "drops": drops[:30],
            "top": flat(sorted(q.items(), key=lambda y: -y[1]["clicks"]), 25), "top_pages": sorted(({"page": r["page"], "clicks": int(r["clicks"]), "imp": int(r["imp"]), "pos": round(r["pos"], 1)} for r in pages), key=lambda r: -r["clicks"])[:25]}
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        print("SAVED %s" % a.out)
    print("%d searches | %d clicks | seen %d times | %d clicks from people who already knew the name" % (len(q), tot["clicks"], tot["imp"], tot["brand_clicks"]))
    print("(Google leaves out rare searches, so these add up to less than the totals in Search Console.)")

    def show(name, items):
        print("\n%s (%d)" % (name, len(items)))
        for t, x in items[:15]:
            print("  %-55s spot %5.1f | seen %6d | clicks %4d | %s" % (t[:55], x["pos"], x["imp"], x["clicks"], x["pages"][0]["page"] if x["pages"] else "page not in this file"))

    print("\nTOPICS: different wordings of one idea, added up. Most come down to one page each (%d)" % len(groups))
    for g in groups[:15]:
        print("  %-30s %3d wordings | spot %5.1f | seen %6d | clicks %4d | like: %s | %s" % (g["topic"][:30], g["wordings"], g["pos"], g["imp"], g["clicks"], "; ".join(x[:45] for x in g["examples"][:3]), g["pages"][0]["page"] if g["pages"] else "page not in this file"))
    show("ALMOST THERE: already showing, spots 4 to 20", close)
    show("FAR BACK: showing past spot 20. Maybe no page really answers it", far)
    show("TWO PAGES SHARING ONE SEARCH: look before acting, this can be fine", split)
    if a.before:
        print("\nDROPPED (%d)" % len(drops))
        for d in drops[:15]:
            print("  %-55s clicks %d to %d | spot %s to %s" % (d["search"][:55], d["clicks_before"], d["clicks_now"], d["spot_before"], d["spot_now"]))


if __name__ == "__main__":
    main()
