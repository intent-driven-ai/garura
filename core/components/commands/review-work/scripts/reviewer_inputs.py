#!/usr/bin/env python3
"""Write what every reviewer receives, and nothing they must never see (S3).

Usage:
    python3 reviewer_inputs.py --merge-base <sha> --out-dir <W>/inputs \
        [--criteria fn-a/criterion-1,fn-a/never-1] [--pr <n> --issue-dir <I>] [--depth-file <W>/depth.json] \
        [--product <product>] \
        [--config .garura/core/config.yaml] [--repo .]
    python3 reviewer_inputs.py --hints <W>/scan/findings.json --out-dir <W>/inputs
    python3 reviewer_inputs.py --scan --issue-dir <I> --out-dir <W>/inputs

The three reviewers (code reviewer, security auditor, coverage reviewer) get the same inputs:
  - change.diff   the branch's diff from its merge base to HEAD, with no commit message;
  - touched.txt   the files the diff adds or changes, one a line (deleted files left out);
  - the feature pages the criteria name (from <product>/_index.yaml) and the capability page of each,
    whose Actions table holds the message of every refusal; <arch>/DESIGN.md and <arch>/CONSTRAINTS.md when
    they exist;
  - the criteria ids to check;
  - scan.json     the mechanical scan's matches, to confirm or dismiss (--hints, S14);
  - `tests` in inputs.json, with --depth-file: the test command the reviewers run, as _shared/pick_tests.py picks it by
    checks.test-scope (S12): the tests of what the change touched since the merge base, or the whole suite at `full`,
    with --rc or when it cannot narrow, and why. When no test command is known, `ok` is false and `plain` says so.

A second review of the same pull request (S16). With --pr, the last verdict's commit and findings are
read from its comment on the pull request, else from `last` in <checkpoint>/review-work.json. Then the
reviewers get only what changed since that commit, and `review` in inputs.json holds:
  earlier   each must-fix finding of the last verdict that no one accepted: is it fixed or not
  settled   the findings not to raise again: accepted by a person, or optional last time
  changed   {file: [[first, last], ...]}: the lines changed since; a new finding elsewhere was missed
            last time. null when the last commit is gone from the branch (its history was rewritten):
            the whole change is read again
and `criteria` holds only those an earlier finding names and those claimed since. With nothing changed
since the last verdict there is nothing to review: exit 1, "nothing_new": true.
When this review is deeper than the last verdict (--depth-file against the depth kept with the verdict),
the reviewers get the whole change and every criterion, because no one has read it at this depth: `changed`
is null, `deeper` says {"from": "light", "to": "standard"}, and the earlier findings are checked all the same.

When the setting checks.code-reviewers gives the risky tasks more reviewers than the rest (the light
depth, with a task that touches sign-in, money and the like), the added reviewers get <out-dir>/risky/:
the same three files, held to those tasks' files and criteria. `risky` in the answer names the folder and
the tasks; it is null when every reviewer reads the same.

--scan is the mechanical scan, a script and no agent (S14): it asks the context tool for the scan's patterns, the PR severity
taxonomy, as a script may, runs scan_taxonomy.py beside it on change.diff and touched.txt into <W>/scan/findings.json,
and then does what --hints does. No model judges a match, and a taxonomy no tier holds is an error, never an empty scan.

--hints groups the scan's matches by rule into <out-dir>/scan.json. A P4 match is left out, and so is a
P2 or P3 match of a path alone: it says only that a file of that kind is in the change.

Everything under .garura/ but the product model, the screens and the technical design (<product>, <ux>,
<arch>) is left out of the diff and of the files: that is where the hidden eval, the builder's run records,
the review's own findings and the author's plan live. So is
every file Garura's own install laid (_shared/garura_install.py): it is not the project's work, and
`not_reviewed` says so in one line, "3 files of the Garura install are not reviewed". The pages of the screens
(<ux>/**/*.html) are left out too: a script draws them from the sources beside them, which are reviewed.
A path that names an eval folder, a run record, another reviewer's findings, the self-review or
the pull request's text is refused, so it can never be handed on.

Writes <out-dir>/change.diff, <out-dir>/touched.txt and <out-dir>/inputs.json, and prints:
    {"ok": true, "inputs": "<out-dir>/inputs.json", "touched": 5, "feature_pages": [...],
     "missing_pages": [], "refused": [], "round": "first"}
Exit 0 written, 1 the diff is empty, 2 git or the pull request cannot be read.

Python 3 with PyYAML.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import depth as depths  # noqa: E402
import garura_install  # noqa: E402
import gather  # noqa: E402  (the context tool, which a command's script may ask)
import git_plain  # noqa: E402
import issue_id  # noqa: E402
import pick_tests  # noqa: E402
import places  # noqa: E402
import review_record as rr  # noqa: E402
import tasks as tasklist  # noqa: E402
import tracker  # noqa: E402
import where  # noqa: E402

# the product model, the screens and the technical design are reviewed; the rest of .garura/ is not
REVIEWED = tuple(places.top(w) + "/" for w in ("product", "ux", "arch"))  # every product's
EXCLUDE = [":(exclude).garura/core", ":(exclude).garura/project", ":(exclude,glob).garura/*",
           ":(exclude,glob)%s/**/*.html" % places.top("ux")]  # every product's drawn pages
# an issue's folder (the hidden eval, the run records, the review's own findings) and the like
FORBIDDEN = re.compile(r"^%s/|(^|/)eval/|(^|/)context/review-work(?:@[a-z0-9-]+)?/|self-review|pr-body|"
                       r"(^|/)(code|security|coverage)-findings\.json$" % re.escape(places.path("issues")))
NEVER_RECEIVES = [
    "another reviewer's findings in this review",
    "the author's reasoning: commit messages, run records, the self-review, the pull request's text",
    "the hidden eval (%s/)" % places.path("eval", issue_dir=places.path("issues") + "/<issue>"),
]


def left_out(path):
    """Is a path one of Garura's own, never reviewed?"""
    return path.startswith(".garura/") and not path.startswith(REVIEWED)


def git(args, repo):
    done = subprocess.run(["git", "-C", repo, *git_plain.PLAIN] + list(args), capture_output=True, text=True)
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


# --- the last review of the same pull request (S16) ---------------------------------------------

def last_review(client, pr, issue_dir, repository=None):
    """{"commit", "data", "accepted"} of the newest verdict on the pull request, or None."""
    found = client.view_pr(pr)
    if not found:
        raise RuntimeError("the pull request %s cannot be read" % pr)
    review = rr.newest_review(found.get("comments"))
    commit, data = (review["sha"], review["data"]) if review else (None, None)
    if not data and issue_dir:
        try:
            with open(os.path.join(places.path("checkpoint", issue_dir=issue_dir), "review-work.json"), encoding="utf-8") as fh:
                kept = json.load(fh).get("last") or {}
        except (OSError, ValueError):
            kept = {}
        if str(kept.get("pr")) == str(found["number"]) and (not commit or kept.get("commit", "").startswith(commit)):
            commit, data = kept.get("commit"), kept
    if not commit or not data:
        return None
    return {"commit": commit, "data": data,
            "accepted": rr.standing(rr.acceptances(found.get("comments"), issue_dir, repository=repository), found["number"])}


def changed_lines(args, repo):
    """{file: the set of its lines a diff adds, changes, or that stand where it took lines away}."""
    code, text, err = git(["diff", "--no-color", "--no-renames", "-U0"] + args, repo)
    if code != 0:
        raise RuntimeError("git diff failed: %s" % err.strip())
    out, path, before = {}, None, ""
    for line in text.splitlines():
        if line.startswith("+++ ") and before.startswith("--- "):
            path = line[6:].rstrip("\t") if line.startswith("+++ b/") else None  # git ends a name that holds a space with a tab
        hunk = re.match(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)
        if hunk and path:
            first, count = int(hunk.group(1)), int(hunk.group(2) or 1)
            out.setdefault(path, set()).update(range(first, first + count) if count else (first, first + 1))
        before = line
    return out


def as_ranges(lines):
    out = []
    for n in sorted(lines):
        if out and out[-1][1] == n - 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return out


def again(last, merge_base, criteria, names, repo, level=None, exclude=tuple(EXCLUDE)):
    """(what the reviewers check this time, where the diff starts, the files it may hold)."""
    must = rr.must_fix(last)
    earlier = [f for f in must if f["id"] not in last["accepted"]]
    settled = [dict(f, accepted=last["accepted"][f["id"]]["why"]) for f in must if f["id"] in last["accepted"]]
    settled += [f for f in last["data"]["findings"] if f not in must]
    review = {"round": "again", "last_commit": last["commit"], "last_id": last["data"].get("last_id", 0),
              "earlier": earlier, "settled": settled, "changed": None}
    if depths.deeper(level, last["data"].get("depth")):
        review["deeper"] = {"from": last["data"]["depth"], "to": level}
        return dict(review, criteria=criteria), merge_base, names
    if git(["merge-base", "--is-ancestor", last["commit"], "HEAD"], repo)[0] != 0:
        return dict(review, criteria=criteria), merge_base, names
    since = changed_lines(["%s..HEAD" % last["commit"], "--", "."] + list(exclude), repo)
    whole = changed_lines(["%s..HEAD" % merge_base, "--", "."] + list(exclude), repo)
    # a merge of the base brings lines in that are no part of this change
    review["changed"] = {f: as_ranges(lines & whole[f]) for f, lines in since.items() if lines & whole.get(f, set())}
    named = [f.get("criterion") for f in earlier if f.get("criterion")]
    before = last["data"].get("criteria") or []
    review["criteria"] = [c for c in criteria if c in named or c not in before]
    code, text, err = git(["diff", "--name-only", "--no-renames", "-z", "%s..HEAD" % last["commit"], "--", "."] + list(exclude), repo)
    if code != 0:
        raise RuntimeError("git diff failed: %s" % err.strip())
    return review, last["commit"], [n for n in git_plain.names(text) if n in names]


# --- the scan's matches, as places to look at (S14) ------------------------------------------------

def hints_of(findings):
    """The scan's matches, one entry for each rule: {"id", "rule", "severity", "text", "places"}."""
    groups = {}
    for f in findings:
        path_only = f.get("evidence") == f.get("file")
        if f.get("severity") not in ("P1", "P2", "P3") or (path_only and f["severity"] != "P1"):
            continue
        g = groups.setdefault(f["standard_id"], {"rule": f["standard_id"], "severity": f["severity"],
                                                 "text": f.get("evidence", ""), "places": [], "path_only": path_only})
        g["places"].append([f["file"], f.get("line")])
    ordered = sorted(groups.values(), key=lambda g: (g["severity"], g["rule"]))
    return [dict(g, id="S%d" % n) for n, g in enumerate(ordered, 1)]


def write_hints(scan, out_dir):
    with open(scan, encoding="utf-8") as fh:
        hints = hints_of(json.load(fh).get("findings") or [])
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "scan.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"what": "Places a pattern matched. None is a problem until a reviewer says so.",
                   "matches": hints}, fh, indent=2)
    risky = os.path.join(out_dir, "risky")
    if os.path.isdir(risky):
        shutil.copy(path, risky)
    return {"ok": True, "hints": path, "matches": len(hints)}


TAXONOMY = "standards/rules/pr.md"  # the data the scan reads: its patterns and severities, never a page an agent reads
SCANNER = os.path.join(HERE, "scan_taxonomy.py")


def scan(issue_dir, out_dir, repo=".", home=None):
    """The mechanical scan of the change, then its matches as hints for the reviewers (S14)."""
    name, home = os.path.basename(issue_dir.rstrip("/")), home or repo
    asked = {"for_command": "review-work", "pages": [{"page": TAXONOMY, "for": ["review-work"], "why": "the patterns of the mechanical scan", "must": True}]}
    try:
        got = gather.ask(home, "gather", dict(asked, **({"issue": issue_id.of_folder(name)} if issue_id.of_folder(name) else {})))
    except gather.BadGather as exc:
        raise RuntimeError(str(exc)) from exc
    if not got.get("complete", True) or got.get("missing"):
        raise RuntimeError("no tier of the context holds the scan's patterns (%s), so nothing was scanned" % TAXONOMY)
    work = os.path.dirname(os.path.normpath(out_dir))
    taxonomy, found = gather.copy_of(work, TAXONOMY), os.path.join(work, "scan")
    os.makedirs(found, exist_ok=True)
    p = subprocess.run([sys.executable, SCANNER, "--taxonomy", taxonomy, "--diff", os.path.join(out_dir, "change.diff"), "--paths",
                        os.path.join(out_dir, "touched.txt"), "--repo", repo, "--out", os.path.join(found, "findings.yaml"),
                        "--json-out", os.path.join(found, "findings.json")], capture_output=True, text=True, cwd=home)
    if p.returncode != 0:
        raise RuntimeError("the scan could not run: %s" % (p.stderr.strip() or p.stdout.strip())[-300:])
    return dict(write_hints(os.path.join(found, "findings.json"), out_dir), scan=os.path.join(found, "findings.json"))


def in_task(path, named):
    """Is a path one of those a task's "Files likely touched" line names: a file, a folder or a pattern?"""
    named = [n.split()[0].strip("`") for n in named]
    return any(path == n or path.startswith(n.rstrip("/") + "/") or n.endswith("*") and path.startswith(n.rstrip("*"))
               for n in named)


def for_the_risky(tasks, inputs, files, start, out_dir, product, repo=".", home=None):
    """Write <out-dir>/risky/: what the reviewers of the risky tasks read, and nothing else of the change.
    When the plan names no file of theirs in the change, what they touched is not known, and they get
    every file."""
    home = home or repo
    plan = tasklist.parse_plan(tasklist.read(os.path.join(home, tasklist.plan_of(home))))
    mine = [b for b in plan["blocks"] if b["id"] in tasks]
    files = [f for f in files if any(in_task(f, b["files"]) for b in mine)] or files
    criteria = [c for c in inputs["criteria"] if any(c in b["covers"] for b in mine)]
    code, diff, err = git(["--literal-pathspecs", "diff", "--no-color", "%s..HEAD" % start, "--"] + files, repo)
    if code != 0:
        raise RuntimeError("git diff failed: %s" % err.strip())
    pages = [p for p in feature_pages(os.path.join(home, product), feature_ids([c for b in mine for c in b["covers"]]))[0]]
    folder = os.path.join(out_dir, "risky")
    os.makedirs(folder, exist_ok=True)
    own = dict(inputs, diff=os.path.join(folder, "change.diff"), touched=[t for t in inputs["touched"] if t in files],
               criteria=criteria, feature_pages=[os.path.relpath(p, home) for p in pages],
               actions_tables=[os.path.relpath(p, home) for p in capability_pages(pages)], only_tasks=tasks)
    for name, text in (("change.diff", diff), ("touched.txt", "".join(p + "\n" for p in own["touched"])),
                       ("inputs.json", json.dumps(own, indent=2))):
        with open(os.path.join(folder, name), "w", encoding="utf-8") as fh:
            fh.write(text)
    return {"folder": folder, "tasks": tasks, "files": len(files)}


# --- what every reviewer receives -------------------------------------------------------------------

def collect(merge_base, out_dir, criteria, product, repo=".", last=None, level=None, risky=(), tests=None, home=None, defect=None):
    home = home or repo
    laid = garura_install.read(repo, merge_base)
    exclude = EXCLUDE + [":(exclude,literal)" + p for p in sorted(laid) if not left_out(p)]

    def names(*more):
        code, text, err = git(["diff", "--name-only", "--no-renames", "-z"] + list(more) + ["%s..HEAD" % merge_base, "--", "."]
                              + EXCLUDE, repo)
        if code != 0:
            raise RuntimeError("git diff failed: %s" % err.strip())
        return [n for n in git_plain.names(text) if not left_out(n)]
    review, start, files = {"round": "first"}, merge_base, names()
    not_reviewed = garura_install.line(sum(1 for n in files if garura_install.ours(n, laid)))
    files = [n for n in files if not garura_install.ours(n, laid)]
    if last:
        review, start, files = again(last, merge_base, criteria, files, repo, level, exclude)
    diff = ""
    if files:
        code, diff, err = git(["diff", "--no-color", "%s..HEAD" % start, "--"] + (files if last else ["."] + exclude), repo)
        if code != 0:
            raise RuntimeError("git diff failed: %s" % err.strip())
    touched = [n for n in names("--diff-filter=d") if n in files]
    pages, missing = feature_pages(os.path.join(home, product), feature_ids(criteria))
    actions = [os.path.relpath(p, home) for p in capability_pages(pages)]
    pages = [os.path.relpath(p, home) for p in pages]
    extra = [p for p in (places.path("design", home), places.path("constraints", home)) if os.path.isfile(os.path.join(home, p))]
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
              "contract": [p for p in extra if p not in refused],
              "criteria": review.pop("criteria", criteria), "review": review,
              "merge_base": merge_base, "not_reviewed": not_reviewed, "never_receives": NEVER_RECEIVES}
    if tests is not None:
        inputs["tests"] = tests
    if defect:
        inputs["defect"] = os.path.join(out_dir, "defect.md")
        with open(inputs["defect"], "w", encoding="utf-8") as fh:
            fh.write(defect)
    with open(os.path.join(out_dir, "inputs.json"), "w", encoding="utf-8") as fh:
        json.dump(inputs, fh, indent=2)
    ok = bool(diff.strip())
    shutil.rmtree(os.path.join(out_dir, "risky"), ignore_errors=True)
    apart = for_the_risky(list(risky), inputs, files, start, out_dir, product, repo, home) if risky and ok and not defect else None
    error = None if ok else "the change has no diff outside Garura's own files" + ("; " + not_reviewed if not_reviewed else "")
    if last and not ok:
        error = ("nothing changed since the last verdict, on commit %s. Fix a finding, or accept it: "
                 "/review-work --accept <ids> --reason \"<why>\"" % last["commit"][:12])
    return {"ok": ok, "inputs": os.path.join(out_dir, "inputs.json"),
            "touched": len(touched), "feature_pages": inputs["feature_pages"],
            "missing_pages": missing, "refused": refused, "risky": apart, "not_reviewed": not_reviewed, "round": review["round"], "deeper": review.get("deeper"),
            "nothing_new": bool(last) and not ok, "error": error, "tests": (tests or {}).get("plain")}


def defect_of(ns, client=None):
    """The defect as it was reported, when the work is a fix with no plan (#1155): it is what the change must meet. From the run of
    /fix-work where that is on this machine, else the issue's own text."""
    planned = tasklist.of_place(ns.place)[1] is not None if ns.place.apart else os.path.exists(os.path.join(ns.home, tasklist.plan_of(ns.home, issue_dir=ns.issue_dir or "")))
    if not ns.issue_dir or planned:
        return None
    for name in ("defect.md", "report.md"):  # the first is there once a finding of a review took the second's place
        try:
            with open(os.path.join(ns.home, where.mine(os.path.join(places.path("context", ns.home, issue_dir=ns.issue_dir), "fix-work", name), ns.home)), encoding="utf-8") as fh:
                return fh.read()
        except OSError:
            continue
    issue = issue_id.of_folder(os.path.basename(ns.issue_dir.rstrip("/")))
    found = client.view_issue(issue) if client and issue is not None else None
    return "# %s\n\n%s\n" % (found["title"], found["body"]) if found else None


def tests_of(repo, merge_base, decided, home=None):
    """The tests the reviewers run (S12), or why none can be picked."""
    try:
        return pick_tests.pick(repo, merge_base, decided, home=home)
    except pick_tests.CannotPick as exc:
        return {"ok": False, "plain": "The tests cannot be picked: %s; run the project's own test command." % exc}


def main(argv=None, client=None):
    ap = argparse.ArgumentParser(description="What every reviewer receives (S3).")
    ap.add_argument("--merge-base")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--criteria", default="")
    ap.add_argument("--product")
    where.arguments(ap, issue=False)
    ap.add_argument("--pr")
    ap.add_argument("--issue-dir")
    ap.add_argument("--depth-file")
    ap.add_argument("--config", default=".garura/core/config.yaml")
    ap.add_argument("--hints")
    ap.add_argument("--scan", action="store_true")
    ns = ap.parse_args(argv)
    criteria = [c.strip() for c in ns.criteria.split(",") if c.strip()]
    try:
        where.folders(ns)
        ns.product = ns.product or places.path("product", ns.home, issue_dir=ns.issue_dir)
        if ns.scan:
            if not ns.issue_dir:
                raise RuntimeError("--scan needs --issue-dir")
            result = scan(ns.issue_dir, ns.out_dir, ns.repo, ns.home)
        elif ns.hints:
            result = write_hints(ns.hints, ns.out_dir)
        elif not ns.merge_base:
            raise RuntimeError("--merge-base is needed")
        else:
            last = None
            if ns.pr:
                client = client or tracker.Tracker(where.tracker_config(ns.place) if ns.place.apart else tracker.read_config(ns.config, root=ns.repo))
                last = last_review(client, ns.pr, ns.issue_dir, ns.place.repository)
            decided = depths.load(ns.depth_file)
            level = depths.reviewed_at(decided) if decided else None
            result = collect(ns.merge_base, ns.out_dir, criteria, ns.product, ns.repo, last, level, depths.risky_parts(decided),
                             tests_of(ns.repo, ns.merge_base, decided, ns.home) if decided else None, ns.home, defect_of(ns, client))
    except (RuntimeError, depths.BadDepth, OSError, ValueError, tracker.Unsupported, where.Stop, places.settings.BadSetting) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
