#!/usr/bin/env python3
"""Append entries to CHANGELOG.md in Keep a Changelog style, and prove nothing old was rewritten (S5).

Usage:
    python3 changelog.py add    --file CHANGELOG.md --entries entries.json [--dry-run]
    python3 changelog.py add    --file CHANGELOG.md --section Fixed --text "..." [--ref "#42"]
    python3 changelog.py verify --file CHANGELOG.md [--base HEAD] [--repo .]

entries.json is a list of {"section": "Added"|"Changed"|"Deprecated"|"Removed"|"Fixed"|"Security",
"text": "<one line a user of the product understands>", "ref": "#42"}, or learn-work's lessons.json,
whose changelog lessons are taken.

add      puts each entry as "- <text> (<ref>)" under its section of "## [Unreleased]". A missing
         file is started with the Keep a Changelog header; a missing [Unreleased] section goes
         above the first released version; a missing section is added in the standard order
         (Added, Changed, Deprecated, Removed, Fixed, Security). An entry whose text is already
         under [Unreleased] is skipped and named. Before writing, the new text is compared with the
         old: every old line must still be there, unchanged and in order, with lines only added.
         Anything else writes nothing and exits 1.
verify   the same comparison against the file as git holds it at --base (HEAD by default), so a
         run can prove at its end that it appended and rewrote nothing.

Prints one line of JSON. Exit 0 ok, 1 refused, 2 bad input. Python 3, standard library only.
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import sys

SECTIONS = ("Added", "Changed", "Deprecated", "Removed", "Fixed", "Security")
HEADER = ["# Changelog", "",
          "All notable changes to this project are written down in this file.", "",
          "The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).", ""]
UNRELEASED = re.compile(r"^## \[Unreleased\]", re.I)
VERSION = re.compile(r"^## ")
SUB = re.compile(r"^### (\w+)")


class Refused(Exception):
    pass


def only_added(old, new):
    """True when `new` holds every line of `old`, unchanged and in order, plus added lines only."""
    ops = difflib.SequenceMatcher(a=old, b=new, autojunk=False).get_opcodes()
    return all(tag in ("equal", "insert") for tag, *_ in ops)


def entry_line(e):
    text = " ".join(str(e.get("text", "")).split())
    if not text:
        raise Refused("an entry has no text")
    if e.get("section") not in SECTIONS:
        raise Refused("section %r is not one of %s" % (e.get("section"), ", ".join(SECTIONS)))
    ref = str(e.get("ref") or "").strip()
    return "- %s%s" % (text, " (%s)" % ref if ref and ref not in text else "")


def core(line):
    """An entry's words, without the bullet and a trailing (ref), for spotting a repeat."""
    text = line.strip()[2:].strip()
    text = re.sub(r"\s*\([^()]*\)$", "", text)
    return " ".join(text.lower().split())


def unreleased_bounds(lines):
    start = next((i for i, l in enumerate(lines) if UNRELEASED.match(l)), None)
    if start is None:
        return None, None
    end = next((i for i in range(start + 1, len(lines)) if VERSION.match(lines[i])), len(lines))
    return start, end


def add(old_text, entries):
    """The new text and what happened to each entry. Raises Refused; never loses a line."""
    lines = old_text.splitlines() if old_text is not None else list(HEADER)
    start, end = unreleased_bounds(lines)
    if start is None:
        first = next((i for i, l in enumerate(lines) if VERSION.match(l)), len(lines))
        block = ["## [Unreleased]", ""]
        lines[first:first] = block
        start, end = unreleased_bounds(lines)
    added, skipped = [], []
    for e in entries:
        line = entry_line(e)
        start, end = unreleased_bounds(lines)
        if any(core(l) == core(line) for l in lines[start:end] if l.strip().startswith("- ")):
            skipped.append(line)
            continue
        subs = {SUB.match(lines[i]).group(1): i for i in range(start, end) if SUB.match(lines[i])}
        if e["section"] in subs:
            i = subs[e["section"]] + 1
            while i < end and not SUB.match(lines[i]) and not VERSION.match(lines[i]):
                i += 1
            while i > subs[e["section"]] + 1 and not lines[i - 1].strip():
                i -= 1
            lines[i:i] = [line]
        else:
            later = [subs[s] for s in SECTIONS[SECTIONS.index(e["section"]) + 1:] if s in subs]
            at = min(later) if later else end
            block = ["### %s" % e["section"], line, ""]
            if at > 0 and lines[at - 1].strip():
                block = [""] + block
            lines[at:at] = block
        added.append(line)
    new_text = "\n".join(lines).rstrip("\n") + "\n"
    if old_text is not None and not only_added(old_text.splitlines(), new_text.splitlines()):
        raise Refused("the new changelog would change or remove an existing line; nothing was written")
    return new_text, added, skipped


def load_entries(a):
    if a.entries:
        with open(a.entries, encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, list):
            return data
        if "lessons" in data:
            return [l["changelog"] for l in data["lessons"] if l.get("goes_to") == "changelog"]
        return data.get("entries", [])
    if not a.section or not a.text:
        raise Refused("give --entries, or --section and --text")
    return [{"section": a.section, "text": a.text, "ref": a.ref}]


def cmd_add(a):
    entries = load_entries(a)
    old, end = None, "\n"
    if os.path.isfile(a.file):
        with open(a.file, encoding="utf-8", newline="") as fh:
            old = fh.read()
        end = "\r\n" if "\r\n" in old else "\n"  # the file keeps the line endings it has
        old = old.replace("\r\n", "\n")
    new, added, skipped = add(old, entries)
    if not a.dry_run and added:
        with open(a.file, "w", encoding="utf-8", newline="") as fh:
            fh.write(new.replace("\n", end))
    return {"ok": True, "file": a.file, "created": old is None and bool(added), "added": added,
            "skipped_as_present": skipped, "written": bool(added) and not a.dry_run}


def cmd_verify(a):
    rel = os.path.relpath(os.path.abspath(a.file), os.path.abspath(a.repo))
    done = subprocess.run(["git", "-C", a.repo, "show", "%s:%s" % (a.base, rel)], capture_output=True, text=True)
    if not os.path.isfile(a.file):
        return {"ok": done.returncode != 0, "plain": "no changelog here" if done.returncode != 0 else
                "the changelog was deleted"}
    if done.returncode != 0:
        return {"ok": True, "plain": "the changelog is new in this run"}
    with open(a.file, encoding="utf-8") as fh:
        now = fh.read()
    ok = only_added(done.stdout.splitlines(), now.splitlines())
    return {"ok": ok, "plain": "only lines were added" if ok else
            "an existing line of the changelog was changed or removed since %s" % a.base}


def main(argv):
    p = argparse.ArgumentParser(description="Append to CHANGELOG.md, never rewrite it.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("add")
    s.add_argument("--file", default="CHANGELOG.md")
    s.add_argument("--entries")
    s.add_argument("--section", choices=SECTIONS)
    s.add_argument("--text")
    s.add_argument("--ref")
    s.add_argument("--dry-run", action="store_true")
    v = sub.add_parser("verify")
    v.add_argument("--file", default="CHANGELOG.md")
    v.add_argument("--base", default="HEAD")
    v.add_argument("--repo", default=".")
    a = p.parse_args(argv)
    try:
        result = cmd_add(a) if a.cmd == "add" else cmd_verify(a)
    except Refused as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 1
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
