#!/usr/bin/env python3
"""The mechanical steps of merge-work: what will land, the merge, the tidy-up and the run's status.

Usage:
    python3 merge_run.py plan   --pr <number|branch> [--issue-dir <I>] [--style S] [--repo .] [--config C]
    python3 merge_run.py merge  --pr <number|branch> [--issue N] [--issue-dir <I>] [--style S] [--repo .] [--config C]
    python3 merge_run.py status --issue-dir <I> --step <step> [--set key=value ...]
    python3 merge_run.py record --issue-dir <I> --record <file> --issue N [--repo .]
    python3 merge_run.py page   --issue-dir <I> [--repo .]
    python3 merge_run.py close  --issue-dir <I> --issue N [--repo .] [--config C]

plan    what will land: the pull request, its commits and files against the base, the merge
        style, and the rollback plan (_shared/rollback.py): when to take the change back, the exact command,
        what a revert does not undo and how long it takes (S3, S16). `rollback.page` is the part for the page
        the person approves, `nobody_checked` what the last review says no one looked at and `no_notes` the line that says the issue has no notes (it stops nothing) and `changelog` the line changelog.py wrote, or why there is none (S20); with --issue-dir the whole plan is in <I>/context/merge-work/rollback.md.
merge   (S4, S5, S6, S9)
        0. merges nothing when the newest review holds a must-fix finding no person accepted (S1, S14); when the last
           ready check in <W> (ready-after.json, else ready.json) is missing, did not find the change ready or is of
           another head than the one on the host now (S4); or when the stop is on and run.json holds no yes to the page
           in <W>/stop.md, or the change got new work after that yes (S3);
        1. merges through the shared tracker client with the project's style (config
           merge-work.style; squash when absent), and hands the host the commit that was checked, so a push in
           between lands nothing; a pull request already merged is not merged again (S9);
        2. after a host error, reads the pull request's state again: when it reads merged, the
           run goes on and says it recovered; else it stops with the host's words (S5);
        3. records the real merge commit id from the host, read again until it is there, and
           never an empty one; the rollback command names it (S5);
        4. switches to the base and pulls it (fast-forward only); when the base is checked out
           in another worktree, pulls it there and leaves this one on the new base (S6);
        5. deletes the branch here and on the remote, once the host says merged (S6), and only while all it
           holds is in what was merged: one with later commits is kept and named. The remote branch is left alone
           when the pull request comes from a fork; the base and the default branch are never deleted;
        6. closes the issue when `Closes #n` did not (S6);
        7. with --issue-dir, writes the person's yes, which run_check.py stop recorded, into the issue's
           <evidence>/approvals.md on the base, and commits and pushes it. When a run record follows
           (`evidence` is not off), `record` commits them together;
        8. with --issue-dir, writes the rollback plan with the real merge commit in it, at every value of
           `evidence`: <evidence>/rollback.md on the base, committed and pushed the same way, and one comment
           on the pull request (S16). A re-run writes no second comment.
        No step force-pushes (S7).
        With no git remote the same steps run on the branches here: nothing is fetched, pulled or
        pushed, no remote branch is deleted, and `notes` says so (S10). With `tracker.platform: local` and
        a remote, the base is pushed after the merge, and the remote branch is deleted only when
        that push went through. `notes` also says when the merge style is not the one asked for: a
        local merge does not rebase.
status  writes <checkpoint>/merge-work.json: the step, the time and any key=value given (S8).
page    writes the one page the person approves, <W>/stop-draft.md, from <W>/plan.json and the newest ready check (S3, S13,
        S14, S16), so the command writes none: that the change lands and on which base, in what style, the verdict and the
        checks, what nobody checked, what is owed, and the rollback plan before the open questions. When the review asked
        for changes it says so first, lists each must-fix finding, and says exactly what to type for each way on.
        stop_page.py checks it before it is shown.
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
import issue_id  # noqa: E402
import issue_name  # noqa: E402
import keep_note  # noqa: E402
import places  # noqa: E402
import tracker  # noqa: E402
import where  # noqa: E402
import ready_check  # noqa: E402
from ready_check import CannotRun, NO_REMOTE, ends_of, fetch, has_origin  # noqa: E402
from where import home_of, place_apart, remote_name  # noqa: E402
import review_record as rr  # noqa: E402
import rollback as plans  # noqa: E402
import secret_check  # noqa: E402
import stop_page  # noqa: E402

SLEEP = time.sleep
NO_YES = "the person has not said yes to this merge"
NOBODY = re.compile(r"\bNo one [^\n]+")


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


rollback = plans.command  # the one command that undoes the merge on the base (S3)


def how_of(client, repo, style, merge_id, issue, before=None):
    """What the steps of the rollback plan depend on: how the change lands, and where."""
    remote, place = has_origin(repo), place_apart(repo)
    if place and not issue_name.said(issue, place.home, place):
        issue = None  # the plan stands on the team's request too, where this id means nothing
    return {"command": rollback(style, merge_id, before), "merge_id": merge_id, "issue": issue, "remote": remote,
            "hosted": remote and getattr(client, "code", None) != "local", "repository": place.repository if place else None}


def work_file(issue_dir, name):
    return where.mine(os.path.join(issue_dir, "context", "merge-work", name))


def plan_file(issue_dir):
    """Where the rollback plan is kept: one for each repository the issue lands in."""
    return where.mine(os.path.join(issue_dir, plans.FILE))


def write(path, text):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def nobody_checked(comments):
    """What the newest review says no one looked at, a line each."""
    for c in reversed(comments or []):
        if rr.newest_review([c]):
            return [m.rstrip("*_ .") + "." for m in NOBODY.findall(re.sub(r"<!--.*?-->", "", c["body"], flags=re.S))]
    return []


def plan(client, ref, style, repo=".", issue_dir=None):
    pr = client.view_pr(ref)
    if not pr:
        raise CannotRun("no pull request for %s" % ref)
    ends = ends_of(client, repo, pr)
    style, note = landing_style(client, style)
    span = "%s..%s" % ends
    commits = [l for l in must(repo, "log", "--oneline", "--no-merges", span).splitlines() if l]
    three = "%s...%s" % ends
    files = must(repo, "diff", "--stat", three).splitlines()
    issue = issue_of(pr, None, repo)
    back, how = plans.facts(lambda *a: git(repo, *a), three, pr["base"], home_of(repo), repo), how_of(client, repo, style, None, issue)
    whole = None
    if issue_dir:
        whole = work_file(issue_dir, "rollback.md")
        write(os.path.join(home_of(repo), whole), plans.render(back, how, pr["title"], pr["number"]))
    others = other_repositories(repo)
    closing = client.closing_says(issue, closing_words(pr["base"], "<the merge commit>")) if hasattr(client, "closing_says") and not others else None
    return {"pr": pr["number"], "title": pr["title"], "url": pr.get("url"), "head": pr["head"],
            "base": pr["base"], "head_sha": pr["head_sha"], "style": style, "commits": commits,
            "notes": ([note] if note else []) + ([closing[0]] if closing and not closing[1] else []), "nobody_checked": nobody_checked(pr.get("comments")),
            "repository": how["repository"], "stays_open": stays_open(repo, others),
            "closing": closing[0] if closing else None, "closing_lines": closing[1] if closing else [],
            "no_notes": keep_note.missing_in(home_of(repo), issue_dir) if issue_dir else None,
            "changelog": changelog_said(read_json(os.path.join(home_of(repo), work_file(issue_dir, "changelog.json")))) if issue_dir else None,
            "files": files[:-1], "summary": files[-1].strip() if files else "no change",
            "rollback": {"command": how["command"], "signs": back["signs"], "flags": back["flags"], "time": back["time"],
                         "page": plans.page(back, how), "file": whole}}


def other_repositories(repo):
    """The repositories the issue still waits for beside this one: it closes when the last of them has landed."""
    place = place_apart(repo)
    return [n for n in where.waits(place.home, place.issue_dir) if n != place.repository] if place else []


def stays_open(repo, others):
    return "%s stays open: its work in %s has not landed yet." % (issue_id.shown(place_apart(repo).issue), " and ".join(others)) if others else None


def changelog_said(kept):
    """What the page says of the changelog, and how the person words the line another way (S20)."""
    if not kept or not kept.get("ok"):
        return None
    said = "\"%s\"%s" % (kept["line"][2:], ", under %s" % kept["section"] if kept.get("section") else "") if kept.get("line") else "no line, because %s" % kept["why"]
    if (kept.get("why") or "").endswith("keeps no changelog"):
        return "The changelog: %s." % said
    return "The changelog: %s. To word it another way, type \"changelog: <your words>\"%s." % (
        said, ", or \"no changelog line, because <why>\"" if kept.get("line") else "")


def reread(client, ref, until, tries=3, wait=3):
    pr = client.view_pr(ref)
    for _ in range(tries - 1):
        if pr and until(pr):
            break
        SLEEP(wait)
        pr = client.view_pr(ref)
    return pr


def issue_of(pr, given, repo="."):
    if place_apart(repo):  # its commits and its request may name none
        return issue_id.of_folder(place_apart(repo).issue)
    ids = issue_id.of(repo)
    return ids.value(given) or next(iter(ids.closed(pr.get("body"))), None) or ids.in_branch(pr.get("head"), strict=True)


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
    """Leave this checkout on the base, pulled from the host; without `pull`, the base here is it. The copy of a team's repository stays
    on its branch until it is cleared, and the team's own folder is never touched: only what the host holds is read."""
    if place_apart(repo):
        fetch_only(repo, base)
        return {"on_base": None, "worktree": None, "base_pulled": None, "note": None}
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


def fetch_only(repo, branch):
    must(repo, "fetch", "--quiet", remote_name(repo), "+refs/heads/%s:refs/remotes/%s/%s" % (branch, remote_name(repo), branch))


def local_tip(repo, branch):
    code, out, _ = git(repo, "rev-parse", "--verify", "--quiet", "refs/heads/%s" % branch)
    return out if code == 0 else None


def remote_tip(repo, branch):
    """The commit of the branch on the remote, None when it has none, "unknown" when the remote does not answer."""
    code, out, _ = git(repo, "ls-remote", "--exit-code", "--heads", remote_name(repo), "refs/heads/%s" % branch)
    return out.split()[0] if code == 0 and out else None if code in (0, 2) else "unknown"


def all_landed(repo, tip, merged):
    """True when the merge took every commit of a branch: its tip is the merged head, or one before it."""
    if not merged:
        return False
    for commit in (tip, merged):
        if git(repo, "cat-file", "-e", "%s^{commit}" % commit)[0] != 0:
            git(repo, "fetch", "--quiet", remote_name(repo), commit)
    return tip == merged or git(repo, "merge-base", "--is-ancestor", tip, merged)[0] == 0


def delete_branch(repo, branch, merged, base, on_remote=True):
    """Delete the branch of a merge whose head was `merged`. What holds commits that did not land stays, and
    `kept` says where. The base and the default branch are never deleted. In a team's repository the branch here goes with the copy."""
    if branch in (base, tracker.default_branch(repo)):
        return {"local_deleted": None, "remote_deleted": None, "kept": []}
    kept, tip = [], local_tip(repo, branch) if not place_apart(repo) else None
    if tip and all_landed(repo, tip, merged):
        git(repo, "branch", "-D", branch)
    elif tip:
        kept.append("here")
    if on_remote:
        there = remote_tip(repo, branch)
        if there and there != "unknown":
            git(repo, "fetch", "--quiet", remote_name(repo), "refs/heads/%s" % branch)
            if all_landed(repo, there, merged):
                git(repo, "push", remote_name(repo), "--delete", "refs/heads/%s" % branch)
            else:
                kept.append("on the remote")
        if not place_apart(repo):
            git(repo, "fetch", "--quiet", "--prune", "origin")
    return {"local_deleted": local_tip(repo, branch) is None if not place_apart(repo) else None, "remote_deleted": remote_tip(repo, branch) is None if on_remote else None,
            "kept": kept}


def still_open(number, note):
    said, note = "%s is still open: " % issue_id.shown(number), note or "close it by hand"
    return "Issue %s%s" % (said, note[len(said):] if note.startswith(said) else note)


def closing_words(base, merge_id):
    return "Landed on %s in %s (merge-work)." % (base, merge_id or "the merge")


def close_issue(client, number, merge_id, base):
    """Close the issue of a change that landed. Whatever the tracker says, the merge stands: a failure is a note, never an error (S6)."""
    if number is None:
        return {"issue": None, "closed_by": None, "note": "no issue is named by the pull request or its branch"}
    left = {"issue": number, "closed_by": None}
    try:
        issue = client.view_issue(number)
    except tracker.HostError as exc:
        return dict(left, note=str(exc))
    if issue is None:
        return dict(left, note="issue %s cannot be read" % issue_id.shown(number))
    if issue["state"] == "closed":
        return dict(left, closed_by="host")
    try:
        client.close_issue(number, comment=closing_words(base, merge_id))
    except tracker.Waiting as exc:
        return dict(left, note=str(exc), waits=exc.waits())
    except tracker.HostError as exc:
        try:
            again = client.view_issue(number)
        except tracker.HostError:
            again = None
        if again and again["state"] == "closed":
            return dict(left, closed_by="host")
        return dict(left, note=str(exc))
    return dict(left, closed_by="merge-work")


def landed_span(repo, merge_id, issue_dir, style):
    """(the commits a merge that already landed brought, the commit before it), read from the merge itself."""
    if not merge_id or git(repo, "cat-file", "-e", merge_id)[0] != 0:
        return None, None
    count = 1
    if style == "rebase":
        try:
            with open(os.path.join(home_of(repo), work_file(issue_dir, "plan.json")), encoding="utf-8") as fh:
                count = len(json.load(fh)["commits"]) or 1
        except (OSError, ValueError, KeyError, TypeError):
            return None, None
    before = "%s~%d" % (merge_id, count)
    return "%s..%s" % (before, merge_id), before


def save_rollback(client, repo, issue_dir, pr, facts, how):
    """Keep the rollback plan with its merge commit, in the issue's committed records and on the pull request.
    Returns a problem in words, or None (S16)."""
    path = os.path.join(home_of(repo), plan_file(issue_dir))
    day = datetime.date.today().isoformat()
    try:
        with open(path, encoding="utf-8") as fh:
            there = fh.read()
        if how["merge_id"] and how["merge_id"] in there:
            day = re.search(r"\d{4}-\d\d-\d\d", there).group(0)  # a re-run: the day it landed stays
    except (OSError, AttributeError):
        pass
    text = plans.render(facts, how, pr["title"], pr["number"], day)
    write(path, text)
    if place_apart(repo):  # the team reads it, and it quotes the home's design
        text = places.shown(secret_check.blank("the rollback plan", text), os.path.realpath(home_of(repo)))
    mark = plans.MARK % (how["merge_id"] or "unknown")
    if any(mark in (c.get("body") or "") for c in pr.get("comments") or []):
        return None
    try:
        client.comment_pr(pr["number"], mark + "\n\n" + text)
    except tracker.HostError as exc:
        return "The rollback plan is in %s, and the pull request did not take it: %s" % (plan_file(issue_dir), exc)
    return None


def last_check(repo, issue_dir):
    """What the newest ready check of the run found, or None."""
    found = [os.path.join(home_of(repo), work_file(issue_dir, n)) for n in ("ready.json", "ready-after.json")] if issue_dir else []
    found = [f for f in found if os.path.isfile(f)]
    return read_json(max(found, key=os.path.getmtime)) if found else None


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def said_yes(repo, issue_dir, checked):
    """None when run.json holds the person's yes to this page and to this work, else what is missing, in words."""
    if not issue_dir:
        return NO_YES
    stops = read_json(os.path.join(home_of(repo), work_file(issue_dir, "run.json"))).get("stops") or []
    yes = next((s for s in reversed(stops) if s.get("answer")), None)
    try:
        with open(os.path.join(home_of(repo), work_file(issue_dir, "stop.md")), encoding="utf-8") as fh:
            page = stop_page.digest(fh.read())
    except OSError:
        page = None
    if not yes or page and yes.get("page") and yes["page"] != page:
        return NO_YES
    shown = read_json(os.path.join(home_of(repo), work_file(issue_dir, "ready.json"))).get("head_sha")
    if shown and not ready_check.verdict_is_fresh(repo, shown, checked.get("head_sha"), line=False)[0]:
        return "the change got new work after the person's yes; show the page again"
    return None


def why_not(pr, checked, yes):
    """Why this pull request may not be merged now, in words, or None (S1, S3, S4, S14)."""
    review = rr.newest_review(pr.get("comments"))
    left = rr.not_accepted(review, rr.acceptances(pr.get("comments")), pr["number"])
    if left:
        return "%s must be fixed or accepted by a person first" % ", ".join(f["id"] for f in left)
    if not checked or not checked.get("head_sha"):
        return "there is no ready check of this change; run ready_check.py check first"
    if checked["head_sha"] != pr["head_sha"]:
        return "the change is at commit %s now, pushed after the check, which read %s; check it again" % (
            str(pr["head_sha"])[:7], checked["head_sha"][:7])
    if checked.get("ready") is not True:
        return "the last check found it not ready: %s" % (" ".join(b["plain"] for b in checked.get("blockers") or [])
                                                        or "its base moved on")
    return None if yes is True else yes or NO_YES


def merge(client, ref, style, issue=None, repo=".", issue_dir=None, checked=None, yes=None):
    """`checked` is what the last ready check found. `yes` is True when the person said yes or the stop is off, else
    what is missing, in words."""
    pr = client.view_pr(ref)
    if not pr:
        raise CannotRun("no pull request for %s" % ref)
    head, base = pr["head"], pr["base"]
    origin = has_origin(repo)
    at = fetch(client, repo, base)
    base_before = must(repo, "rev-parse", at + base)
    style, note = landing_style(client, style)
    title, facts = pr["title"], None
    if issue_dir and pr["state"] == "open":  # read now: the branch and its files are gone after the merge
        facts = plans.facts(lambda *a: git(repo, *a), "%s...%s" % ends_of(client, repo, pr), base, home_of(repo), repo)
    out = {"pr": pr["number"], "head": head, "base": base, "style": style, "already_merged": False,
           "recovered": False, "host_error": None, "problems": [],
           "notes": ([note] if note else []) + ([] if origin else [NO_REMOTE])}
    if place_apart(repo) and pr["head"] != where.record(place_apart(repo))["branch"]:
        raise CannotRun("request %s is not of the branch of this work" % pr["number"])
    if not ready_check.lands_this(repo, pr):
        raise CannotRun(ready_check.OLD_REQUEST % pr["number"])
    if pr["state"] == "merged":
        out["already_merged"] = True                                  # S9: never merged twice
    elif pr["state"] != "open":
        raise CannotRun("the pull request is closed without a merge")
    else:
        refused = why_not(pr, checked, yes)
        if refused:
            out.update(ok=False, merged=False, plain="Nothing was merged: %s." % refused.rstrip("."))
            return out
        try:
            client.merge_pr(pr["number"], style, sha=checked["head_sha"])
        except tracker.HostError as exc:
            out["host_error"] = str(exc)
        pr = reread(client, pr["number"], lambda p: p["state"] != "open")  # S5: the state, not the error, decides
        if not pr or pr["state"] != "merged":
            out.update(ok=False, merged=False,
                       plain="The host did not merge the pull request: %s" % (out["host_error"] or "it is still open"))
            return out
        out["recovered"] = out["host_error"] is not None
    out["merged"], merged_head, fork = True, pr.get("head_sha"), pr.get("fork")
    if not pr.get("merge_id"):
        pr = reread(client, pr["number"], lambda p: bool(p.get("merge_id")))
    out["merge_id"] = (pr or {}).get("merge_id")
    if not out["merge_id"]:
        out["problems"].append("The host gave no merge commit id; read it on the pull request and add it to the record.")
    out.update(switch_to_base(repo, base, pull=bool(at)))
    # how it really landed: a merge commit has two parents, also when the host was asked for another style
    parents = git(repo, "rev-list", "--parents", "-n", "1", out["merge_id"])[1].split()[1:] if out["merge_id"] else []
    span, before = landed_span(repo, out["merge_id"], issue_dir or "", style) if out["already_merged"] else (None, base_before)
    out["rollback"] = rollback("merge" if len(parents) > 1 else style, out["merge_id"], before)
    if issue_dir:
        if place_apart(repo):  # known before anything else can fail: a landing nobody remembers is looked for in vain
            where.keep(place_apart(repo), request={"number": pr["number"], "url": pr.get("url")}, landed={"head": merged_head, "merge": out["merge_id"]})
        else:
            where.landed_here(repo, issue_dir, issue_of(pr, issue, repo), out["merge_id"])
        facts = facts or plans.facts(lambda *a: git(repo, *a), span or "no-such-commit", base, home_of(repo), repo)
        how = dict(how_of(client, repo, style, out["merge_id"], issue_of(pr, issue, repo)), command=out["rollback"])
        problem = save_rollback(client, repo, issue_dir, dict(pr, title=title), facts, how)
        out["rollback_plan"] = plan_file(issue_dir)
        if problem:
            out["problems"].append(problem)
    if out.get("note"):
        out["problems"].append(out["note"])
    if out["merge_id"] and git(repo, "merge-base", "--is-ancestor", out["merge_id"], at + base)[0] != 0:
        out["problems"].append("The merge commit %s is not on %s." % (out["merge_id"], at + base))
    if origin and not at:   # merged here: the remote gets the base, or it keeps the branch (S7)
        code, _, err = git(repo, "push", "origin", "refs/heads/%s:refs/heads/%s" % (base, base))
        if code != 0:
            out["problems"].append("The merge is on %s here, but the push was refused: %s" % (base, err[:200]))
            origin = False
    out.update(delete_branch(repo, head, merged_head, base, on_remote=bool(origin) and not fork))
    if out["kept"]:
        out["problems"].append("The branch %s is kept %s, because it holds commits made after the merge that have not landed."
                               % (head, " and ".join(out["kept"])))
    still = [where for where, gone in (("here", out["local_deleted"]), ("on the remote", out["remote_deleted"]))
             if gone is False and where not in out["kept"]]
    if still:
        out["problems"].append("The branch %s is still there %s." % (head, " and ".join(still)))
    out["stays_open"] = stays_open(repo, other_repositories(repo))
    out.update(close_issue(client, issue_of(pr, issue, repo), out["merge_id"], base) if not out["stays_open"] else {"issue": issue_of(pr, issue, repo), "closed_by": None})
    if out["stays_open"]:
        out["notes"].append(out["stays_open"])
    elif out.get("issue") and not out.get("closed_by"):
        out["problems"].append(still_open(out["issue"], out.get("note")))
    out["ok"] = not out["problems"]
    return out


def close(client, repo, issue_dir, issue):
    """The issue again, once what waited was sent (S6): what this run's merge.json says of it is brought up to date."""
    path = os.path.join(home_of(repo), work_file(issue_dir, "merge.json"))
    out = read_json(path)
    if not out or not out.get("merged"):
        raise CannotRun("this run merged nothing, so no issue is closed")
    for name in ("waits", "note", "owed"):
        out.pop(name, None)
    number = issue_id.of(home_of(repo)).value(issue)
    out.update(close_issue(client, number, out.get("merge_id"), out["base"]))
    out["problems"] = [p for p in out.get("problems") or [] if "is still open:" not in p and not p.startswith("The comment on ")]
    if not out["closed_by"]:
        out["problems"].append(still_open(number, out.get("note")))
        owed = client.owed(number, closing_words(out["base"], out.get("merge_id"))) if hasattr(client, "owed") else None
        if owed and not owed.endswith("was not sent."):  # one that waits beside the move is offered with it
            out["owed"] = owed
            out["problems"].append(owed)
    else:
        out["closed_by"] = "merge-work"  # the lines of this run moved it
        out["owed"] = client.owed(number, closing_words(out["base"], out.get("merge_id"))) if hasattr(client, "owed") else None
        out["problems"] += [out["owed"]] if out["owed"] else []
    out["ok"] = not out["problems"]
    write(path, json.dumps(out) + "\n")
    return out


def status(issue_dir, step, pairs=()):
    path = where.mine(os.path.join(places.path("checkpoint", issue_dir=issue_dir), "merge-work.json"))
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


def clear(repo, issue_dir):
    """Remove the copy the work was done in, once it landed. One that holds something unsaved stays, and so does one whose issue is not
    closed yet: the next run finishes from it."""
    place, done = place_apart(repo), read_json(os.path.join(home_of(repo), work_file(issue_dir, "merge.json")))
    if not place:
        return {"ok": True, "cleared": False}
    if not where.record(place)["landed"]:
        return {"ok": False, "cleared": False, "plain": "The copy of %s stays: its work has not landed." % place.repository}
    if done.get("issue") and not done.get("closed_by") and not done.get("stays_open"):
        return {"ok": False, "cleared": False, "plain": "The copy of %s stays until %s is closed. Run /merge-work again then." % (place.repository, issue_id.shown(place.issue))}
    try:
        gone = where.clear(place)
    except where.Stop as exc:
        return {"ok": False, "cleared": False, "plain": str(exc)}
    said = "The copy of %s for %s is gone, and its branch with it." % (place.repository, issue_id.shown(place.issue))
    return {"ok": True, "cleared": True, "plain": said + (" With it went what git did not know: %s." % ", ".join(gone) if gone else "")}


def record_apart(place, record_path, issue):
    """The records of the run, committed in the home on the branch it is on. The home is pushed by the person, as after every command."""
    folder = os.path.join(place.issue_dir, places.in_issue("evidence"))
    paths = [record_path] + [os.path.join(folder, n) for n in (os.path.basename(plan_file(place.issue_dir)), "code/%s.json" % place.repository)] + [os.path.join(place.issue_dir, approvals.FILE)]
    paths = [p for p in dict.fromkeys(paths) if os.path.isfile(os.path.join(place.home, p))]
    secret = secret_check.refusal(place.home, paths)
    if secret:
        return {"ok": False, "committed": False, "plain": "The record was not committed. %s." % secret}
    made = where.commit_home(place, paths, "docs(runs): merge-work run%s" % issue_name.run_of(issue, place.home))
    return {"ok": True, "committed": bool(made), "pushed": False,
            "plain": "The record is committed in Garura's home, and nothing was pushed there." if made else "The record was already committed."}


def record(repo, record_path, issue):
    """Commit the run record on the branch the checkout is on (the base) and push it, no force."""
    if place_apart(repo):
        return record_apart(place_apart(repo), record_path, issue)
    branch = must(repo, "rev-parse", "--abbrev-ref", "HEAD")
    if branch == "HEAD":
        return {"ok": False, "committed": False, "plain": "The checkout is not on a branch; the record stays uncommitted."}
    beside = [os.path.join(os.path.dirname(record_path), os.path.basename(f)) for f in (approvals.FILE, plans.FILE)]
    beside.append(os.path.join(os.path.dirname(record_path), "code", where.ONE_FOLDER + ".json"))
    paths = [record_path] + [p for p in beside if p != record_path and os.path.isfile(os.path.join(repo, p))]
    secret = secret_check.refusal(repo, paths)
    if secret:
        return {"ok": False, "committed": False, "plain": "The record was not committed. %s." % secret}
    must(repo, "add", "--", *paths)
    if git(repo, "diff", "--cached", "--quiet")[0] == 0:
        return {"ok": True, "committed": False, "pushed": False, "plain": "The record was already committed."}
    must(repo, "commit", "--quiet", "-m", "docs(runs): merge-work run%s" % issue_name.run_of(issue, repo), "--", *paths)
    if not has_origin(repo):
        return {"ok": True, "committed": True, "pushed": False, "branch": branch,
                "plain": "The record is committed on %s; there is no git remote to push it to." % branch}
    code, _, err = git(repo, "push", "origin", "HEAD:refs/heads/%s" % branch)
    return {"ok": True, "committed": True, "pushed": code == 0, "branch": branch,
            "plain": None if code == 0 else "The record is committed on %s but the push was refused: %s" % (branch, err[:200])}


def approve(repo, issue_dir, issue):
    """Write the person's yes to this merge on the base, and commit it and the rollback plan when no run
    record follows. Returns a problem in words, or None."""
    try:
        with open(os.path.join(home_of(repo), work_file(issue_dir, "run.json")), encoding="utf-8") as fh:
            run = json.load(fh)
    except (OSError, ValueError):
        run = {}
    said = [s for s in run.get("stops") or [] if s.get("answer") and s.get("on")]
    for s in said[-1:]:
        approvals.add(os.path.join(home_of(repo), issue_dir), {"at": s["on"], "command": "merge-work", "by": s.get("by"), "words": s["answer"]})
    if place_apart(repo):  # at once, at every value of `evidence`: the home must know what landed also when the run breaks off here
        done = record(repo, plan_file(issue_dir), issue)
        return None if done["ok"] else done["plain"]
    if run.get("evidence", "off") != "off":
        return None
    done = record(repo, plan_file(issue_dir), issue)
    return done.get("plain") if not done["ok"] or done["committed"] and not done["pushed"] and has_origin(repo) else None


def page(repo, issue_dir):
    """The page before the merge, from what the scripts found."""
    planned = read_json(os.path.join(home_of(repo), work_file(issue_dir, "plan.json")))
    ready = read_json(os.path.join(home_of(repo), work_file(issue_dir, "ready-after.json"))) or read_json(os.path.join(home_of(repo), work_file(issue_dir, "ready.json")))
    if not planned or not ready:
        raise CannotRun("the page needs plan.json and a ready check of this run")
    must, said = ready.get("must_fix") or [], (ready.get("verdict") or {}).get("value")
    literal, title = stop_page.literal, stop_page.literal(planned["title"])
    into = "%s of %s" % (planned["base"], planned["repository"]) if planned.get("repository") else planned["base"]
    out = ["# Approve: merge \"%s\" into %s" % (title, into), "", "## What you approve"]
    if must:
        ends = any(f.get("needs_end_date") for f in must)
        out += ["The review asked for changes, so this lands only when each finding under \"What the reviewers found\" is fixed or accepted by name.", ""]
        out += ["Two ways on. Fix them: this run ends, then `/fix-work --finding %s` and `/merge-work` again. Or accept them and merge now: "
                "type \"accept %s because <why>%s\"; they stay owed." % (",".join(f["id"] for f in must), ", ".join(f["id"] for f in must),
                                                                       " until <YYYY-MM-DD>" if ends else ""), ""]
    out += ["After your yes, \"%s\" lands on %s as a %s merge of %d commit(s) (%s), the branch is deleted here and on the host%s, and the "
            "issue %s." % (title, into, planned["style"], len(planned.get("commits") or []), planned.get("summary") or "no change",
                           " with the copy it was built in" if planned.get("repository") else "",
                           "stays open for its other repositories" if planned.get("stays_open") else "is closed"),
            "", "The verdict: %s. %s" % ({"approve": "the reviewers approve it", "changes_requested": "the reviewers asked for changes"}.get(said, "none on record"),
                                         "The checks pass." if ready.get("ready") or ready.get("go_on") else "The checks are not all done.")]
    nobody, owed = planned.get("nobody_checked") or [], ready.get("owed") or []
    out += ["", "Nobody checked: %s" % literal(" ".join(nobody)) if nobody else "", "Nothing the depth asks for was left out." if not nobody else ""]
    out += ["Owed: %s" % literal("; ".join(owed)) if owed else "Nothing is owed."]
    out += ["", planned["closing"]] if planned.get("closing") else []
    out += ["", planned["no_notes"]] if planned.get("no_notes") else []
    out += ["", literal(planned["changelog"], links=True)] if planned.get("changelog") else []
    if must:  # a part of its own: a finding often names a file, and what a person approves never does
        out += ["", "## What the reviewers found", ""]
        for f in must:  # the finding on lines of its own, set in, so that a code block or a heading in it stays its own
            out += ["- %s (%s). This is what could happen if it lands as it is:" % (f["id"], f["severity"]), "",
                    literal("\n".join("  " + line if line.strip() else "" for line in f["what"].strip().split("\n"))), ""]
    if planned.get("closing_lines"):  # a part of its own: what a person approves is said in words, never in file names
        out += ["", "## The lines that write to the tracker", "They run in plain sight after the merge, one at a time:", "", "```"] + planned["closing_lines"] + ["```"]
    import stop_page as pages
    out += ["", "## What changed since last time", "First time.", "", "## Assumptions that matter most", "None.", "",
            literal(planned["rollback"]["page"].rstrip(), links=True), "", "## Open questions",
            pages.open_part(os.path.join(home_of(repo), pages.default_questions("merge-work", issue_dir))), "", "## Full files"]
    out += ["- [the pull request](%s)" % planned["url"]] if planned.get("url") and "://" in planned["url"] else []
    out += ["- [the whole rollback plan](%s)" % planned["rollback"]["file"]] if planned["rollback"].get("file") else []
    path = os.path.join(home_of(repo), work_file(issue_dir, "stop-draft.md"))
    write(path, "\n".join(line for n, line in enumerate(out) if line or out[n - 1]) + "\n")
    return {"ok": True, "draft": work_file(issue_dir, "stop-draft.md")}


def config_of(a):
    return where.tracker_config(a.place) if a.place.apart else tracker.read_config(a.config, root=a.repo)


def main(argv=None, client=None):
    ap = argparse.ArgumentParser(description="The mechanical steps of merge-work.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "merge"):
        s = sub.add_parser(name)
        s.add_argument("--pr", required=True)
        s.add_argument("--style", choices=tracker.STYLES)
        where.arguments(s)
        s.add_argument("--config", default=".garura/core/config.yaml")
        if name == "merge":
            s.add_argument("--issue", type=issue_id.typed_text)
    s = sub.add_parser("status")
    s.add_argument("--issue-dir", required=True)
    s.add_argument("--step", required=True)
    s.add_argument("--set", nargs="*")
    for name in ("page", "clear"):
        s = sub.add_parser(name)
        s.add_argument("--issue-dir", required=True)
        where.arguments(s, issue=False)
    s = sub.add_parser("close")
    s.add_argument("--issue-dir", required=True)
    s.add_argument("--issue", type=issue_id.typed_text, required=True)
    where.arguments(s, issue=False)
    s.add_argument("--config", default=".garura/core/config.yaml")
    s = sub.add_parser("record")
    s.add_argument("--issue-dir", required=True)
    s.add_argument("--record", required=True)
    s.add_argument("--issue", type=issue_id.typed_text, required=True)
    where.arguments(s, issue=False)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "status":
            result = status(a.issue_dir, a.step, a.set)
            print(json.dumps(result))
            return 0
        where.folders(a)
        if a.cmd == "record":
            result = record(a.repo, a.record, a.issue)
        elif a.cmd == "page":
            result = page(a.repo, a.issue_dir.rstrip("/"))
        elif a.cmd == "clear":
            result = clear(a.repo, a.issue_dir.rstrip("/"))
        elif a.cmd == "close":
            result = close(client or tracker.Tracker(config_of(a)), a.repo, a.issue_dir.rstrip("/"), a.issue)
        else:
            config = config_of(a)
            client = client or tracker.Tracker(config)
            style = a.style or config["merge_style"]
            folder = a.issue_dir.rstrip("/") if a.issue_dir else None
            if a.cmd == "plan":
                result = plan(client, a.pr, style, a.repo, folder)
            else:
                checked = last_check(a.repo, folder)
                yes = tracker.human_stop(config, "merge-work") == "off" or said_yes(a.repo, folder, checked or {}) or True
                result = merge(client, a.pr, style, a.issue, a.repo, folder, checked, yes)
            if a.cmd == "merge" and folder and result.get("merged"):
                problem = approve(a.repo, folder, result.get("issue") or a.issue)
                if problem:
                    result["problems"].append(problem)
            result.setdefault("ok", True)
    except (CannotRun, tracker.HostError, where.Stop, places.settings.BadSetting) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
