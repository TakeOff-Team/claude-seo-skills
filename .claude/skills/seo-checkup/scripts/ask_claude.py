#!/usr/bin/env python3
"""Asks Claude buyer questions in a clean session that knows nothing about this project, then counts
how often the business comes up.

    python3 ask_claude.py questions.txt --name "Acme Roofing" --site acmeroofing.com --out ai/claude.json
    python3 ask_claude.py --count answers.txt --name "Acme Roofing" --site acmeroofing.com --tool ChatGPT --out ai/chatgpt.json

--count reads answers pasted from another tool, separated by lines that start with "Q:".
"""
import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

for _out in (sys.stdout, sys.stderr):  # Windows can stop on characters it doesn't know
    if hasattr(_out, "reconfigure"):
        _out.reconfigure(encoding="utf-8", errors="replace")

ASK = "Search the web, then answer the way you'd answer any customer. Name specific businesses or products, and finish with the web pages you used.\n\nQuestion: %s"


def ask(q):
    with tempfile.TemporaryDirectory() as d:
        try:
            r = subprocess.run([shutil.which("claude"), "-p", "--safe-mode", "--no-session-persistence", "--allowedTools", "WebSearch"], input=ASK % q, capture_output=True, text=True, timeout=150, cwd=d, encoding="utf-8", errors="replace")
        except subprocess.TimeoutExpired:
            return {"q": q, "error": "took too long"}
    out = (r.stdout or "").strip()
    if r.returncode or not out:
        return {"q": q, "error": ((r.stderr or "") + out)[:200] or "no answer"}
    return {"q": q, "a": out}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("questions", nargs="?")
    ap.add_argument("--count")
    ap.add_argument("--name", required=True, help="business name; add nicknames with commas")
    ap.add_argument("--site", required=True)
    ap.add_argument("--tool", default="Claude")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.count:
        parts = re.split(r"(?mi)^\s*(?:\*\*)?Q\d*\s*[:.]\s*", Path(a.count).read_text(encoding="utf-8"))[1:]
        got = [{"q": p.strip().split("\n", 1)[0].strip(" *"), "a": p.strip().split("\n", 1)[1] if "\n" in p.strip() else ""} for p in parts]
    else:
        qs = [re.sub(r"^\s*(\d+[.)]|[-*])\s*", "", l).strip() for l in Path(a.questions).read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
        if not shutil.which("claude"):
            sys.exit("NO CLEAN CLAUDE HERE. Use the paste-in route in SKILL.md instead.")
        first = ask(qs[0])
        if "error" in first and re.search(r"auth|log ?in|401|credential|expired", first["error"], re.I):
            sys.exit("NO CLEAN CLAUDE HERE (the command-line version isn't signed in). Use the paste-in route in SKILL.md instead.")
        with ThreadPoolExecutor(max_workers=4) as pool:
            got = [first] + list(pool.map(ask, qs[1:]))
    names = [n.strip() for n in a.name.split(",") if n.strip()]
    dom = re.sub(r"^(https?://)?(www\.)?", "", a.site.lower()).split("/")[0]
    for g in got:
        t = g.get("a", "")
        g["named"] = any(re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", t.replace(dom, " "), re.I) for n in names)
        g["linked"] = dom in t.lower()
        g["sites"] = sorted({re.sub(r"^www\.", "", m.lower()) for m in re.findall(r"https?://([^/\s)\]>\"']+)", t)})
    ok = [g for g in got if g.get("a")]
    tally = {}
    for g in ok:
        for d in g["sites"]:
            tally[d] = tally.get(d, 0) + 1
    data = {"tool": a.tool, "date": dt.date.today().isoformat(), "asked": len(ok), "came_up": sum(g["named"] or g["linked"] for g in ok), "linked": sum(g["linked"] for g in ok), "sources": sorted(tally.items(), key=lambda x: -x[1])[:25], "answers": got}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    print("SAVED %s" % a.out)
    print("%s: came up in %d of %d answers, linked in %d" % (a.tool, data["came_up"], data["asked"], data["linked"]))
    for g in got:
        print("  %s  %s" % ("YES" if g.get("named") or g.get("linked") else "no answer" if not g.get("a") else "no ", g["q"][:90]))
    print("Sites it used most: " + ", ".join("%s (%d)" % x for x in data["sources"][:10]))


if __name__ == "__main__":
    main()
