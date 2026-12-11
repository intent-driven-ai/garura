#!/usr/bin/env python3
"""
check_tree.py — check the gathered tree against the plan file, and the builder's parts.

The gathered tree must be exactly the plan file's tree under the named item: nothing missing and
nothing from outside it. The plan file is read again here, on its own, so a wrong gather cannot
pass its own check. Every item must have its builder part, and no builder part may hold an
Expectations section or name the evals folder, the hidden file (failure-and-recovery), an ICE page
(ice.md) or an eval file (eval.<...>.feature.md), because the builder must never see what the
tests or the evals check.

    python3 check_tree.py --tree <W>/tree.json --plans-dir <plans_base> --parts <W>/parts/
                          --out <W>/tree-check.json [--plan-tool <plan.py>] [--template <plan-view.md>]

Exit: 0 ok; 1 a check failed; 2 bad input.
"""

import argparse
import os
import sys

import build_work_common as c

SCRIPT = "check_tree.py"


def check(args):
    tree = c.read_json(args.tree, "tree file")
    root, plan_id = str(tree.get("root")), str(tree.get("plan_id"))
    tool, plans = c.load_plans(args.plan_tool, args.plans_dir, args.template)
    problems = []
    plan = next((p for p in plans if str(p.get("id")) == plan_id), None)
    expected = []
    if plan is None:
        problems.append(f"No plan file holds plan {plan_id}.")
    else:
        hit, error = c.pick_node(c.find_nodes(tool, [plan], root))
        if hit is None:
            problems.append(error or f"Plan {plan_id} does not hold #{root}.")
        else:
            expected = [str(n.get("issue")) for n, _ in c.subtree(hit[1], hit[2])]
    got = [str(i.get("id")) for i in tree.get("items") or []]
    for missing in [i for i in expected if i not in got]:
        problems.append(f"#{missing} is under #{root} in the plan file but is not in the gathered tree.")
    if expected:
        for extra in [i for i in got if i not in expected]:
            problems.append(f"#{extra} is in the gathered tree but is not under #{root} in the plan file.")
    if len(set(got)) != len(got):
        problems.append("The gathered tree names an item more than once.")

    builder_dir = os.path.join(args.parts, "builder")
    for nid in got:
        path = os.path.join(builder_dir, f"{nid}.md")
        if not os.path.isfile(path):
            problems.append(f"#{nid} has no builder part ({path}).")
            continue
        text = c.read_text(path)
        if c.has_section(text, "expectations"):
            problems.append(f"The builder part of #{nid} holds an Expectations section.")
        for what in c.forbidden_names(text):
            problems.append(f"The builder part of #{nid} names {what}.")
    return {"root": root, "plan_id": plan_id, "expected": expected, "gathered": got,
            "problems": problems}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the gathered tree and the builder's parts.")
    ap.add_argument("--tree", required=True)
    ap.add_argument("--plans-dir", required=True)
    ap.add_argument("--parts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--plan-tool", default=c.DEFAULT_PLAN_TOOL)
    ap.add_argument("--template", default=None)
    args = ap.parse_args(argv)
    try:
        report = check(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
