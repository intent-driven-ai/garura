#!/usr/bin/env python3
"""Is the pull request ready to merge? merge-work's ready check (S1, S2), by script, never by judgment.

Usage:
    python3 ready_check.py need   [--pr <number|branch>] [--issue-dir <I>] [--repo .] [--config C] [--out F]
    python3 ready_check.py check  --pr <number|branch> --issue-dir <I> [--todo <specs>/todo.md] [--repo .] [--config C] [--out F]
    python3 ready_check.py update --pr <number|branch> [--repo .] [--config C]
    python3 ready_check.py wait   --pr <number|branch> [--timeout 1800] [--interval 30] [--config C]
    python3 ready_check.py push   --pr <number|branch> [--repo .] [--config C]

`need` says whether the change must be reviewed before it can land (S18). `review` is false when this exact
head is approved, or every must-fix finding of its verdict was accepted, or a person approved it on the host, or
its verdict asks for changes: then `changes` is true, `to_fix` names them, and nothing is reviewed again before
they are fixed. Run records committed after the verdict leave it standing. In every other case, with no pull
request too, `review` is true. `why` says it in plain words. The head is the commit checked out here.

`check` reads the pull request through the shared tracker client and git, and lists every
blocker it finds (S1):
  approval    an approving review-work verdict for the head commit (its comment on the pull
              request), or a person's approval on the host. A verdict on an older commit counts
              only when every later commit is a merge of the base into the branch, or
              changes nothing but the issue's run records or this change's line of the changelog (S11, S20). Only a comment with review-work's mark, from
              someone who may write to the repository, is a verdict; a person's approval counts only for the
              head commit. One that does not count is named under `notes`, with the reason.
  verdict     the newest review-work verdict reads "changes requested" and it holds a must-fix
              finding no person accepted, or a person requested changes: a blocker even when someone
              else approved. A finding a person accepted (accept_findings.py) blocks no longer, until
              its end date; only an acceptance on the pull request counts, never one that is only in a file of the
              branch. `owed` lists each one, and says so when the quality guard was off (S14).
  checks      the host's checks fail, or are still running. No checks at all is not a blocker.
  conflicts   the host says the branch conflicts with its base.
  pushed      the branch here and the branch on the host point at different commits.
  tasks       an unticked task or checkpoint in the issue's <specs>/todo.md ("- [ ] Task 3: ...",
              "- [ ] Checkpoint: ..."), or a line written like a task in another form, read by
              the shared reader _shared/tasks.py. A note ("- [ ] owed: ...") is not a task. No
              task list is not a blocker.
  state       the pull request is closed, or a draft.
`must_fix` names each must-fix finding of the verdict that no one accepted. When they are the only
blockers, the verdict is about the head and the person's stop is on, `needs_acceptance` is true: the
person may accept them by name at the stop, then `check` runs again. `go_on` is true when the pull
request is ready or needs only that. A failing check or a conflict is never accepted away (S14).
A branch whose base has moved on is `behind`: not a blocker, but the command runs `update`
and `wait`, then `check` again (S2). A pull request already merged answers `already_merged`.

In a repository with no git remote, or with `tracker.platform: local`, the branches here are the ones that
count: nothing is fetched, and `update` merges and skips the push, saying so (S10).

`update` merges the base into the branch (never a rebase) and pushes it, never with force
(S7). When each side only added lines to CHANGELOG.md, both stay and there is no conflict (S20); `check` calls such a
branch behind, not in conflict. Any other conflict aborts the merge and is reported; nothing is pushed.
`wait` polls the checks until none is running, or the time runs out.
`push` pushes the branch as it is here to its pull request's branch, never with force, for a branch the check found not
pushed; with no git remote it pushes nothing and says so.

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
sys.path.insert(0, HERE)
import issue_id  # noqa: E402
import review_record as rr  # noqa: E402
import tracker  # noqa: E402
import tasks as tasklist  # noqa: E402
import where  # noqa: E402
from where import home_of, place_apart, remote_name  # noqa: E402
import changelog  # noqa: E402

SLEEP = time.sleep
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
    return remote_name(repo) in git(repo, "remote")[1].split()


def hosted(client, repo):
    """True when the pull request lives on a host, so the remote's branches are the ones that
    count; False when it lives here: no git remote, or the local platform (S10)."""
    return getattr(client, "code", None) != "local" and has_origin(repo)


def fetch(client, repo, *branches):
    """Fetch the branches from the host and give the prefix of their refs: "origin/", or "" when
    the branches here are the ones that count. A team's clone may fetch only some branches by itself, so there each is named in full."""
    if not hosted(client, repo):
        return ""
    remote = remote_name(repo)
    must(repo, "fetch", "--quiet", remote, *(["+refs/heads/%s:refs/remotes/%s/%s" % (b, remote, b) for b in branches] if place_apart(repo) else branches))
    return remote + "/"


def read_settings(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return tracker.parse_config(fh.read())
    except OSError:
        return {}


def view(client, ref, tries=3, wait=2):
    """The pull request; while the host has not worked out whether it merges cleanly, read again."""
    pr = client.view_pr(ref)
    for _ in range(tries - 1):
        if not pr or pr["state"] != "open" or pr["mergeable"] != "unknown":
            break
        SLEEP(wait)
        pr = client.view_pr(ref)
    return pr


newest_verdict = rr.newest_review  # the marked comment, and no other words


def verdict_is_fresh(repo, verdict_sha, head_sha, base=None, line=True):
    """True when the verdict names the head, or only run records, its changelog line and merges of the base came after it (S11, S20)."""
    read = lambda *args: git(repo, *args)[:2]  # noqa: E731
    return rr.is_fresh(read, verdict_sha, head_sha, rr.base_ref(read, base, remote_name(repo)), line)


def open_tasks(todo, repo="."):
    """The open tasks and checkpoints of the task list by their label, and each line written in
    another form; None when there is no task list."""
    if not os.path.isfile(todo):
        return None
    text, place = tasklist.read(todo), place_apart(repo)
    plan = os.path.join(os.path.dirname(todo), tasklist.PLAN)
    if place and os.path.isfile(plan):  # what lands is of one repository
        text = tasklist.part_of(tasklist.read(plan), text, place.repository)[1]
    found = tasklist.parse_todo(text)
    return [tasklist.label(i) for i in tasklist.open_items(found["items"])] + found["mismatches"]


def ends_of(client, repo, pr):
    """The base and the head of the pull request as git names them here, brought up to date. A fork's branch is
    not on this remote, where another branch can have its name, so its head is named by its commit."""
    if not pr.get("fork"):
        at = fetch(client, repo, pr["base"], pr["head"])
        return at + pr["base"], at + pr["head"]
    at = fetch(client, repo, pr["base"])
    if git(repo, "cat-file", "-e", "%s^{commit}" % pr["head_sha"])[0] != 0:
        for ref in ("refs/pull/%s/head", "refs/merge-requests/%s/head"):
            git(repo, "fetch", "--quiet", remote_name(repo), ref % pr["number"])
    return at + pr["base"], pr["head_sha"]


def both_added(repo, ours, theirs):
    """CHANGELOG.md with the lines both sides added, or None when they did more than add lines to it."""
    code, common, _ = git(repo, "merge-base", ours, theirs)
    texts = []
    for ref in (common.strip(), ours, theirs) if code == 0 else ():
        p = subprocess.run(["git", "-C", repo, "show", "%s:%s" % (ref, changelog.FILE)], capture_output=True, text=True)
        texts.append(p.stdout if p.returncode == 0 else None)
    return changelog.both(texts[0] or "", *texts[1:]) if len(texts) == 3 and None not in texts[1:] else None


def only_the_changelog(repo, ours, theirs):
    """True when the two sides conflict in nothing but lines each added to CHANGELOG.md (S20)."""
    code, out, _ = git(repo, "merge-tree", "--write-tree", "--name-only", "--no-messages", ours, theirs)
    return code == 1 and out.splitlines()[1:] == [changelog.FILE] and both_added(repo, ours, theirs) is not None


def is_behind(client, repo, pr):
    base, head = ends_of(client, repo, pr)
    return git(repo, "merge-base", "--is-ancestor", base, head)[0] != 0


def check(client, ref, repo=".", todo=None, issue_dir=None, stop_on=True, settings=None):
    todo = todo or tasklist.todo_of(home_of(repo), issue_dir=issue_dir)
    pr = view(client, ref)
    if not pr:
        raise CannotRun("no pull request for %s" % ref)
    result = {"pr": pr["number"], "url": pr.get("url"), "head": pr["head"], "base": pr["base"],
              "head_sha": pr["head_sha"], "blockers": [], "notes": [], "behind": False,
              "already_merged": pr["state"] == "merged", "go_on": False, "needs_acceptance": False}
    if not lands_this(repo, pr):
        raise CannotRun(OLD_REQUEST % pr["number"])
    if pr["state"] == "merged":
        result.update(ready=False, merge_id=pr.get("merge_id"))
        return result
    block = result["blockers"].append
    if pr["state"] != "open":
        block({"kind": "state", "plain": "The pull request is closed."})
    if pr.get("draft"):
        block({"kind": "state", "plain": "The pull request is still a draft."})
    result["behind"] = is_behind(client, repo, pr)  # fetches both, so the verdict's commit is here

    verdict = newest_verdict(pr.get("comments"))
    fresh, why = verdict_is_fresh(repo, verdict["sha"], pr["head_sha"], pr["base"]) if verdict else (False, "")
    result["verdict"] = {k: verdict[k] for k in ("value", "sha", "at")} if verdict else None
    if verdict:
        result["verdict"].update(fresh=fresh, why=why)
    result["person"] = pr.get("review", "none")
    team = place_apart(repo)
    accepted = rr.acceptances(pr.get("comments"), issue_dir, repository=team and team.repository)
    result["owed"] = [rr.owed_line(r) for r in rr.owed(accepted) if str(r["pr"]) == str(pr["number"])]
    unguarded = rr.guard_off(pr.get("comments"), settings)
    result["owed"] += [unguarded] if unguarded else []
    # what blocks is read from the pull request alone: the record is a file of the branch, whoever wrote the branch
    left_open = rr.not_accepted(verdict, rr.acceptances(pr.get("comments")), pr["number"])
    result["notes"] += rr.not_counted(pr.get("comments"))
    result["must_fix"] = [{"id": f["id"], "severity": f["severity"], "place": rr.place(f), "what": f["what"],
                           "needs_end_date": rr.needs_end_date(f)} for f in left_open]
    asks = bool(left_open) or bool(verdict and verdict["value"] == "changes_requested" and not verdict["data"])
    if asks:
        plain = "The newest review-work verdict asks for changes"
        if left_open:
            plain += ": %s must be fixed or accepted" % ", ".join(f["id"] for f in left_open)
        block({"kind": "verdict", "plain": plain + "."})
    if pr.get("review") == "changes_requested":
        block({"kind": "verdict", "plain": "A reviewer asked for changes on the host."})
    approved = (verdict and fresh) or pr.get("review") == "approved"  # what it asks for is its own blocker
    if not approved:
        plain = "No approving review-work verdict for the head commit and no approval by a person."
        if verdict and not fresh:
            plain += " The last verdict is out of date: %s." % why
        if pr.get("review_note"):
            plain += " An approval on the host does not count: %s." % pr["review_note"]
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

    if pr["mergeable"] == "no" and result["behind"] and only_the_changelog(repo, *ends_of(client, repo, pr)[::-1]):
        result["notes"].append("The branch and %s each added a line to the changelog; bringing the branch up to date keeps both." % pr["base"])
    elif pr["mergeable"] == "no":
        block({"kind": "conflicts", "plain": "The branch conflicts with %s." % pr["base"]})
    elif pr["mergeable"] == "unknown":
        result["notes"].append("The host has not said yet whether the branch merges cleanly.")

    local = must(repo, "rev-parse", "HEAD")
    if pr["head_sha"] and local != pr["head_sha"]:
        block({"kind": "pushed", "plain": "The branch here (%s) and on the host (%s) differ: push or pull first."
               % (local[:7], pr["head_sha"][:7])})

    left = open_tasks(os.path.join(home_of(repo), todo), repo)
    if left is None:
        result["notes"].append("There is no %s; no task to tick." % todo)
    elif left:
        block({"kind": "tasks", "plain": "%d task(s) in %s are not ticked: %s" % (len(left), todo, "; ".join(left[:5]))})
    result["ready"] = not result["blockers"] and not result["behind"]
    kinds = [b["kind"] for b in result["blockers"]]
    result["needs_acceptance"] = bool(left_open) and kinds == ["verdict"] and stop_on and not result["behind"]
    result["go_on"] = result["ready"] or result["needs_acceptance"]
    return result


def need(client, ref, repo=".", issue_dir=None):
    """Must this head be reviewed before it lands? {"review", "changes", "to_fix", "why", "pr", "already_merged"}"""
    head = must(repo, "rev-parse", "HEAD")
    place = place_apart(repo)
    pr = (where.request_of(place, client) if place and not ref else None) or client.view_pr(ref or must(repo, "rev-parse", "--abbrev-ref", "HEAD"))
    issue = os.path.basename((issue_dir or "").rstrip("/"))
    if pr and not lands_this(repo, pr):
        pr = None
    if not pr and not ref and not place and issue_id.of_folder(issue) is not None:  # the branch is gone: a run that only tidies up after a merge
        merged = [p for p in client.find_prs(issue=issue_id.of_folder(issue)) if p["state"] == "merged"]
        pr = client.view_pr(merged[0]["number"]) if merged else None
    out = {"ok": True, "pr": pr["number"] if pr else None, "head": head, "review": True, "changes": False, "to_fix": [],
           "already_merged": bool(pr and pr["state"] == "merged")}
    if out["already_merged"]:
        return dict(out, review=False, why="The change has landed already.")
    if not pr or pr["state"] != "open":
        return dict(out, why="No pull request is open for it yet, so nobody has reviewed it.")
    verdict = newest_verdict(pr.get("comments"))
    fresh, why = verdict_is_fresh(repo, verdict["sha"], head, pr["base"]) if verdict else (False, "")
    if verdict and fresh:
        left = rr.not_accepted(verdict, rr.acceptances(pr.get("comments")), pr["number"])
        if left or verdict["value"] == "changes_requested" and not verdict["data"]:
            return dict(out, review=False, changes=True, to_fix=[f["id"] for f in left], why="The review of this commit asks for changes.")
        return dict(out, review=False, why="A review already approved this exact commit, so it is not reviewed again."
                    if verdict["value"] == "approve" else "Every finding of its review was accepted, so it is not reviewed again.")
    if pr.get("review") == "approved" and pr["head_sha"] == head:
        return dict(out, review=False, why="A person approved this exact commit on the host, so it is not reviewed again.")
    left_out = rr.not_counted(pr.get("comments")) + (["%s." % pr["review_note"]] if pr.get("review_note") else [])
    return dict(out, why=" ".join(["Its last review is out of date: %s." % why if verdict else "Nobody has reviewed it yet."] + left_out))


def lands_this(repo, pr):
    """Is this merged request the landing of what stands here? An issue may go on after a landing, on a branch of the same name, and the
    host then still shows the old request. One folder is always on the branch of its own request."""
    place = place_apart(repo)
    if not place or not pr or pr["state"] != "merged":
        return True
    kept = where.record(place)
    if any(((before or {}).get("request") or {}).get("number") == pr["number"] for before in kept.get("landed_before") or []) or pr.get("head") != kept["branch"]:
        return False
    if not pr.get("head_sha"):
        return False
    if git(repo, "cat-file", "-e", "%s^{commit}" % pr["head_sha"])[0] != 0:
        git(repo, "fetch", "--quiet", remote_name(repo), pr["head_sha"])
    return git(repo, "merge-base", "--is-ancestor", "HEAD", pr["head_sha"])[0] == 0


OLD_REQUEST = "request %s landed other work than what stands in the copy now, so it says nothing about this work. Review this work first"


def update(client, ref, repo="."):
    """Merge the base into the branch and push it, never with force (S2, S7)."""
    pr = client.view_pr(ref)
    if not pr or pr["state"] != "open":
        raise CannotRun("no open pull request for %s" % ref)
    if pr.get("fork"):  # pushing here would make, or move, a branch of this project that only shares the name
        raise CannotRun("the pull request comes from a fork, so merge %s into the branch there" % pr["base"])
    at = fetch(client, repo, pr["base"], pr["head"])
    if must(repo, "rev-parse", "--abbrev-ref", "HEAD") != pr["head"]:
        raise CannotRun("the checkout is not on %s" % pr["head"])
    code, _, err = git(repo, "merge", "--no-edit", at + pr["base"])
    if code != 0 and git(repo, "diff", "--name-only", "--diff-filter=U")[1].split() == [changelog.FILE]:
        kept = both_added(repo, "HEAD", "MERGE_HEAD")
        if kept is not None:
            with open(os.path.join(repo, changelog.FILE), "w", encoding="utf-8") as fh:
                fh.write(kept)
            git(repo, "add", "--", changelog.FILE)
            code, _, err = git(repo, "commit", "--no-edit")
    if code != 0:
        git(repo, "merge", "--abort")
        return {"updated": False, "conflict": True,
                "plain": "Merging %s into the branch conflicts; nothing was pushed. %s" % (pr["base"], err[:200])}
    if not has_origin(repo):
        return {"updated": True, "conflict": False, "head_sha": must(repo, "rev-parse", "HEAD"),
                "plain": "There is no git remote, so the updated branch was not pushed."}
    code, _, err = git(repo, "push", remote_name(repo), "HEAD:refs/heads/%s" % pr["head"])
    if code != 0:
        return {"updated": False, "conflict": False, "plain": "The push was refused: %s" % err[:200]}
    return {"updated": True, "conflict": False, "head_sha": must(repo, "rev-parse", "HEAD")}


def push(client, ref, repo="."):
    """Push the branch as it is here, never with force (S7)."""
    pr = client.view_pr(ref)
    if not pr or pr["state"] != "open":
        raise CannotRun("no open pull request for %s" % ref)
    if must(repo, "rev-parse", "--abbrev-ref", "HEAD") != pr["head"]:
        raise CannotRun("the checkout is not on %s" % pr["head"])
    if not has_origin(repo):
        return {"pushed": False, "plain": "There is no git remote, so nothing was pushed."}
    code, _, err = git(repo, "push", remote_name(repo), "HEAD:refs/heads/%s" % pr["head"])
    return {"pushed": code == 0, **({} if code == 0 else {"plain": "The push was refused: %s" % err[:200]})}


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
    ap.add_argument("cmd", choices=("need", "check", "update", "wait", "push"))
    ap.add_argument("--pr")
    ap.add_argument("--todo")
    where.arguments(ap)
    ap.add_argument("--config", default=".garura/core/config.yaml")
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--interval", type=int, default=30)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if a.cmd != "need" and not a.pr:
        ap.error("--pr is needed")
    try:
        where.folders(a)
        config = where.tracker_config(a.place) if a.place.apart else tracker.read_config(a.config, root=a.repo)
        client = client or tracker.Tracker(config)
        if a.cmd == "need":
            result, code = need(client, a.pr, a.repo, a.issue_dir), 0
        elif a.cmd == "check":
            result = check(client, a.pr, a.repo, a.todo, a.issue_dir, tracker.human_stop(config, "merge-work") == "on",
                           read_settings(a.config))
            code = 0 if result["ready"] else 1
        elif a.cmd == "update":
            result = update(client, a.pr, a.repo)
            code = 0 if result["updated"] else 1
        elif a.cmd == "push":
            result = push(client, a.pr, a.repo)
            code = 0 if result["pushed"] or "plain" in result and "no git remote" in result["plain"] else 1
        else:
            result = wait(client, a.pr, a.timeout, a.interval)
            code = 0 if result["state"] in ("pass", "none") else 1
    except (CannotRun, tracker.HostError, where.Stop, where.settings.BadSetting) as exc:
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
