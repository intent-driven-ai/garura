#!/usr/bin/env python3
"""
check_design.py — check the design before the technical lead sees it.

Every story, chore and spike in the gathered tree must be designed before any test or code, and
the design must cover nothing from outside the tree. Each item's section ("## <id> — <title>")
needs: "### Technical" with at least one diagram in the project's design style (a fenced
```mermaid block when the style is Mermaid); "### Surface", or the line "No surface: <reason>";
and "### Choices", where every bullet names its source ("source:"). A "### Sample code" section
is allowed only when the sample-code setting is on. The design is not a test: it may not hold an
Expectations section, a Gherkin line (one that starts, after optional spaces or a list mark, with
"Given ", "When ", "Then ", "And ", "Scenario:" or "Feature:"; the words inside an ordinary
sentence are fine) or a code fence named test, and may not name the evals folder, the hidden file
or an ICE page.

    python3 check_design.py --design <W>/design.md --tree <W>/tree.json
                            --config .garura/core/config.yaml --out <W>/design-check.json

Settings read: build-work.design-style (default mermaid), build-work.sample-code (default off).
Exit: 0 ok; 1 a check failed; 2 bad input.
"""

import argparse
import re
import sys

import build_work_common as c

SCRIPT = "check_design.py"
DESIGNED = ("story", "chore", "spike")
ITEM_HEAD = re.compile(r"^##\s+#?(\d+)\s*(?:—|–|-|:)\s*(.*?)\s*$")
SUB_HEAD = re.compile(r"^###\s+(.*?)\s*$")
FENCE = re.compile(r"^\s*```+\s*([^\s`]*)(.*)$")


def sections(text):
    """{item id: {sub-section name (lower): [lines]}} and the ids in order."""
    items, order, cur_item, cur_sub = {}, [], None, None
    for line in text.splitlines():
        m = ITEM_HEAD.match(line)
        if m:
            cur_item = m.group(1)
            order.append(cur_item)
            items.setdefault(cur_item, {})
            cur_sub = None
            continue
        if re.match(r"^#{1,2}\s", line):
            cur_item = cur_sub = None
            continue
        s = SUB_HEAD.match(line)
        if s and cur_item is not None:
            cur_sub = s.group(1).strip().lower()
            items[cur_item].setdefault(cur_sub, [])
            continue
        if cur_item is not None and cur_sub is not None:
            items[cur_item][cur_sub].append(line)
    return items, order


def check(args):
    text = c.read_text(args.design, "design")
    tree = c.read_json(args.tree, "tree file")
    cfg = c.load_config(args.config)
    style = str(c.cfg_get(cfg, "build-work", "design-style", default="mermaid") or "mermaid")
    style = (style.strip().split() or ["mermaid"])[0].lower()
    sample_on = c.is_on(c.cfg_get(cfg, "build-work", "sample-code"), default=False)

    problems = []
    items, order = sections(text)
    tree_ids = {str(i.get("id")) for i in tree.get("items") or []}
    designed = [str(i.get("id")) for i in tree.get("items") or []
                if (i.get("kind") or "").lower() in DESIGNED and i.get("status") != "Dropped"]
    for nid in designed:
        if nid not in items:
            problems.append(f"#{nid} is a story, chore or spike in the tree but has no design section.")
    for nid in order:
        if nid not in tree_ids:
            problems.append(f"The design has a section for #{nid}, which is not in the tree.")
    if len(set(order)) != len(order):
        problems.append("The design has more than one section for the same item.")

    for nid, subs in items.items():
        tech = subs.get("technical")
        if tech is None:
            problems.append(f"#{nid} has no Technical part.")
        else:
            langs = [FENCE.match(ln).group(1).lower() for ln in tech if FENCE.match(ln)]
            if style not in langs:
                problems.append(f"The Technical part of #{nid} has no ```{style} diagram.")
        surface = subs.get("surface")
        whole_item = "\n".join(ln for lines in subs.values() for ln in lines)
        no_surface = re.search(r"^\s*No surface:\s*\S", whole_item, re.M)
        if not no_surface and (surface is None or not any(ln.strip() for ln in surface)):
            problems.append(f"#{nid} has no Surface part and no 'No surface: <reason>' line.")
        choices = subs.get("choices")
        if choices is None:
            problems.append(f"#{nid} has no Choices part.")
        else:
            for b in c.bullets("\n".join(choices)):
                if not re.search(r"\bsource:\s*\S", b, re.I):
                    problems.append(f"A choice of #{nid} names no source: {b}")
        if "sample code" in subs and not sample_on:
            problems.append(f"#{nid} has sample code, but the sample-code setting is off.")

    if c.has_section(text, "expectations"):
        problems.append("The design holds an Expectations section.")
    for ln in c.gherkin_lines(text):
        problems.append(f"The design holds a Gherkin line: {ln.strip()}")
    for ln in text.splitlines():
        m = FENCE.match(ln)
        if m and re.search(r"\btests?\b", (m.group(1) + m.group(2)).lower()):
            problems.append("The design holds a code fence named test.")
            break
    for what in c.forbidden_names(text):
        problems.append(f"The design names {what}.")
    return {"designed": designed, "sections": order, "style": style, "sample_code": sample_on,
            "problems": problems}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the design of every story, chore and spike.")
    ap.add_argument("--design", required=True)
    ap.add_argument("--tree", required=True)
    ap.add_argument("--config", default=".garura/core/config.yaml")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        report = check(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
