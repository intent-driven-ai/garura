#!/usr/bin/env python3
"""adr.py — the mechanical half of keeping decision records (ADRs).

Template: `standards/templates/adr.md` (context), one shape: a Markdown ADR, `<arch>/adr/NNN-<slug>.md`.
Judgment (what a decision really supersedes or changes, and the draft itself) belongs to the
`author-decision` skill and the command that calls it (`design-tech`). This script only counts,
parses, checks and writes the one field an accepted ADR may gain. No git, no network, no model.

    adr.py number   --dir <arch>/adr                       next free ADR number
    adr.py lint     --adr <NNN-x.md>                       check a record against the template
    adr.py index    --dir <arch>/adr [--out <arch>/adr/_index.md]   the ADR index (number, title, status, date)
    adr.py overlaps --adr <new> --dir <arch>/adr           older ADRs it may supersede or amend (candidates)
    adr.py pointer  --older <file> --newer <file> --kind amended|superseded [--what "<part>"]
    adr.py accept   --adr <file> --by "<person>" --date <date>   proposed -> accepted, on a person's word

Exit codes: 0 ok · 2 problems found (lint) or refused (pointer, accept) · 3 unreadable input.
"""
import argparse
import json
import os
import re
import sys

STATUSES = {"proposed", "accepted", "superseded", "rejected"}
LEVELS = {"framework", "product", "capability", "feature"}
BI_CHECKS = {"none", "kind", "instance"}
MD_HEADERS = ["Status", "Date", "Level", "Decided in", "Affects", "ICE impact", "Business intent check"]
MD_SECTIONS = ["Context", "Decision", "Consequences", "Alternatives Considered"]
ACCEPTER_SECTION = "For the Person Who Accepts This"   # optional (#920); each point has five parts
ACCEPTER_MD = ["What and where", "What is wrong, or worth knowing", "Why it matters",
               "What this decision does", "What you decide"]
TITLE = re.compile(r"^#\s+ADR\s+(\d{3})\s*[—:-]\s*(.+?)\s*$", re.MULTILINE)
HEADER = re.compile(r"^\*\*([A-Za-z][A-Za-z ]*):\*\*\s*(.*)$", re.MULTILINE)
NUMBER = re.compile(r"^(?:SUPERSEDED-)?(\d{3})-.+\.md$")
ADR_REF = re.compile(r"\bADR[ -]?0*(\d{1,3})\b")
STOP = set("the a an and or of to in on for is are be it this that with by as from at not no "
           "its their our we they all any each one new old command commands".split())


class Bad(Exception):
    """Unreadable input."""


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        raise Bad(f"cannot read {path}: {exc.__class__.__name__}") from exc


def parse_md(text):
    """Title, number, header fields (case-insensitive keys), and ordered H2 section names."""
    m = TITLE.search(text)
    head = text.split("\n## ", 1)[0]
    fields = {k.strip().lower(): v.strip() for k, v in HEADER.findall(head)}
    # "**Decided by:** x · **Decided in:** y" — split a combined line
    for k, v in list(fields.items()):
        for extra_k, extra_v in re.findall(r"\*\*([A-Za-z][A-Za-z ]*):\*\*\s*([^·]*)", v):
            fields[extra_k.strip().lower()] = extra_v.strip()
        fields[k] = v.split(" · **")[0].strip()
    sections = re.findall(r"^## (.+?)\s*$", text, re.MULTILINE)
    return {"number": m.group(1) if m else None, "title": m.group(2) if m else None,
            "fields": fields, "sections": [s.split("(")[0].strip() for s in sections]}


# ---- number / index ------------------------------------------------------------------------

def numbers(adr_dir):
    out = {}
    for name in sorted(os.listdir(adr_dir)):
        m = NUMBER.match(name)
        if m:
            out[int(m.group(1))] = name
    return out


def cmd_number(args):
    taken = numbers(args.dir)
    nxt = (max(taken) + 1) if taken else 1
    print(json.dumps({"next": f"{nxt:03d}", "taken": len(taken)}))
    return 0


POINTER = re.compile(r"\b(superseded|amended)\b|\[ADR (\d{3})\]\(", re.IGNORECASE)


def pointers(status):
    """The newer ADRs a Status line points to, by kind, in the order written: each forward
    pointer reads "superseded ... by [ADR NNN](...)" or "amended ... by [ADR NNN](...)", and an
    "and by [ADR NNN](...)" after one keeps its kind."""
    found, kind = {"superseded": [], "amended": []}, None
    for m in POINTER.finditer(status):
        if m.group(1):
            kind = m.group(1).lower()
        elif kind and m.group(2) not in found[kind]:
            found[kind].append(m.group(2))
    return found


def index_status(status, name):
    """The index's Status cell: the status, and the newer ADRs that supersede or amend it, so a
    reader of the index sees that an accepted ADR no longer holds in full (#1044)."""
    if name.startswith("SUPERSEDED-"):
        return "Superseded"
    if not status:
        return "(not recorded)"
    found = pointers(status)
    base = status.split(" — ")[0].split(" (")[0].strip()
    if base.lower().startswith("superseded by"):
        return "Superseded by " + ", ".join(found["superseded"]) if found["superseded"] else "Superseded"
    parts = [base]
    if found["superseded"]:
        parts.append("superseded in part by " + ", ".join(found["superseded"]))
    if found["amended"]:
        parts.append("amended in part by " + ", ".join(found["amended"]))
    return "; ".join(parts)


def cmd_index(args):
    rows = []
    for n, name in sorted(numbers(args.dir).items()):
        p = parse_md(read(os.path.join(args.dir, name)))
        status = index_status(p["fields"].get("status", ""), name)
        rows.append((f"{n:03d}", p["title"] or name, status, p["fields"].get("date", "").split(" ")[0], name))
    lines = ["# Architecture Decision Records", "",
             "Generated by `adr.py index` (#632) — do not edit by hand. Each ADR's own **Status:** line",
             "is the source of truth; ADRs written before the template (`standards/templates/adr.md`)",
             "may have no Status line.", "",
             "| ADR | Title | Status | Date |", "|-----|-------|--------|------|"]
    lines += [f"| [{n}]({name}) | {t} | {s} | {d} |" for n, t, s, d, name in rows]
    text = "\n".join(lines) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
    print(json.dumps({"adrs": len(rows), "out": args.out}))
    return 0


# ---- lint ----------------------------------------------------------------------------------

def lint_md(text):
    p = parse_md(text)
    problems = []
    if not p["number"]:
        problems.append("title line must read `# ADR NNN — <title>`")
    f = p["fields"]
    for h in MD_HEADERS:
        if not f.get(h.lower()):
            problems.append(f"missing header line **{h}:**")
    status = f.get("status", "").split(" ")[0].strip("—").lower()
    if f.get("status") and status not in STATUSES:
        problems.append(f"**Status:** must start with one of {sorted(STATUSES)}")
    level = f.get("level", "").split(" ")[0].lower()
    if f.get("level") and level not in LEVELS:
        problems.append(f"**Level:** must be one of {sorted(LEVELS)}")
    bi = f.get("business intent check", "").split(" ")[0].strip("—").lower()
    if f.get("business intent check") and bi not in BI_CHECKS:
        problems.append(f"**Business intent check:** must start with one of {sorted(BI_CHECKS)}")
    if status == "accepted" and not f.get("decided by"):
        problems.append("an accepted ADR names who accepted it (**Decided by:**)")
    order = [s for s in p["sections"] if s in MD_SECTIONS]
    for s in MD_SECTIONS:
        if s not in p["sections"]:
            problems.append(f"missing section ## {s}")
    if order != [s for s in MD_SECTIONS if s in order]:
        problems.append(f"sections out of order — expected {MD_SECTIONS}")
    for s in MD_SECTIONS:
        body = re.search(rf"^## {re.escape(s)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
        if body and not body.group(1).strip():
            problems.append(f"section ## {s} is empty")
    problems += lint_accepter_md(text)
    return problems


def lint_accepter_md(text):
    """The optional section for the person who accepts: each ### point carries its five parts."""
    body = re.search(rf"^## {re.escape(ACCEPTER_SECTION)}[^\n]*\n(.*?)(?=^## |\Z)", text,
                     re.MULTILINE | re.DOTALL)
    if not body:
        return []
    points = re.split(r"^### ", body.group(1), flags=re.MULTILINE)[1:]
    if not points:
        return [f"section ## {ACCEPTER_SECTION} has no ### point"]
    problems = []
    for pt in points:
        name = pt.split("\n", 1)[0].strip()
        for part in ACCEPTER_MD:
            m = re.search(rf"^- \*\*{re.escape(part)}:\*\*[ \t]*(\S.*)$", pt, re.MULTILINE)
            if not m:
                problems.append(f"point `{name}` has no **{part}:**")
    return problems


def cmd_lint(args):
    problems = lint_md(read(args.adr))
    print(json.dumps({"adr": args.adr, "valid": not problems, "problems": problems}, indent=2))
    return 0 if not problems else 2


# ---- overlaps ------------------------------------------------------------------------------

def terms(text):
    paths = set(re.findall(r"`([^`\s]+\.(?:md|yaml|yml|py))`", text))
    paths |= set(re.findall(r"`(/[a-z][a-z-]+)`", text))           # command names like `/design-tech`
    words = {w for w in re.findall(r"[a-z][a-z-]{3,}", text.lower()) if w not in STOP}
    return paths, words


def cmd_overlaps(args):
    new_text = read(args.adr)
    new = parse_md(new_text)
    named = {int(n) for n in ADR_REF.findall(new_text)} - ({int(new["number"])} if new["number"] else set())
    new_paths, new_words = terms(new_text)
    out = []
    for n, name in sorted(numbers(args.dir).items()):
        if new["number"] and n == int(new["number"]):
            continue
        old_text = read(os.path.join(args.dir, name))
        paths, words = terms(old_text)
        shared_paths = sorted(new_paths & paths)
        shared_words = new_words & words
        score = 5 * (n in named) + 2 * len(shared_paths) + len(shared_words) / 40
        if n in named or shared_paths:
            out.append({"adr": f"{n:03d}", "file": name, "named_in_new": n in named,
                        "shared_paths": shared_paths, "shared_terms": len(shared_words),
                        "score": round(score, 2)})
    out.sort(key=lambda r: -r["score"])
    print(json.dumps({"candidates": out[: args.top],
                      "note": "candidates only — the agent judges which are really superseded or amended"},
                     indent=2))
    return 0


# ---- pointer -------------------------------------------------------------------------------

def superseded_in_full_by(path):
    """Who already supersedes this record in full, or None — read-only, for pre-checks."""
    m = re.search(r"^\*\*Status:\*\*\s*Superseded by \[ADR (\d{3})\]", read(path), re.MULTILINE)
    return m.group(1) if m else None


def cmd_pointer(args):
    old_text, new_text = read(args.older), read(args.newer)
    new = parse_md(new_text)
    if not new["number"]:
        print(json.dumps({"refused": "the newer ADR has no `# ADR NNN — ...` title"}))
        return 2
    link = f"[ADR {new['number']}]({os.path.basename(args.newer)})"
    if link in old_text:
        print(json.dumps({"older": args.older, "unchanged": "already points to it"}))
        return 0
    what = f": {args.what}" if args.what and args.what != "full" else ""
    phrase = (f"superseded by {link}{what}" if args.kind == "superseded" else
              f"amended in part by {link}{what}")
    status = re.search(r"^\*\*Status:\*\*\s*(.*)$", old_text, re.MULTILINE)
    if status and args.kind == "superseded" and status.group(1).lower().startswith("superseded by"):
        print(json.dumps({"refused": f"already {status.group(1).strip()} — supersede that one instead"}))
        return 2
    if status:
        current = status.group(1).rstrip().rstrip(".")
        if args.kind == "superseded" and (args.what or "full") == "full":
            line = f"**Status:** Superseded by {link}"
        elif " — " in current:
            line = f"**Status:** {current}; and {phrase}"
        else:
            line = f"**Status:** {current} — {phrase}"
        new_old = old_text[:status.start()] + line + old_text[status.end():]
    else:  # an ADR from before the template: add the Status line under its title, nothing else
        title = re.search(r"^# .*$", old_text, re.MULTILINE)
        if not title:
            print(json.dumps({"refused": "the older ADR has no title line"}))
            return 2
        line = f"**Status:** (not recorded) — {phrase}"
        new_old = old_text[:title.end()] + "\n\n" + line + old_text[title.end():]
    with open(args.older, "w", encoding="utf-8") as fh:
        fh.write(new_old)
    print(json.dumps({"older": args.older, "status_line": line.strip()}))
    return 0


# ---- accept ---------------------------------------------------------------------------------

def cmd_accept(args):
    """Move a proposed record to accepted and name who accepted it. Nothing else changes."""
    if not args.by.strip():
        print(json.dumps({"refused": "only a person accepts an ADR — --by names them"}))
        return 2
    text = read(args.adr)
    f = parse_md(text)["fields"]
    if f.get("status", "").split(" ")[0].lower() != "proposed":
        print(json.dumps({"refused": f"status is `{f.get('status')}`, not Proposed"}))
        return 2
    by = args.by.strip()            # replacements are functions: a name with a backslash is text
    text = re.sub(r"^\*\*Status:\*\*.*$", lambda m: "**Status:** Accepted", text, count=1, flags=re.MULTILINE)
    text = re.sub(r"^\*\*Date:\*\*.*$", lambda m: f"**Date:** {args.date}", text, count=1, flags=re.MULTILINE)
    if re.search(r"^\*\*Decided by:\*\*", text, re.MULTILINE):
        text = re.sub(r"^\*\*Decided by:\*\*[^·\n]*", lambda m: f"**Decided by:** {by}, who accepted the proposal ", text, count=1,
                      flags=re.MULTILINE)
    else:
        text = re.sub(r"^(\*\*Level:\*\*.*)$", lambda m: f"{m.group(1)}\n**Decided by:** {by}, who accepted the proposal", text, count=1,
                      flags=re.MULTILINE)
    with open(args.adr, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(json.dumps({"adr": args.adr, "status": "accepted", "by": args.by.strip()}))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Mechanical checks for decision records (ADRs).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("number")
    s.add_argument("--dir", required=True)
    s = sub.add_parser("lint")
    s.add_argument("--adr", required=True)
    s = sub.add_parser("index")
    s.add_argument("--dir", required=True)
    s.add_argument("--out")
    s = sub.add_parser("overlaps")
    s.add_argument("--adr", required=True)
    s.add_argument("--dir", required=True)
    s.add_argument("--top", type=int, default=10)
    s = sub.add_parser("pointer")
    s.add_argument("--older", required=True)
    s.add_argument("--newer", required=True)
    s.add_argument("--kind", required=True, choices=["amended", "superseded"])
    s.add_argument("--what")
    s = sub.add_parser("accept")
    s.add_argument("--adr", required=True)
    s.add_argument("--by", required=True)
    s.add_argument("--date", required=True)
    args = ap.parse_args(argv)
    try:
        return {"number": cmd_number, "lint": cmd_lint, "index": cmd_index, "overlaps": cmd_overlaps,
                "pointer": cmd_pointer, "accept": cmd_accept}[args.cmd](args)
    except (Bad, OSError, UnicodeDecodeError, ValueError, TypeError, AttributeError, KeyError) as exc:
        print(json.dumps({"error": f"unreadable or wrong-shaped input: {exc.__class__.__name__}: {exc}"}))
        return 3


if __name__ == "__main__":
    sys.exit(main())
