#!/usr/bin/env python3
"""Turns a run into one page the owner can read: report.html, next to findings.json.

    python3 report.py seo/example.com/runs/2026-12-30

Reads findings.json, and review.json if it's there (what Claude judged; the shape is in SKILL.md).
"""
import fnmatch
import html
import json
import re
import sys
from pathlib import Path

for _out in (sys.stdout, sys.stderr):  # Windows can stop on characters it doesn't know
    if hasattr(_out, "reconfigure"):
        _out.reconfigure(encoding="utf-8", errors="replace")

QS = [("found", "Can they find you?"), ("answer", "Do you have the best answer?"), ("backed", "Does the internet back you up?"), ("money", "Is it making money?")]
WORD = {"yes": "Yes", "mostly": "Mostly", "not_yet": "Not yet", "unknown": "Not checked yet"}
LEVEL = {"first": "Do first", "worth": "Worth doing", "nice": "Nice to have"}
# search words the report can't avoid, explained once at the end when they show up
MEANS = [("sitemap", r"sitemap", "a list of your pages that you hand to Google"), ("robots.txt", r"robots\.txt", "a small file that tells search engines which pages they can open"), ("noindex", r"noindex", "a hidden note on a page that tells Google to leave it out"), ("main heading (H1)", r"\bH1\b|main heading", "the big line at the top of a page"),
         ("title", r"\btitles?\b", "the blue link people click in Google"), ("description", r"\bdescriptions?\b", "the gray text under the blue link"), ("code 404", r"\b404\b", "'page not found'"), ("redirect", r"\bredirect|\bforwards?\b", "sending visitors from an old address to a new one")]
NICER = {"Images are described": "Pictures have a written description", "Behind-the-scenes labels work": "The hidden labels Google reads are in order", "Each page points at itself as the main version": "No page sends Google to the wrong address", "Every page has a real title": "Every page has a title that says something", "There's a way to reach you": "People can take a next step"}
CSS = """
:root{--ink:#1d1c1a;--soft:#6b675f;--line:#e4e0d8;--bg:#faf8f4;--card:#fff;--pop:#b8522f}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}
main{max-width:780px;margin:0 auto;padding:56px 24px 80px}h1{font-size:32px;line-height:1.2;margin:0 0 8px;letter-spacing:-.02em;text-wrap:balance}
h2{font-size:22px;margin:52px 0 14px;letter-spacing:-.01em}h3{font-size:17px;margin:0 0 4px}p{margin:0 0 10px}.soft{color:var(--soft)}small,.soft small{font-size:14px}
.score{display:flex;align-items:baseline;gap:14px;margin:28px 0 6px;flex-wrap:wrap}.score b{font-size:60px;line-height:1;letter-spacing:-.04em;font-variant-numeric:tabular-nums}
ol.top{list-style:none;padding:0;margin:0;counter-reset:n}ol.top li{counter-increment:n;padding:20px 0 14px 52px;border-top:1px solid var(--line);position:relative}
ol.top li:before{content:counter(n);position:absolute;left:0;top:16px;font-size:28px;font-weight:600;color:var(--pop)}
table{border-collapse:collapse;width:100%}td,th{padding:12px 12px 12px 0;border-top:1px solid var(--line);vertical-align:top;text-align:left}th{font-weight:600;font-size:14px;color:var(--soft);border:0;padding-bottom:4px}td.v{white-space:nowrap;font-weight:600}
details{border-top:1px solid var(--line);padding:12px 0}summary{cursor:pointer;font-weight:600}summary span{font-weight:400;color:var(--soft)}details>div{padding:10px 0 4px}
ul{padding-left:20px;margin:6px 0}code{font-size:14px;background:#f0ece4;padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}a{color:var(--pop)}li{overflow-wrap:anywhere}
.num{display:flex;gap:36px;flex-wrap:wrap;margin:6px 0 12px}.num div b{display:block;font-size:28px;font-variant-numeric:tabular-nums}
@media(max-width:560px){main{padding:32px 18px 60px}td.v{white-space:normal}}
"""


def e(x):
    return html.escape(str(x if x is not None else ""))


def main():
    d = Path(sys.argv[1])
    f = json.loads((d / "findings.json").read_text(encoding="utf-8"))
    rv = json.loads((d / "review.json").read_text(encoding="utf-8")) if (d / "review.json").exists() else {}
    fine = rv.get("leave_out", [])
    left = [x for x in f["findings"] if any(fnmatch.fnmatch(x["id"], z["id"]) or fnmatch.fnmatch(x["check"], z["id"]) for z in fine)]
    f["findings"] = [x for x in f["findings"] if x not in left]
    said = rv.get("explain", {})
    for x in f["findings"]:
        better = said.get(x["id"]) or said.get(x["check"]) or {}
        x.update({k: better[k] for k in ("title", "what", "why", "fix") if better.get(k)})
        if better or any(fnmatch.fnmatch(x["id"], z) or x["check"] == z for z in rv.get("opened", [])):
            x["sure"] = True
    o = []
    name = rv.get("business") or f["site"].split("//")[-1]
    o.append("<h1>%s</h1><p class=soft>%s, checked %s%s</p>" % (e(rv.get("headline") or "How %s shows up in search" % name), e(name), e(f["date"]), ". Your goal: " + e(rv["goal"]) if rv.get("goal") else ""))
    ch = f.get("change")
    was = "It was %d %s." % (ch["score_before"], "earlier today" if ch["since"] == f["date"] else "on " + ch["since"]) if ch else "This is your starting point."
    if ch and ch.get("cleared") and f["score"] > ch["score_before"]:
        was += " Part of that is things we checked and found to be fine, not fixes."
    o.append("<div class=score><b>%d</b><div>out of 100 for the technical side.<br><span class=soft>%s This is how ready the site is, not where you rank.</span></div></div>" % (f["score"], e(was)))
    top = rv.get("top3") or []
    if not top:
        seen = set()
        for x in f["findings"]:
            if x["check"] not in seen and len(top) < 3:
                seen.add(x["check"])
                top.append({"title": x["title"], "why": x["what"] + " " + x["why"], "how": x["fix"]})
    if top:
        o.append("<h2>Do these %s first</h2><ol class=top>" % {1: "one", 2: "two", 3: "three"}.get(len(top), "")  if len(top) > 1 else "<h2>Do this first</h2><ol class=top>")
        for t in top:
            o.append("<li><h3>%s</h3><p>%s</p><p class=soft>%s</p></li>" % (e(t["title"]), e(t.get("why", "")), e(t.get("how", ""))))
        o.append("</ol>")
    if f.get("watch"):
        o.append("<h2>Slipping</h2><p class=soft>These got worse than they were. Find out why before anything else.</p><ul>%s</ul>" % "".join("<li>%s</li>" % e(w["say"]) for w in f["watch"]))
    if ch:
        o.append("<h2>Since %s</h2>" % ("earlier today" if ch["since"] == f["date"] else e(ch["since"])))
        new = [x for x in f["findings"] if x["status"] == "new"]
        o.append("<div class=num><div><b>%d</b>fixed</div><div><b>%d</b>new</div><div><b>%d</b>still open</div></div>" % (len(ch["fixed"]), len(new), len(ch["still"])))
        for label, items in (("Fixed", ch["fixed"]), ("New", new)):
            if items:
                o.append("<p><b>%s</b></p><ul>%s</ul>" % (label, "".join("<li>%s <span class=soft>%s</span></li>" % (e(x["title"]), e(x["what"])) for x in items[:12]) + ("<li>and %d more</li>" % (len(items) - 12) if len(items) > 12 else "")))
        if ch["not_looked_at"]:
            o.append("<p class=soft>%d from last time couldn't be looked at today, so they aren't counted as fixed.</p>" % len(ch["not_looked_at"]))
    o.append("<h2>The four questions</h2><table>")
    ans = rv.get("answers", {})
    for q, label in QS:
        v = ans.get(q, {})
        c = f["questions"][q]
        say = v.get("say") or ("%d of %d technical checks came back clean." % (c["passed"], c["checked"]) if c["checked"] else "This one needs a person to look. Ask Claude to finish the checkup.")
        o.append("<tr><td><b>%s</b></td><td class=v>%s</td><td>%s</td></tr>" % (label, e(WORD.get(v.get("verdict"), "")), e(say)))
    o.append("</table>")
    g = rv.get("google")
    if g:
        o.append("<h2>On Google</h2><div class=num>%s</div>" % "".join("<div><b>%s</b>%s</div>" % (e(x["value"]), e(x["label"])) for x in g.get("numbers", [])))
        o.append("<p>%s</p>" % e(g.get("say", "")))
        if g.get("close"):
            o.append("<table><tr><th>Almost there</th><th>Spot</th><th>Times seen</th></tr>%s</table>" % "".join("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (e(x["search"]), e(x["pos"]), e(x["imp"])) for x in g["close"][:8]))
    ai = rv.get("ai")
    if ai:
        o.append("<h2>In AI answers</h2>")
        for t in ai.get("tools", []):
            o.append("<p><b>%s:</b> you came up in %s of %s answers</p>" % (e(t["tool"]), e(t["came_up"]), e(t["asked"])))
        o.append("<p>%s</p>" % e(ai.get("say", "")))
        if ai.get("sources"):
            o.append("<p>Sites these answers leaned on: %s</p>" % e(", ".join(ai["sources"][:8])))
        o.append("<p class=soft><small>Answers change every time someone asks, so this is how often you came up, not a ranking.</small></p>")
    groups = {}
    for x in f["findings"]:
        groups.setdefault(x["check"], []).append(x)
    if groups:
        o.append("<h2>%s</h2>%s" % (("What the score is made of", "<p class=soft>Start with the three at the top. The rest can wait.</p>") if rv.get("top3") else ("Everything we found", "")))
        for items in groups.values():
            x = items[0]
            lv = x["level"]
            many = len(items) > 1
            o.append("<details><summary>%s <span>%s%s</span></summary><div>" % (e(x["title"]), LEVEL[lv], ", %d like this, likely one fix" % len(items) if many else ""))
            if many:
                o.append("<ul>%s</ul>" % "".join("<li>%s</li>" % e(y["what"]) for y in items[:15]) + ("<p class=soft>and %d more like this</p>" % (len(items) - 15) if len(items) > 15 else ""))
            else:
                o.append("<p>%s</p>" % e(x["what"]))
            o.append("<p><b>Why it matters:</b> %s</p><p><b>What to do:</b> %s</p>" % (e(x["why"]), e(x["fix"])))
            if not x["sure"]:
                o.append("<p class=soft>Look at this one yourself before changing it.</p>")
            if not many and x["urls"]:
                o.append("<ul>%s</ul>" % "".join("<li><a href=\"%s\">%s</a></li>" % (e(u), e(u.split("//")[-1])) for u in x["urls"][:10] if u.startswith("http")) + ("<p class=soft>and %d more</p>" % (x["count"] - 10) if x["count"] > 10 else ""))
            o.append("</div></details>")
    if left:
        o.append("<h2>Looked at, and fine</h2><ul>%s</ul>" % "".join("<li><b>%s:</b> %s</li>" % (e(next((x["title"] for x in left if fnmatch.fnmatch(x["id"], z["id"]) or fnmatch.fnmatch(x["check"], z["id"])), z["id"])), e(z.get("why", ""))) for z in fine if any(fnmatch.fnmatch(x["id"], z["id"]) or fnmatch.fnmatch(x["check"], z["id"]) for x in left)))
    good = [NICER.get(c["name"], c["name"]) for c in f["checks"] if c["credit"] == 1]
    if good:
        o.append("<h2>Already good</h2><p>%s.</p>" % e(". ".join(good)))
    rest = f["not_checked"] + rv.get("not_checked", [])
    if rest:
        o.append("<h2>Not checked this time</h2><ul>%s</ul>" % "".join("<li>%s</li>" % e(x) for x in rest))
    words = re.sub(r"<[^>]+>", " ", "\n".join(o))
    used = [(w, m) for w, rx, m in MEANS if re.search(rx, words, re.I)]
    if used:
        o.append("<h2>What the words mean</h2><ul>%s</ul>" % "".join("<li><b>%s:</b> %s</li>" % (e(w), e(m)) for w, m in used))
    (d / "report.html").write_text("<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content=\"width=device-width,initial-scale=1\"><title>Search checkup: %s</title><style>%s</style></head><body><main>%s</main></body></html>" % (e(name), CSS, "\n".join(o)), encoding="utf-8")
    print("SAVED %s" % (d / "report.html"))


if __name__ == "__main__":
    main()
