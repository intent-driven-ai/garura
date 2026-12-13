#!/usr/bin/env python3
"""Write what every reviewer receives, and nothing they must never see (S3).

Usage:
    python3 reviewer_inputs.py --merge-base <sha> --out-dir <W>/inputs \
        [--criteria fn-a/criterion-1,fn-a/never-1] [--product product] [--repo .]

The three reviewers (code reviewer, security auditor, coverage reviewer) get the same inputs:
  - change.diff   the branch's diff from its merge base to HEAD, with no commit message;
  - touched.txt   the files the diff adds or changes, one a line (deleted files left out);
  - the feature pages the criteria name (from product/_index.yaml) and the capability page of each,
    whose Actions table holds the message of every refusal; design/DESIGN.md and CONSTRAINTS.md when
    they exist;
  - the criteria ids the change claims to cover.
Everything under .garura/ and tasks/ is left out of the diff and of the files: that is where the
hidden eval, the builder's run records, the review's own findings and the author's plan live.
A path that names an eval folder, a run record, another reviewer's findings, the self-review or
the pull request's text is refused, so it can never be handed on.

Writes <out-dir>/change.diff, <out-dir>/touched.txt and <out-dir>/inputs.json, and prints:
    {"ok": true, "inputs": "<out-dir>/inputs.json", "touched": 5, "feature_pages": [...],
     "missing_pages": [], "refused": []}
Exit 0 written, 1 the diff is empty, 2 git cannot run.

Python 3, standard library only.
"""

import argparse
import json
import os
import re
import subprocess
import sys

LEFT_OUT = (".garura/", "tasks/")
EXCLUDE = [":(exclude).garura", ":(exclude)tasks"]
FORBIDDEN = re.compile(r"(^|/)eval/|(^|/)runs/|(^|/)context/review-work/|self-review|pr-body|"
                       r"(^|/)(code|security|coverage)-findings\.json$")
NEVER_RECEIVES = [
    "another reviewer's findings",
    "the author's reasoning: commit messages, run records, the self-review, the pull request's text",
    "the hidden eval (.garura/project/issues/<issue>/eval/)",
]


def git(args, repo):
    done = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    return done.returncode, done.stdout, done.stderr


def feature_ids(criteria):
    out = []
    for c in criteria:
        fid = c.split("/", 1)[0] if "/" in c else c.split()[0]
        if fid and fid not in out:
            out.append(fid)
    return out


def feature_pages(product, ids):
    index = os.path.join(product, "_index.yaml")
    pages, missing = [], []
    text = ""
    if os.path.isfile(index):
        with open(index, encoding="utf-8") as fh:
            text = fh.read()
    for fid in ids:
        m = re.search(r"id:\s*%s\b(.*?)(?:\bid:|\Z)" % re.escape(fid), text, re.S)
        pm = re.search(r"page:\s*['\"]?([^,'\"}\s]+)", m.group(1)) if m else None
        page = os.path.join(product, pm.group(1)) if pm else None
        if page and os.path.isfile(page):
            pages.append(page)
        else:
            missing.append(fid)
    return pages, missing


def capability_pages(pages):
    """The capability.md beside each feature page: its Actions table holds every refusal's message."""
    found = [os.path.join(os.path.dirname(p), "capability.md") for p in pages]
    return [p for p in dict.fromkeys(found) if os.path.isfile(p)]


def collect(merge_base, out_dir, criteria, product, repo="."):
    code, diff, err = git(["diff", "--no-color", "%s..HEAD" % merge_base, "--", "."] + EXCLUDE, repo)
    if code != 0:
        raise RuntimeError("git diff failed: %s" % err.strip())
    code, names, err = git(["diff", "--name-only", "--diff-filter=d", "%s..HEAD" % merge_base,
                            "--", "."] + EXCLUDE, repo)
    if code != 0:
        raise RuntimeError("git diff failed: %s" % err.strip())
    touched = [n for n in names.splitlines() if n and not n.startswith(LEFT_OUT)]
    pages, missing = feature_pages(os.path.join(repo, product), feature_ids(criteria))
    actions = [os.path.relpath(p, repo) for p in capability_pages(pages)]
    pages = [os.path.relpath(p, repo) for p in pages]
    extra = [p for p in ("design/DESIGN.md", "CONSTRAINTS.md") if os.path.isfile(os.path.join(repo, p))]
    refused = [p for p in touched + pages + extra if FORBIDDEN.search(p)]
    touched = [p for p in touched if p not in refused]
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "change.diff"), "w", encoding="utf-8") as fh:
        fh.write(diff)
    with open(os.path.join(out_dir, "touched.txt"), "w", encoding="utf-8") as fh:
        fh.write("".join(p + "\n" for p in touched))
    inputs = {"diff": os.path.join(out_dir, "change.diff"), "touched": touched,
              "feature_pages": [p for p in pages if p not in refused],
              "actions_tables": actions,
              "contract": [p for p in extra if p not in refused], "criteria": criteria,
              "merge_base": merge_base, "never_receives": NEVER_RECEIVES}
    with open(os.path.join(out_dir, "inputs.json"), "w", encoding="utf-8") as fh:
        json.dump(inputs, fh, indent=2)
    return {"ok": bool(diff.strip()), "inputs": os.path.join(out_dir, "inputs.json"),
            "touched": len(touched), "feature_pages": inputs["feature_pages"],
            "missing_pages": missing, "refused": refused,
            "error": None if diff.strip() else "the change has no diff outside .garura/ and tasks/"}


def main(argv=None):
    ap = argparse.ArgumentParser(description="What every reviewer receives (S3).")
    ap.add_argument("--merge-base", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--criteria", default="")
    ap.add_argument("--product", default="product")
    ap.add_argument("--repo", default=".")
    ns = ap.parse_args(argv)
    criteria = [c.strip() for c in ns.criteria.split(",") if c.strip()]
    try:
        result = collect(ns.merge_base, ns.out_dir, criteria, ns.product, ns.repo)
    except RuntimeError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
