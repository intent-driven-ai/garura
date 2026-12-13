#!/usr/bin/env python3
"""Is the pull request ready to merge? merge-work's ready check (S1, S2), by script, never by judgment.

Usage:
    python3 ready_check.py check  --pr <number|branch> [--todo tasks/todo.md] [--repo .] [--config C] [--out F]
    python3 ready_check.py update --pr <number|branch> [--repo .] [--config C]
    python3 ready_check.py wait   --pr <number|branch> [--timeout 1800] [--interval 30] [--config C]

`check` reads the pull request through the shared tracker client and git, and lists every
blocker it finds (S1):
  approval    an approving review-work verdict for the head commit (its comment on the pull
              request), or a person's approval on the host. A verdict on an older commit counts
              only when every later commit is a merge of the base into the branch, or
              changes nothing but the issue's run records (S11).
  verdict     the newest review-work verdict reads "changes requested", or a person requested
              changes: a blocker even when someone else approved.
  checks      the host's checks fail, or are still running. No checks at all is not a blocker.
  conflicts   the host says the branch conflicts with its base.
  pushed      the branch here and the branch on the host point at different commits.
  tasks       an unticked task or checkpoint in tasks/todo.md ("- [ ] Task 3: ...",
              "- [ ] Checkpoint: ..."), or a line written like a task in another form, read by
              the shared reader _shared/tasks.py. A note ("- [ ] owed: ...") is not a task. No
              task list is not a blocker.
  state       the pull request is closed, or a draft.
A branch whose base has moved on is `behind`: not a blocker, but the command runs `update`
and `wait`, then `check` again (S2). A pull request already merged answers `already_merged`.

In a repository with no git remote, or with `platform: local`, the branches here are the ones that
count: nothing is fetched, and `update` merges and skips the push, saying so (S10).

`update` merges the base into the branch (never a rebase) and pushes it, never with force
(S7). A conflict aborts the merge and is reported; nothing is pushed.
`wait` polls the checks until none is running, or the time runs out.

Each prints one line of JSON. Exit 0 ready (or updated, or checks passed), 1 not ready, 2 the
check cannot run (no git, no pull request, the host cannot be read): never read a 2 as a 0.
Python 3, standard library only.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import tracker  # noqa: E402
import tasks as tasklist  # noqa: E402

SLEEP = time.sleep
VERDICT = re.compile(r"(?im)^(?!.*\bqa\b).*\bverdict\b[^\n]*?"
                     r"\b(approved?|approves|changes[ _-]requested|request(?:ed)?[ _-]changes)\b")
MARK = re.compile(r"<!--\s*review-work:verdict\s+([0-9a-fA-F]{7,40})\s*-->")
REVIEW = re.compile(r"(?im)^#+\s*review:\s*(approved?|changes requested)\b")
VERDICT_SHA = re.compile(r"(?i)(?:commit|sha|head)[\s:=`*#]*([0-9a-f]{7,40})\b")


NO_REMOTE = "There is no git remote, so nothing was pulled or pushed and no remote branch was deleted."


class CannotRun(Exception):
    pass


def git(repo, *args):
    """(exit code, stdout, stderr) of one git call. Every git call of merge-work goes through here."""
    try:
        p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    except FileNotFoundError:
        return 127, "", "git is not installed"
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def must(repo, *args):
    code, out, err = git(repo, *args)
    if code != 0:
        raise CannotRun("git %s: %s" % (" ".join(args), err or "failed"))
    return out


def has_origin(repo):
    return "origin" in git(repo, "remote")[1].split()


def hosted(client, repo):
    """True when the pull request lives on a host, so the remote's branches are the ones that
    count; False when it lives here: no git remote, or the local platform (S10)."""
    return getattr(client, "code", None) != "local" and has_origin(repo)


def fetch(client, repo, *branches):
    """Fetch the branches from the host and give the prefix of their refs: "origin/", or "" when
    the branches here are the ones that count."""
    if not hosted(client, repo):
        return ""
    must(repo, "fetch", "--quiet", "origin", *branches)
    return "origin/"


def view(client, ref, tries=3, wait=2):
    """The pull request; while the host has not worked out whether it merges cleanly, read again."""
    pr = client.view_pr(ref)
    for _ in range(tries - 1):
        if not pr or pr["state"] != "open" or pr["mergeable"] != "unknown":
            break
        SLEEP(wait)
        pr = client.view_pr(ref)
    return pr


def newest_verdict(comments):
    """The newest review-work verdict among the comments: {"value", "sha", "at"} or None.
    review-work writes `<!-- review-work:verdict <head> -->` and `## Review: approved` or
    `## Review: changes requested`; a plain "Verdict: approve" line is read too."""
    for c in reversed(comments or []):
        body = c.get("body") or ""
        mark, said = MARK.search(body), REVIEW.search(body)
        if mark and said:
            return {"value": "approve" if said.group(1).lower().startswith("approv") else "changes_requested",
                    "sha": mark.group(1).lower(), "at": c.get("at")}
        m = VERDICT.search(body)
        if not m:
            continue
        word = m.group(1).lower()
        sha = VERDICT_SHA.search(c["body"])
        return {"value": "approve" if word.startswith("approv") else "changes_requested",
                "sha": sha.group(1).lower() if sha else None, "at": c.get("at")}
    return None


def verdict_is_fresh(repo, verdict_sha, head_sha):
    """True when the verdict names the head, or only merges of the base came after it."""
    if not verdict_sha:
        return True, "the verdict names no commit; it is taken as the verdict on the head"
    if head_sha and head_sha.lower().startswith(verdict_sha):
        return True, "the verdict is on the head commit"
    code, out, _ = git(repo, "rev-list", "--first-parent", "--no-merges", "%s..%s" % (verdict_sha, head_sha))
    if code != 0:
        return False, "the verdict names commit %s, which is not on this branch" % verdict_sha
    later = out.split()
    # review-work commits its own run record after it posts the verdict. A run record never ships,
    # so commits that change nothing else leave the approval standing (S11). Anything else does not.
    shipping = [c for c in later if not only_run_records(repo, c)]
    if shipping:
        return False, "the verdict is on %s; %d commit(s) that change more than the run records came after it" \
            % (verdict_sha, len(shipping))
    if later:
        return True, "only run records and merges of the base came after the verdict's commit"
    return True, "only merges of the base came after the verdict's commit"


RUN_RECORD = re.compile(r"^\.garura/project/issues/[^/]+/runs/[^/]+\.md$")


def only_run_records(repo, commit):
    """True when the commit changes at least one file and every file is an issue's run record."""
    code, out, _ = git(repo, "show", "--no-renames", "--name-only", "--format=", commit)
    files = [f for f in out.splitlines() if f.strip()]
    return code == 0 and bool(files) and all(RUN_RECORD.match(f) for f in files)


def open_tasks(todo):
    """The open tasks and checkpoints of tasks/todo.md by their label, and each line written in
    another form; None when there is no task list."""
    if not os.path.isfile(todo):
        return None
    found = tasklist.parse_todo(tasklist.read(todo))
    return [tasklist.label(i) for i in tasklist.open_items(found["items"])] + found["mismatches"]


def is_behind(client, repo, base, head):
    at = fetch(client, repo, base, head)
    code, _, _ = git(repo, "merge-base", "--is-ancestor", at + base, at + head)
    return code != 0


def check(client, ref, repo=".", todo="tasks/todo.md"):
    pr = view(client, ref)
    if not pr:
        raise CannotRun("no pull request for %s" % ref)
    result = {"pr": pr["number"], "url": pr.get("url"), "head": pr["head"], "base": pr["base"],
              "head_sha": pr["head_sha"], "blockers": [], "notes": [], "behind": False,
              "already_merged": pr["state"] == "merged"}
    if pr["state"] == "merged":
        result.update(ready=False, merge_id=pr.get("merge_id"))
        return result
    block = result["blockers"].append
    if pr["state"] != "open":
        block({"kind": "state", "plain": "The pull request is closed."})
    if pr.get("draft"):
        block({"kind": "state", "plain": "The pull request is still a draft."})
    result["behind"] = is_behind(client, repo, pr["base"], pr["head"])  # fetches both, so the verdict's commit is here

    verdict = newest_verdict(pr.get("comments"))
    fresh, why = verdict_is_fresh(repo, verdict["sha"], pr["head_sha"]) if verdict else (False, "")
    result["verdict"] = dict(verdict, fresh=fresh, why=why) if verdict else None
    result["person"] = pr.get("review", "none")
    if verdict and verdict["value"] == "changes_requested":
        block({"kind": "verdict", "plain": "The newest review-work verdict asks for changes."})
    if pr.get("review") == "changes_requested":
        block({"kind": "verdict", "plain": "A reviewer asked for changes on the host."})
    approved = (verdict and verdict["value"] == "approve" and fresh) or pr.get("review") == "approved"
    if not approved:
        plain = "No approving review-work verdict for the head commit and no approval by a person."
        if verdict and verdict["value"] == "approve" and not fresh:
            plain += " The last approval is out of date: %s." % why
        block({"kind": "approval", "plain": plain})

    checks = client.pr_checks(pr["number"])
    result["checks"] = checks
    if checks["state"] == "fail":
        failed = [c["name"] for c in checks["checks"] if c["state"] in ("fail", "failure", "cancel", "error")]
        block({"kind": "checks", "plain": "Checks fail: %s." % (", ".join(failed) or "see the host")})
    elif checks["state"] == "pending":
        block({"kind": "checks", "plain": "Checks are still running."})
    elif checks["state"] == "none":
        result["notes"].append("No checks: %s." % checks["note"] if checks.get("note")
                               else "The host reports no checks for this pull request.")

    if pr["mergeable"] == "no":
        block({"kind": "conflicts", "plain": "The branch conflicts with %s." % pr["base"]})
    elif pr["mergeable"] == "unknown":
        result["notes"].append("The host has not said yet whether the branch merges cleanly.")

    local = must(repo, "rev-parse", "HEAD")
    if pr["head_sha"] and local != pr["head_sha"]:
        block({"kind": "pushed", "plain": "The branch here (%s) and on the host (%s) differ: push or pull first."
               % (local[:7], pr["head_sha"][:7])})

    left = open_tasks(os.path.join(repo, todo))
    if left is None:
        result["notes"].append("There is no %s; no task to tick." % todo)
    elif left:
        block({"kind": "tasks", "plain": "%d task(s) in %s are not ticked: %s" % (len(left), todo, "; ".join(left[:5]))})
    result["ready"] = not result["blockers"] and not result["behind"]
    return result


def update(client, ref, repo="."):
    """Merge the base into the branch and push it, never with force (S2, S7)."""
    pr = client.view_pr(ref)
    if not pr or pr["state"] != "open":
        raise CannotRun("no open pull request for %s" % ref)
    at = fetch(client, repo, pr["base"], pr["head"])
    if must(repo, "rev-parse", "--abbrev-ref", "HEAD") != pr["head"]:
        raise CannotRun("the checkout is not on %s" % pr["head"])
    code, _, err = git(repo, "merge", "--no-edit", at + pr["base"])
    if code != 0:
        git(repo, "merge", "--abort")
        return {"updated": False, "conflict": True,
                "plain": "Merging %s into the branch conflicts; nothing was pushed. %s" % (pr["base"], err[:200])}
    if not has_origin(repo):
        return {"updated": True, "conflict": False, "head_sha": must(repo, "rev-parse", "HEAD"),
                "plain": "There is no git remote, so the updated branch was not pushed."}
    code, _, err = git(repo, "push", "origin", "HEAD:refs/heads/%s" % pr["head"])
    if code != 0:
        return {"updated": False, "conflict": False, "plain": "The push was refused: %s" % err[:200]}
    return {"updated": True, "conflict": False, "head_sha": must(repo, "rev-parse", "HEAD")}


def wait(client, ref, timeout=1800, interval=30):
    """Poll the checks until none is running (S2)."""
    pr = client.view_pr(ref)
    if not pr:
        raise CannotRun("no pull request for %s" % ref)
    waited = 0
    while True:
        checks = client.pr_checks(pr["number"])
        if checks["state"] != "pending" or waited >= timeout:
            return {"state": checks["state"], "waited": waited, "timed_out": checks["state"] == "pending"}
        SLEEP(interval)
        waited += interval


def main(argv=None, client=None):
    ap = argparse.ArgumentParser(description="merge-work's ready check.")
    ap.add_argument("cmd", choices=("check", "update", "wait"))
    ap.add_argument("--pr", required=True)
    ap.add_argument("--todo", default="tasks/todo.md")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--config", default=".garura/core/config.yaml")
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--interval", type=int, default=30)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    client = client or tracker.Tracker(tracker.read_config(a.config, root=a.repo))
    try:
        if a.cmd == "check":
            result = check(client, a.pr, a.repo, a.todo)
            code = 0 if result["ready"] else 1
        elif a.cmd == "update":
            result = update(client, a.pr, a.repo)
            code = 0 if result["updated"] else 1
        else:
            result = wait(client, a.pr, a.timeout, a.interval)
            code = 0 if result["state"] in ("pass", "none") else 1
    except (CannotRun, tracker.HostError) as exc:
        result, code = {"ready": False, "cannot_run": str(exc)}, 2
    text = json.dumps(result)
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(result, indent=2) + "\n")
    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main())
