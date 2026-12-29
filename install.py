#!/usr/bin/env python3
"""Copies the SEO skills into the project you're in.

    python3 path/to/install.py            into the folder you're in
    python3 path/to/install.py --to DIR   into another folder

It only adds files to .claude/skills. Nothing is downloaded and nothing else changes.
If you already have an older copy of a skill, that copy is moved to .claude/old-seo-skills first.
"""
import argparse
import filecmp
import shutil
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent / "skills"


def files(d):
    return sorted(p.relative_to(d) for p in d.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store")


def same(a, b):
    return files(a) == files(b) and all(filecmp.cmp(a / f, b / f, shallow=False) for f in files(a))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--to", default=".")
    to = Path(ap.parse_args().to).expanduser().resolve()
    if sys.version_info < (3, 8):
        sys.exit("NEEDS A NEWER PYTHON: this one is %d.%d. Get 3.8 or newer from https://www.python.org/downloads/" % sys.version_info[:2])
    skills = sorted(p for p in HERE.glob("seo-*") if (p / "SKILL.md").exists()) if HERE.exists() else []
    if not skills:
        sys.exit("NO SKILLS FOUND next to install.py. Unzip the whole download and run it from there.")
    if not to.is_dir():
        sys.exit("NO SUCH FOLDER: %s" % to)
    if to == Path.home().resolve() or to == Path(to.anchor):
        sys.exit("PICK A FOLDER FIRST: make one for your business, like 'my-website', open it in Claude, and run this there.")
    home = to / ".claude" / "skills"
    home.mkdir(parents=True, exist_ok=True)
    old = to / ".claude" / "old-seo-skills" / datetime.now().strftime("%Y-%m-%d-%H%M%S")
    for s in skills:
        spot = home / s.name
        note = "added"
        if spot.exists():
            if same(s, spot):
                print("  %s: already up to date" % s.name)
                continue
            old.mkdir(parents=True, exist_ok=True)
            shutil.move(str(spot), str(old / s.name))
            note = "updated, your old copy is in %s" % old.relative_to(to).as_posix()
        shutil.copytree(s, spot, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
        print("  %s: %s" % (s.name, note))
    print("READY in %s" % to)
    print("NEXT: open .claude/skills/seo-prep/SKILL.md and follow it. No restart needed.")


if __name__ == "__main__":
    main()
