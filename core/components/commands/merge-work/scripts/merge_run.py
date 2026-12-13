#!/usr/bin/env python3
"""The mechanical steps of merge-work: what will land, the merge, the tidy-up and the run's status.

Usage:
    python3 merge_run.py plan   --pr <number|branch> [--style S] [--repo .] [--config C]
    python3 merge_run.py merge  --pr <number|branch> [--issue N] [--issue-dir <I>] [--style S] [--repo .] [--config C]
    python3 merge_run.py status --issue-dir <I> --step <step> [--set key=value ...]
    python3 merge_run.py record --issue-dir <I> --record <file> --issue N [--repo .]

plan    what will land: the pull request, its commits and files against the base, the merge
        style, and the rollback: the revert command and when to use it (S3).
merge   (S4, S5, S6, S9)
        0. stops when the newest review holds a must-fix finding no person accepted (S1, S14);
        1. merges through the shared tracker client with the project's style (config
           merge-work.style; squash when absent), and only while the head is still the commit
           that was checked; a pull request already merged is not merged again (S9);
        2. after a host error, reads the pull request's state again: when it reads merged, the
           run goes on and says it recovered; else it stops with the host's words (S5);
        3. records the real merge commit id from the host, read again until it is there, and
           never an empty one; the rollback command names it (S5);
        4. switches to the base and pulls it (fast-forward only); when the base is checked out
           in another worktree, pulls it there and leaves this one on the new base (S6);
        5. deletes the branch here and on the remote, once the host says merged (S6);
        6. closes the issue when `Closes #n` did not (S6);
        7. with --issue-dir, writes the person's yes, which run_check.py stop recorded, into the issue's
           runs/approvals.md on the base, and commits and pushes it. When a run record follows
           (`evidence` is not off), `record` commits the two together.
        No step force-pushes (S7).
        With no git remote the same steps run on the branches here: nothing is fetched, pulled or
        pushed, no remote branch is deleted, and `notes` says so (S10). With `platform: local` and
        a remote, the base is pushed after the merge, and the remote branch is deleted only when
        that push went through. `notes` also says when the merge style is not the one asked for: a
        local merge does not rebase.
status  writes <I>/status/merge-work.json: the step, the time and any key=value given (S8).
record  commits the run record on the base and pushes it, never with force (S8, S7).

Each prints one line of JSON. Exit 0 ok, 1 not ok, 2 cannot run. Python 3, standard library only.
"""
import argparse
import datetime
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
sys.path.insert(0, HERE)
import approvals  # noqa: E402
import tracker  # noqa: E402
import ready_check  # noqa: E402
from ready_check import CannotRun, NO_REMOTE, fetch, has_origin  # noqa: E402
import review_record as rr  # noqa: E402

SLEEP = time.sleep
CLOSES = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)\b")
ISSUE_IN_BRANCH = re.compile(r"^[a-z]+/(\d+)-")


def git(repo, *args):
    return ready_check.git(repo, *args)


def must(repo, *args):
    code, out, err = git(repo, *args)
    if code != 0:
        raise CannotRun("git %s: %s" % (" ".join(args), err or "failed"))
    return out


def landing_style(client, style):
    """(the style the merge really uses, why it is not the one asked for or None)."""
    return client.landing_style(style) if hasattr(client, "landing_style") else (style, None)


def rollback(style, merge_id, base_before=None):
    """The one command that undoes the merge on the base (S3)."""
    mid = merge_id or "<merge commit>"
    if style == "merge":
        return "git revert -m 1 %s" % mid
    if style == "rebase" and base_before:
        return "git revert --no-edit %s..%s" % (base_before, mid)
    return "git revert %s" % mid


def plan(client, ref, style, repo="."):
    pr = client.view_pr(ref)
    if not pr:
        raise CannotRun("no pull request for %s" % ref)
    at = fetch(client, repo, pr["base"], pr["head"])
    style, note = landing_style(client, style)
    span = "%s..%s" % (at + pr["base"], at + pr["head"])
    commits = [l for l in must(repo, "log", "--oneline", "--no-merges", span).splitlines() if l]
    files = must(repo, "diff", "--stat", "%s...%s" % (at + pr["base"], at + pr["head"])).splitlines()
    return {"pr": pr["number"], "title": pr["title"], "url": pr.get("url"), "head": pr["head"],
            "base": pr["base"], "head_sha": pr["head_sha"], "style": style, "commits": commits,
            "notes": [note] if note else [],
            "files": files[:-1], "summary": files[-1].strip() if files else "no change",
            "rollback": {"command": rollback(style, None),
                         "when": "the base breaks after this lands: a failing build or test, or a fault "
                                 "a person reports that this change brought",
                         "then": "open the revert as its own pull request; the merge id is filled in after the merge"}}


def reread(client, ref, until, tries=3, wait=3):
    pr = client.view_pr(ref)
    for _ in range(tries - 1):
        if pr and until(pr):
            break
        SLEEP(wait)
        pr = client.view_pr(ref)
    return pr


def issue_of(pr, given):
    if given and str(given).isdigit():
        return int(given)
    m = CLOSES.search(pr.get("body") or "")
    if m:
        return int(m.group(1))
    m = ISSUE_IN_BRANCH.match(pr.get("head") or "")
    return int(m.group(1)) if m else None


def worktree_of(repo, branch):
    """The path of another worktree that has `branch` checked out, or None."""
    here = os.path.realpath(must(repo, "rev-parse", "--show-toplevel"))
    path = None
    for line in must(repo, "worktree", "list", "--porcelain").splitlines():
        if line.startswith("worktree "):
            path = line[len("worktree "):]
        elif line == "branch refs/heads/%s" % branch and path and os.path.realpath(path) != here:
            return path
    return None


def switch_to_base(repo, base, pull=True):
    """Leave this checkout on the base, pulled from the host; without `pull`, the base here is it."""
    other = worktree_of(repo, base)
    if not pull:
        must(repo, "checkout", "--quiet", *(["--detach", base] if other else [base]))
        return {"on_base": True, "worktree": other, "base_pulled": None, "note": None}
    must(repo, "fetch", "--quiet", "origin", base)
    if other:
        code, _, err = git(other, "pull", "--ff-only", "origin", base)
        must(repo, "checkout", "--quiet", "--detach", "origin/%s" % base)
        return {"on_base": True, "worktree": other, "base_pulled": code == 0,
                "note": None if code == 0 else "the base in %s did not pull: %s" % (other, err[:200])}
    must(repo, "checkout", "--quiet", base)
    code, _, err = git(repo, "pull", "--ff-only", "origin", base)
    return {"on_base": must(repo, "rev-parse", "--abbrev-ref", "HEAD") == base, "worktree": None,
            "base_pulled": code == 0, "note": None if code == 0 else "the pull of %s failed: %s" % (base, err[:200])}


def delete_branch(repo, branch, on_remote=True):
    if git(repo, "rev-parse", "--verify", "--quiet", "refs/heads/%s" % branch)[0] == 0:
        git(repo, "branch", "-D", branch)
    if not on_remote:
        return {"local_deleted": git(repo, "rev-parse", "--verify", "--quiet", "refs/heads/%s" % branch)[0] != 0,
                "remote_deleted": None}
    if git(repo, "ls-remote", "--exit-code", "--heads", "origin", branch)[0] == 0:
        git(repo, "push", "origin", "--delete", branch)
    git(repo, "fetch", "--quiet", "--prune", "origin")
    local = git(repo, "rev-parse", "--verify", "--quiet", "refs/heads/%s" % branch)[0] == 0
    remote = git(repo, "ls-remote", "--exit-code", "--heads", "origin", branch)[0] == 0
    return {"local_deleted": not local, "remote_deleted": not remote}


def close_issue(client, number, merge_id, base):
    if number is None:
        return {"issue": None, "closed_by": None, "note": "no issue is named by the pull request or its branch"}
    issue = client.view_issue(number)
    if issue is None:
        return {"issue": number, "closed_by": None, "note": "issue #%s cannot be read" % number}
    if issue["state"] == "closed":
        return {"issue": number, "closed_by": "host"}
    try:
        client.close_issue(number, comment="Landed on %s in %s (merge-work)." % (base, merge_id or "the merge"))
    except tracker.HostError as exc:
        again = client.view_issue(number)
        if again and again["state"] == "closed":
            return {"issue": number, "closed_by": "host"}
        return {"issue": number, "closed_by": None, "note": str(exc)}
    return {"issue": number, "closed_by": "merge-work"}


def merge(client, ref, style, issue=None, repo="."):
    pr = client.view_pr(ref)
    if not pr:
        raise CannotRun("no pull request for %s" % ref)
    head, base = pr["head"], pr["base"]
    origin = has_origin(repo)
    at = fetch(client, repo, base)
    base_before = must(repo, "rev-parse", at + base)
    style, note = landing_style(client, style)
    out = {"pr": pr["number"], "head": head, "base": base, "style": style, "already_merged": False,
           "recovered": False, "host_error": None, "problems": [],
           "notes": ([note] if note else []) + ([] if origin else [NO_REMOTE])}
    if pr["state"] == "merged":
        out["already_merged"] = True                                  # S9: never merged twice
    elif pr["state"] != "open":
        raise CannotRun("the pull request is closed without a merge")
    else:
        left = rr.not_accepted(ready_check.newest_verdict(pr.get("comments")), rr.acceptances(pr.get("comments")), pr["number"])
        if left:
            out.update(ok=False, merged=False, plain="Nothing was merged: %s must be fixed or accepted by a person first."
                       % ", ".join(f["id"] for f in left))
            return out
        try:
            client.merge_pr(pr["number"], style, sha=pr["head_sha"])
        except tracker.HostError as exc:
            out["host_error"] = str(exc)
        pr = reread(client, pr["number"], lambda p: p["state"] != "open")  # S5: the state, not the error, decides
        if not pr or pr["state"] != "merged":
            out.update(ok=False, merged=False,
                       plain="The host did not merge the pull request: %s" % (out["host_error"] or "it is still open"))
            return out
        out["recovered"] = out["host_error"] is not None
    out["merged"] = True
    if not pr.get("merge_id"):
        pr = reread(client, pr["number"], lambda p: bool(p.get("merge_id")))
    out["merge_id"] = (pr or {}).get("merge_id")
    if not out["merge_id"]:
        out["problems"].append("The host gave no merge commit id; read it on the pull request and add it to the record.")
    out["rollback"] = rollback(style, out["merge_id"], base_before)
    out.update(switch_to_base(repo, base, pull=bool(at)))
    if out.get("note"):
        out["problems"].append(out["note"])
    if out["merge_id"] and git(repo, "merge-base", "--is-ancestor", out["merge_id"], at + base)[0] != 0:
        out["problems"].append("The merge commit %s is not on %s." % (out["merge_id"], at + base))
    if origin and not at:   # merged here: the remote gets the base, or it keeps the branch (S7)
        code, _, err = git(repo, "push", "origin", "refs/heads/%s:refs/heads/%s" % (base, base))
        if code != 0:
            out["problems"].append("The merge is on %s here, but the push was refused: %s" % (base, err[:200]))
            origin = False
    out.update(delete_branch(repo, head, on_remote=origin))
    if not out["local_deleted"] or out["remote_deleted"] is False:
        out["problems"].append("The branch %s is still there%s." % (
            head, " on the remote" if out["local_deleted"] else " here and on the remote"
            if out["remote_deleted"] is False else " here"))
    out.update(close_issue(client, issue_of(pr, issue), out["merge_id"], base))
    if out.get("issue") and not out.get("closed_by"):
        out["problems"].append("Issue #%s is still open: %s" % (out["issue"], out.get("note") or "close it by hand"))
    out["ok"] = not out["problems"]
    return out


def status(issue_dir, step, pairs=()):
    path = os.path.join(issue_dir, "status", "merge-work.json")
    data = {}
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except ValueError:
            data = {}
    data["step"] = step
    data["updated"] = datetime.datetime.now().isoformat(timespec="seconds")
    for pair in pairs or []:
        key, _, value = pair.partition("=")
        data[key] = value
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")
    return {"ok": True, "status": path, "data": data}


def record(repo, record_path, issue):
    """Commit the run record on the branch the checkout is on (the base) and push it, no force."""
    branch = must(repo, "rev-parse", "--abbrev-ref", "HEAD")
    if branch == "HEAD":
        return {"ok": False, "committed": False, "plain": "The checkout is not on a branch; the record stays uncommitted."}
    paths = [record_path]
    approved = os.path.join(os.path.dirname(record_path), os.path.basename(approvals.FILE))
    if approved != record_path and os.path.isfile(os.path.join(repo, approved)):
        paths.append(approved)
    must(repo, "add", "--", *paths)
    if git(repo, "diff", "--cached", "--quiet")[0] == 0:
        return {"ok": True, "committed": False, "pushed": False, "plain": "The record was already committed."}
    must(repo, "commit", "--quiet", "-m", "docs(runs): merge-work run for #%s" % issue, "--", *paths)
    if not has_origin(repo):
        return {"ok": True, "committed": True, "pushed": False, "branch": branch,
                "plain": "The record is committed on %s; there is no git remote to push it to." % branch}
    code, _, err = git(repo, "push", "origin", "HEAD:refs/heads/%s" % branch)
    return {"ok": True, "committed": True, "pushed": code == 0, "branch": branch,
            "plain": None if code == 0 else "The record is committed on %s but the push was refused: %s" % (branch, err[:200])}


def approve(repo, issue_dir, issue):
    """Write the person's yes to this merge on the base. Returns a problem in words, or None."""
    try:
        with open(os.path.join(repo, issue_dir, "context", "merge-work", "run.json"), encoding="utf-8") as fh:
            run = json.load(fh)
    except (OSError, ValueError):
        return None
    said = [s for s in run.get("stops") or [] if s.get("answer") and s.get("on")]
    path = None
    for s in said[-1:]:
        path = approvals.add(os.path.join(repo, issue_dir), {"at": s["on"], "command": "merge-work", "by": s.get("by"), "words": s["answer"]})
    if not path or run.get("evidence") != "off":
        return None
    done = record(repo, os.path.join(issue_dir, approvals.FILE), issue)
    return done.get("plain") if not done["ok"] or not done.get("pushed") and has_origin(repo) else None


def main(argv=None, client=None):
    ap = argparse.ArgumentParser(description="The mechanical steps of merge-work.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "merge"):
        s = sub.add_parser(name)
        s.add_argument("--pr", required=True)
        s.add_argument("--style", choices=tracker.STYLES)
        s.add_argument("--repo", default=".")
        s.add_argument("--config", default=".garura/core/config.yaml")
        if name == "merge":
            s.add_argument("--issue")
            s.add_argument("--issue-dir")
    s = sub.add_parser("status")
    s.add_argument("--issue-dir", required=True)
    s.add_argument("--step", required=True)
    s.add_argument("--set", nargs="*")
    s = sub.add_parser("record")
    s.add_argument("--issue-dir", required=True)
    s.add_argument("--record", required=True)
    s.add_argument("--issue", required=True)
    s.add_argument("--repo", default=".")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "status":
            result = status(a.issue_dir, a.step, a.set)
        elif a.cmd == "record":
            result = record(a.repo, a.record, a.issue)
        else:
            config = tracker.read_config(a.config, root=a.repo)
            client = client or tracker.Tracker(config)
            style = a.style or config["merge_style"]
            result = plan(client, a.pr, style, a.repo) if a.cmd == "plan" else merge(client, a.pr, style, a.issue, a.repo)
            if a.cmd == "merge" and a.issue_dir and result.get("merged"):
                problem = approve(a.repo, a.issue_dir.rstrip("/"), result.get("issue") or a.issue)
                if problem:
                    result["problems"].append(problem)
            result.setdefault("ok", True)
    except (CannotRun, tracker.HostError) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
