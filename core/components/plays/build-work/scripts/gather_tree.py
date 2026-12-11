#!/usr/bin/env python3
"""
gather_tree.py — gather the named item and everything under it, and split each item's text.

What is under the named item comes only from the plan file's tree and its marks: never a title
search and never a guessed ID. Each item's text and state are read from the work tracker (config
`trackers.work`) through platform_adapter.py, one issue at a time. Each item's text is then split
in two, so the builder never sees what the tests check:

  - parts/builder/<id>.md — a story: its Goals, its Limits and its Context guidance, as they are;
    a chore, bug or spike: its body without its Expectations; an epic or Feature issue: its title
    and its scope of work without the expectations.
  - parts/tests/<id>.md — a story, and a Feature issue that holds expectations: its Expectations
    only. A story with no Expectations heading gets an empty test part and a problem line.

It also writes tracker-snapshot.json (each item's title, state and body sha256), which the guard
compares at the end to show the run changed no work item; and slice.json, the slice each Feature
issue stands in: the Feature issue's exact line "Represents: <feature id>" (else the plan file's
represents mark) is looked up in the spine's slices (feature_refs), giving the slice's id, slug,
title (its record's name), surface (its vertical), home plan (the issue number of its first
intent) and the stories of the tree under that Feature issue. When the named item sits under a
Feature issue, that Feature issue counts too. It never reads a slice's hidden file or an evals
folder.

    python3 gather_tree.py --item <W>/item.json --plans-dir <plans_base>
                           --config .garura/core/config.yaml --out-dir <W>/
                           [--spine .garura/product/product-os/_spine.yaml]
                           [--issues-json <file>] [--plan-tool <plan.py>] [--template <plan-view.md>]

--issues-json reads the issues from a file ({"issues": [{number, title, state, body}]}) instead of
the tracker, for tests and dry runs.
Exit: 0 gathered with no problem; 1 gathered with problems (named in tree.json); 2 bad input.
"""

import argparse
import os
import re
import sys

import build_work_common as c

SCRIPT = "gather_tree.py"
DESIGNED = ("chore", "bug", "spike")


def builder_part(kind, issue):
    body, title = issue["body"], issue["title"]
    sections = c.split_sections(body)
    head = f"# {issue['number']} — {title}\n"
    if kind == "story":
        keep = [c.section_text(sections, n) for n in ("goals", "limits", "context guidance")]
        return head + "\n" + "\n\n".join(k for k in keep if k) + "\n"
    if kind in DESIGNED:
        return head + "\n" + c.without_section(body, "expectations") + "\n"
    # an epic, a Feature issue, or any other kind: the title and the scope of work
    keep = [c.section_text(sections, n) for n in ("goals", "limits")]
    return head + ("\n" + "\n\n".join(k for k in keep if k) + "\n" if any(keep) else "")


REPRESENTS = re.compile(r"^\s*Represents:\s*(\S+)\s*$", re.M)


def represents(body, node):
    m = REPRESENTS.search(body or "")
    return m.group(1) if m else node.get("represents")


def load_spine(path):
    if not os.path.isfile(path):
        return None
    try:
        import yaml
    except ImportError:
        raise c.BadInput("PyYAML is needed to read the spine")
    try:
        with open(path, encoding="utf-8") as fh:
            spine = yaml.safe_load(fh) or {}
    except (OSError, yaml.YAMLError) as exc:
        raise c.BadInput(f"the spine {path} cannot be read: {exc}")
    if not isinstance(spine, dict):
        raise c.BadInput(f"the spine {path} is not a mapping")
    return spine


def slice_title(spine_path, sl):
    """The slice's name from its record in the product model (never its hidden file)."""
    record = sl.get("record")
    if record:
        path = os.path.join(os.path.dirname(os.path.abspath(spine_path)), record)
        try:
            import yaml
            with open(path, encoding="utf-8") as fh:
                rec = yaml.safe_load(fh) or {}
            name = (rec.get("slice") or {}).get("name") if isinstance(rec, dict) else None
            if name:
                return name
        except Exception:
            pass
    return sl.get("slug") or sl.get("id")


def home_plan(sl):
    intents = sl.get("intents") or []
    m = re.fullmatch(r"bi-(\d+)", str(intents[0])) if intents else None
    return m.group(1) if m else None


def slices_for(features, spine, spine_path, problems):
    """features: [(feature issue id, feature id, [story ids])] -> the slices they stand in."""
    out = {}
    for fissue, fid, stories in features:
        if not fid:
            problems.append(f"Feature issue #{fissue} has no 'Represents: <feature id>' line.")
            continue
        if spine is None:
            problems.append(f"No spine was found, so the slice of #{fissue} ({fid}) is not known.")
            continue
        hits = [s for s in spine.get("slices") or []
                if isinstance(s, dict) and fid in (s.get("feature_refs") or [])]
        if not hits:
            problems.append(f"No slice in the spine holds {fid} (Feature issue #{fissue}).")
        for sl in hits:
            entry = out.setdefault(sl.get("id"), {
                "id": sl.get("id"), "slug": sl.get("slug"), "title": slice_title(spine_path, sl),
                "surface": sl.get("vertical"), "home_plan": home_plan(sl), "stories": []})
            if entry["home_plan"] is None:
                problems.append(f"Slice {sl.get('id')} names no first intent, so its home plan is not known.")
            for sid in stories:
                if sid not in entry["stories"]:
                    entry["stories"].append(sid)
    return list(out.values())


def gather(args):
    item = c.read_json(args.item, "item file")
    if not item.get("found"):
        raise c.BadInput(f"the item file says #{item.get('id')} was not found; run find_item.py first")
    tool, plans = c.load_plans(args.plan_tool, args.plans_dir, args.template)
    plan = next((p for p in plans if str(p.get("id")) == str(item.get("plan_id"))), None)
    if plan is None:
        raise c.BadInput(f"no plan file for plan {item.get('plan_id')} in {args.plans_dir}")
    hits = [h for h in c.find_nodes(tool, [plan], item["id"])]
    hit, error = c.pick_node(hits)
    if hit is None:
        raise c.BadInput(error or f"plan {plan.get('id')} no longer holds #{item['id']}")
    _plan, node, parent = hit

    tracker = c.Tracker(args.config, args.issues_json)
    out = args.out_dir
    builder_dir = os.path.join(out, "parts", "builder")
    tests_dir = os.path.join(out, "parts", "tests")
    for folder in (builder_dir, tests_dir):
        os.makedirs(folder, exist_ok=True)
        for name in os.listdir(folder):  # parts from an earlier gather never linger
            if name.endswith(".md"):
                os.remove(os.path.join(folder, name))

    items, snapshot, problems, bodies = [], [], [], {}
    for n, par in c.subtree(node, parent):
        nid, kind = str(n.get("issue")), (n.get("kind") or "").lower()
        issue = tracker.get(nid)
        bodies[nid] = issue["body"]
        items.append({"id": nid, "kind": kind, "title": n.get("title"), "status": n.get("status"),
                      "parent": par, "tracker_state": issue["state"]})
        snapshot.append({"id": nid, "title": issue["title"], "state": issue["state"],
                         "body_sha256": c.sha256_text(issue["body"])})
        with open(os.path.join(builder_dir, f"{nid}.md"), "w", encoding="utf-8") as fh:
            fh.write(builder_part(kind, issue))
        sections = c.split_sections(issue["body"])
        expectations = c.section_text(sections, "expectations")
        if kind == "story" or (kind == "feature" and expectations):
            with open(os.path.join(tests_dir, f"{nid}.md"), "w", encoding="utf-8") as fh:
                fh.write(expectations + ("\n" if expectations else ""))
            if kind == "story" and not expectations:
                problems.append(f"Story #{nid} has no Expectations heading, so its test part is empty.")

    # the slices: each Feature issue in the tree, and the Feature issue the item sits under
    def stories_under(n):
        return [str(x.get("issue")) for x, _ in c.subtree(n, None)[1:]
                if (x.get("kind") or "").lower() == "story"]

    features = []
    for n, _par in c.subtree(node, parent):
        if (n.get("kind") or "").lower() == "feature":
            body = bodies.get(str(n.get("issue")), "")
            features.append((str(n.get("issue")), represents(body, n), stories_under(n)))
    for above in c.ancestors(plan, item["id"]):
        if (above.get("kind") or "").lower() == "feature":
            fid = above.get("represents")
            if not fid:
                fid = represents(tracker.get(str(above.get("issue")))["body"], above)
            features.append((str(above.get("issue")), fid, stories_under(node)
                             if (node.get("kind") or "").lower() != "story" else [str(item["id"])]))
    spine = load_spine(args.spine)
    slices = slices_for(features, spine, args.spine, problems)

    tree = {"root": str(item["id"]), "plan_id": str(plan.get("id")), "items": items,
            "problems": problems}
    c.write_json(os.path.join(out, "slice.json"), {"slices": slices})
    c.write_json(os.path.join(out, "tree.json"), tree)
    c.write_json(os.path.join(out, "tracker-snapshot.json"),
                 {"root": str(item["id"]), "items": snapshot})
    return tree


def main(argv=None):
    ap = argparse.ArgumentParser(description="Gather the named item's tree and split its parts.")
    ap.add_argument("--item", required=True)
    ap.add_argument("--plans-dir", required=True)
    ap.add_argument("--config", default=".garura/core/config.yaml")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--spine", default=os.path.join(".garura", "product", "product-os", "_spine.yaml"))
    ap.add_argument("--issues-json", default=None)
    ap.add_argument("--plan-tool", default=c.DEFAULT_PLAN_TOOL)
    ap.add_argument("--template", default=None)
    args = ap.parse_args(argv)
    try:
        tree = gather(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    print(c.json.dumps({"script": SCRIPT, "ok": not tree["problems"], "items": len(tree["items"]),
                        "problems": len(tree["problems"]),
                        "out": os.path.join(args.out_dir, "tree.json")}))
    return 0 if not tree["problems"] else 1


if __name__ == "__main__":
    sys.exit(main())
