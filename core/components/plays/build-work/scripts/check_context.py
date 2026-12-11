#!/usr/bin/env python3
"""
check_context.py — check the context collected for each story.

Each story's Context guidance is turned into context (context/<story-id>.md), one "### <part>"
section for each part of its Read line. Every part must say where it came from, so nothing in it
is a guess: exactly one "Source: <tier>:<path>:<start>-<end>" line (tier is short-term, garura,
phoenix or project), or "Source: memory update <mu-id> (approved)", or, when no tier answers, the
line "Open: no tier answers; memory update <mu-id> raised" and no other text (no default). No part
may hold or point to what the story's "Never read" line names, an ICE page, the evals folder, the
hidden file or an eval file.

    python3 check_context.py --context-dir <W>/context/ --parts <W>/parts/builder/
                             --out <W>/context-check.json [--tree <W>/tree.json]

With --tree, every story in the tree must also have its context file.
Exit: 0 ok; 1 a check failed; 2 bad input.
"""

import argparse
import os
import re
import sys

import build_work_common as c

SCRIPT = "check_context.py"
SOURCE_TIER = re.compile(r"^Source:\s*(short-term|garura|phoenix|project):(\S+?):(\d+)-(\d+)\s*$")
SOURCE_UPDATE = re.compile(r"^Source:\s*memory update\s+(\S+)\s+\(approved\)\s*$")
OPEN = re.compile(r"^Open:\s*no tier answers;\s*memory update\s+(\S+)\s+raised\s*$")


def never_read_items(builder_text):
    sections = c.split_sections(builder_text)
    line = c.guidance_line(c.section_text(sections, "context guidance"), "Never read")
    if not line:
        return []
    items = [x.strip().strip(".").strip() for x in re.split(r"[;,]", line)]
    return [x for x in items if x and x.lower() not in ("none", "nothing", "-", "n/a")]


def parts_of(text):
    """Each '### <part>' section as (name, lines after the heading)."""
    out, cur = [], None
    for line in text.splitlines():
        m = re.match(r"^###\s+(.*?)\s*$", line)
        if m:
            cur = (m.group(1), [])
            out.append(cur)
        elif re.match(r"^#{1,2}\s", line):
            cur = None
        elif cur is not None:
            cur[1].append(line)
    return out


def check(args):
    if not os.path.isdir(args.context_dir):
        raise c.BadInput(f"the context folder {args.context_dir} does not exist")
    if not os.path.isdir(args.parts):
        raise c.BadInput(f"the builder parts folder {args.parts} does not exist")
    problems, checked = [], []
    files = sorted(f for f in os.listdir(args.context_dir) if f.endswith(".md"))
    for name in files:
        sid = name[:-3]
        text = c.read_text(os.path.join(args.context_dir, name))
        part_path = os.path.join(args.parts, name)
        if not os.path.isfile(part_path):
            problems.append(f"The context for #{sid} has no builder part to come from.")
            never = []
        else:
            never = never_read_items(c.read_text(part_path))
        sections = parts_of(text)
        if not sections:
            problems.append(f"The context for #{sid} has no '### <part>' section.")
        for part, lines in sections:
            body = [ln for ln in lines if ln.strip()]
            sources = [ln for ln in body if ln.strip().startswith("Source:")]
            opens = [ln for ln in body if ln.strip().startswith("Open:")]
            where = f"#{sid}, part '{part}'"
            if len(sources) + len(opens) != 1:
                problems.append(f"{where} has {len(sources) + len(opens)} Source or Open lines; "
                                f"it needs exactly one.")
            for ln in sources:
                s = ln.strip()
                if not (SOURCE_TIER.match(s) or SOURCE_UPDATE.match(s)):
                    problems.append(f"{where} has a Source line in the wrong shape: {s}")
            for ln in opens:
                if not OPEN.match(ln.strip()):
                    problems.append(f"{where} has an Open line in the wrong shape: {ln.strip()}")
            if opens and len(body) > 1:
                problems.append(f"{where} is open but holds other text; an open part holds no "
                                f"default and no guess.")
            whole = "\n".join([part] + lines)
            for what in c.forbidden_names(whole):
                problems.append(f"{where} names {what}.")
            low = whole.lower()
            for item in never:
                if item.lower() in low:
                    problems.append(f"{where} holds '{item}', which the Never read line names.")
        checked.append(sid)
    if args.tree:
        tree = c.read_json(args.tree, "tree file")
        for it in tree.get("items") or []:
            if it.get("kind") == "story" and str(it.get("id")) not in checked:
                problems.append(f"Story #{it.get('id')} has no context file.")
    return {"checked": checked, "problems": problems}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check each story's collected context.")
    ap.add_argument("--context-dir", required=True)
    ap.add_argument("--parts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tree", default=None)
    args = ap.parse_args(argv)
    try:
        report = check(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
