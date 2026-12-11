#!/usr/bin/env python3
"""
find_item.py — find the plan item a technical lead named by its ID.

A /build-work run starts from one item of a plan, at any level (an epic, a Feature issue, a story,
a chore, a bug or a spike). This script looks for that ID in the plan files only, through the plan
tool's loader, and never by a title or a guess. When no plan file holds the ID, the run stops with
a plain message and makes nothing.

    python3 find_item.py --plans-dir <plans_base> --id <ID> --out <W>/item.json
                         [--plan-tool .garura/core/tools/plan/plan.py] [--template <plan-view.md>]

Writes {id, found, plan_id, plan_file, kind, title, status, error}.
Exit: 0 found; 1 no plan holds the ID (or more than one plan holds it); 2 bad input (the plan
tool is not installed, a plan file cannot be read).
"""

import argparse
import sys

import build_work_common as c

SCRIPT = "find_item.py"


def find(args):
    tool, plans = c.load_plans(args.plan_tool, args.plans_dir, args.template)
    item_id = str(args.id).lstrip("#")
    hits = c.find_nodes(tool, plans, item_id)
    hit, error = c.pick_node(hits)
    if hit is None:
        return {"id": item_id, "found": False, "plan_id": None, "plan_file": None, "kind": None,
                "title": None, "status": None,
                "error": error or f"no plan holds #{item_id}"}
    plan, node, _parent = hit
    return {"id": item_id, "found": True, "plan_id": str(plan.get("id")),
            "plan_file": c.plan_file_of(args.plans_dir, plan.get("id")),
            "kind": node.get("kind"), "title": node.get("title"), "status": node.get("status"),
            "error": None}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Find the named plan item in the plan files.")
    ap.add_argument("--plans-dir", required=True)
    ap.add_argument("--id", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--plan-tool", default=c.DEFAULT_PLAN_TOOL)
    ap.add_argument("--template", default=None)
    args = ap.parse_args(argv)
    try:
        item = find(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    c.write_json(args.out, item)
    print(c.json.dumps({"script": SCRIPT, "found": item["found"], "id": item["id"],
                        "plan_id": item["plan_id"], "error": item["error"]}))
    return 0 if item["found"] else 1


if __name__ == "__main__":
    sys.exit(main())
