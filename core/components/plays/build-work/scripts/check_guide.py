#!/usr/bin/env python3
"""
check_guide.py — check the slice's usage guide after the build.

The builder adds the built work to the slice's one usage guide, so a person (or the eval) can
find and use it. The guide must sit at <plans_base><home plan>/guides/<slug>.md for the slice in
slice.json (never in an evals folder), be kept once (no other guide file under the plans folder
has the same name or the same title), and hold a "Surface:" line, a "How to reach it:" line, and
a "## <id>" section with at least one step for each built story in the tree (Dropped stories are
not built). It may not hold a test result or an expected result: no "expected result" phrase, no
pass/fail count, and no Gherkin line (one that starts, after optional spaces or a list mark, with
"Given ", "When ", "Then ", "And ", "Scenario:" or "Feature:").

    python3 check_guide.py --guide <guide path> --tree <W>/tree.json --slice <W>/slice.json
                           --plans-dir <plans_base> --out <W>/guide-check.json

Exit: 0 ok; 1 a check failed; 2 bad input.
"""

import argparse
import glob
import os
import re
import sys

import build_work_common as c

SCRIPT = "check_guide.py"
STEP = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\S")
COUNT = re.compile(r"\b\d+\s+(?:tests?\s+)?(?:passed|failed|passing|failing|passes|fails)\b"
                   r"|\b\d+\s*/\s*\d+\s+(?:tests?|passed|passing)\b", re.I)


def norm(p):
    return os.path.normpath(os.path.abspath(p)).replace(os.sep, "/")


def sections(text):
    out, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^##\s+#?(\d+)\b", line)
        if m:
            cur = m.group(1)
            out.setdefault(cur, [])
        elif re.match(r"^#{1,2}\s", line):
            cur = None
        elif cur is not None:
            out[cur].append(line)
    return out


def check(args):
    tree = c.read_json(args.tree, "tree file")
    slices = c.read_json(args.slice, "slice file").get("slices") or []
    problems = []
    guide = norm(args.guide)
    plans = norm(args.plans_dir)
    if "/evals/" in guide + "/" or re.search(r"/evals$", os.path.dirname(guide)):
        problems.append(f"The guide {args.guide} is in an evals folder.")
    if not slices:
        problems.append("slice.json names no slice, so the guide's place is not known.")
    wanted = [norm(os.path.join(args.plans_dir, str(s.get("home_plan")), "guides",
                                f"{s.get('slug')}.md")) for s in slices]
    if wanted and guide not in wanted:
        problems.append(f"The guide is at {args.guide}, not at the slice's place "
                        f"({' or '.join(os.path.relpath(w) for w in wanted)}).")
    if not guide.startswith(plans + "/"):
        problems.append(f"The guide is not under the plans folder {args.plans_dir}.")
    if not os.path.isfile(args.guide):
        problems.append(f"There is no guide at {args.guide}.")
        return {"guide": args.guide, "problems": problems}
    text = c.read_text(args.guide, "guide")

    title = next((ln[2:].strip() for ln in text.splitlines() if ln.startswith("# ")), None)
    for other in glob.glob(os.path.join(args.plans_dir, "**", "*.md"), recursive=True):
        if norm(other) == guide or "/evals/" in norm(other):
            continue
        if os.path.basename(other) == os.path.basename(guide) and "/guides/" in norm(other):
            problems.append(f"The guide is kept twice: {other} has the same name.")
            continue
        if "/guides/" in norm(other) and title:
            first = next((ln for ln in c.read_text(other).splitlines() if ln.startswith("# ")), "")
            if first[2:].strip() == title:
                problems.append(f"The guide is kept twice: {other} has the same title.")
    if not title:
        problems.append("The guide has no '# <slice title>' line.")
    if not re.search(r"^\s*Surface:\s*\S", text, re.M):
        problems.append("The guide has no 'Surface: <kind>' line.")
    if not re.search(r"^\s*How to reach it:\s*\S", text, re.M):
        problems.append("The guide has no 'How to reach it:' line.")

    secs = sections(text)
    built = [str(i.get("id")) for i in tree.get("items") or []
             if (i.get("kind") or "").lower() == "story" and i.get("status") != "Dropped"]
    for sid in built:
        if sid not in secs:
            problems.append(f"Built story #{sid} has no '## {sid}' section in the guide.")
        elif not any(STEP.match(ln) for ln in secs[sid]):
            problems.append(f"The guide's section for #{sid} has no step.")
    for ln in text.splitlines():
        if re.search(r"\bexpected results?\b", ln, re.I):
            problems.append(f"The guide holds an expected result: {ln.strip()}")
        if COUNT.search(ln):
            problems.append(f"The guide holds a pass/fail count: {ln.strip()}")
    for ln in c.gherkin_lines(text):
        problems.append(f"The guide holds a Gherkin line: {ln.strip()}")
    return {"guide": args.guide, "built_stories": built, "problems": problems}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the slice's usage guide.")
    ap.add_argument("--guide", required=True)
    ap.add_argument("--tree", required=True)
    ap.add_argument("--slice", required=True)
    ap.add_argument("--plans-dir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        report = check(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
