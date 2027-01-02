#!/usr/bin/env python3
"""Print where the work stands, from the files and the tracker, and write nothing (S1, S6).

Usage:
    python3 view.py current [--issue N] [--repo .] [--config .garura/core/config.yaml] [--json]
    python3 view.py all     [--repo .] [--config .garura/core/config.yaml] [--json]

current  the issue of the typed #n, else of the branch name (feature/<n>-...), else of the plan in
         the branch's <specs>/plan.md: its tasks done and open, its checkpoints, the last run of each command
         (the run records in the issue's <evidence> and the status files in its <checkpoint>),
         its open questions (grounding-questions.md and the plan's Open questions), the pull
         request's state, what a person approved and what they accepted in its review and is still owed
         (S8), where the rollback plan of a merged change is (S9), whether the quality guard was off, and the next command (S5). A command that ran with
         `evidence` off left no run record, and its line says so.
all      every open issue that has a branch (feature/<n>-..., here or on the remote) or a plan:
         its number, title, open tasks, the last command run and the next command (S3). Which
         issues are open comes from one list of the tracker's open issues.

The tasks come from the issue's <specs>/todo.md and <specs>/plan.md (on the issue's branch, or here when
the working tree holds them), read by the shared reader _shared/tasks.py; the places come from _shared/places.py;
a place where the two disagree is shown as a note. The pull request is the branch's; when the
branch is gone (merged and deleted), it is the newest pull request the tracker finds for the
issue, merged ones included. The QA verdict is read from the pull request's comments, then the
issue's, then the validate-work run record.

The next command comes from one fixed table, NEXT, read top to bottom; the first row that holds
gives the command (S2). With nothing to show, the view says so in one plain sentence (S4).
Nothing here writes: no file is opened for writing, git is only read (show, ls-tree, rev-list, for-each-ref,
branch --show-current) and the tracker is only read (view-issue, list-issues, view-pr,
find-prs) (S1). No model builds
the view: the same files and the same tracker answers print the same text (S6). A tracker that
cannot be reached is named on the view, and the rest still prints from the files (S7).

Exit 0 when the view printed (also when it is empty), 2 when the repository cannot be read.
Python 3, standard library only.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import approvals  # noqa: E402
import issue_id  # noqa: E402
import keep_note  # noqa: E402
import learned  # noqa: E402
import places  # noqa: E402
import rollback  # noqa: E402
import review_record as rr  # noqa: E402
import tracker  # noqa: E402
import where  # noqa: E402
import tasks as tasklist  # noqa: E402

COMMANDS = ("specify-product", "design-ux", "design-tech", "shape-work", "build-work", "fix-work",
            "review-work", "merge-work", "validate-work", "learn-work", "view-work")
RUN_NAME = re.compile(r"^(%s)-(\d{8}-\d{4,6})\.md$" % "|".join(COMMANDS))
QA_HEAD = re.compile(r"^##\s+QA verdict for (?:%s|[a-z0-9-]+):\s*(\w+)" % issue_id.ANY, re.M)
QA_RECORD = re.compile(r"Overall verdict:\s*(\w+)")


class CannotRead(Exception):
    pass


# --- the fixed table: which command comes next (S2) -------------------------------------------

def _review(f):
    return (f.get("pr") or {}).get("review")


NEXT = [
    ("no plan", lambda f: not f["has_plan"] and not f.get("fix"), "shape-work",
     "there is no task plan for this issue yet"),
    ("open tasks", lambda f: f["open_tasks"] > 0, "build-work",
     "tasks in the task list are still open"),
    ("no pull request", lambda f: f["pr"] is None, "merge-work",
     "every task is ticked and nothing has landed; it reviews the change and lands it (/review-work reviews it and stops there)"),
    ("closed unmerged", lambda f: f["pr"]["state"] == "closed", "merge-work",
     "the pull request was closed without merging; it is raised and reviewed again before it lands"),
    ("review missing", lambda f: f["pr"]["state"] == "open" and _review(f) in (None, "none", "stale"),
     "merge-work", "the latest commit has no review verdict yet; it is reviewed first, and then it lands"),
    ("findings fixed", lambda f: f["pr"]["state"] == "open" and _review(f) == "fixed", "merge-work",
     "the findings of the last review are fixed; a new review checks them and what changed since, and then it lands"),
    ("changes requested", lambda f: f["pr"]["state"] == "open" and _review(f) == "changes_requested",
     "fix-work", "the review asked for changes; fix them with /fix-work --finding <ids>, or accept one as it is with your "
     "reason: /review-work --accept <ids> --reason \"<why>\" (use build-work instead when it names a task never built)"),
    ("accepted", lambda f: f["pr"]["state"] == "open" and _review(f) == "accepted", "merge-work",
     "a person accepted every finding that still had to be fixed; they stay owed"),
    ("approved", lambda f: f["pr"]["state"] == "open" and _review(f) == "approved", "merge-work",
     "the review approved the pull request"),
    ("merged, no QA verdict", lambda f: f["validate"] is None, "validate-work",
     "the work is merged and has no QA verdict yet"),
    ("merged, QA not run", lambda f: f["validate"] == "skipped" and not f["learned"], "learn-work",
     "the work is merged, and /validate-work ran no check on it because each one is turned off or has nothing to measure"),
    ("merged, QA failed", lambda f: f["validate"] not in ("pass", "skipped"), "fix-work",
     "the QA verdict is not a pass"),
    ("merged and validated", lambda f: not f["learned"], "learn-work",
     "the work is merged and validated; its lessons and sign-off are not recorded yet"),
    ("learned", lambda f: True, None, "the work is merged, validated and learned from; nothing is left"),
]


def next_command(facts):
    """(command, reason, row) from the first row of NEXT that holds. <ids> in a reason are the findings
    still to fix, when the verdict names them."""
    ids = ",".join((facts.get("pr") or {}).get("to_fix") or []) or "<ids>"
    for row, holds, command, reason in NEXT:
        if holds(facts):
            return command, reason.replace("<ids>", ids), row
    raise AssertionError("the last row always holds")


# --- reading the files ----------------------------------------------------------------------

def parse_tasks(todo_text, plan_text=""):
    """(items, mismatches): the tasks and checkpoints of <specs>/todo.md, each {kind, id, title,
    done}, and each place todo.md and plan.md disagree, from the shared reader."""
    plan = tasklist.parse_plan(plan_text) if plan_text else None
    joined = tasklist.join(plan, tasklist.parse_todo(todo_text))
    items = [{k: i[k] for k in ("kind", "id", "title", "done", "repository")} for i in joined["items"]]
    return items, joined["mismatches"]


def open_questions(questions_text, plan_text):
    """Questions still open: entries of grounding-questions.md with no answer (or deferred), and
    the bullets under the plan's Open questions."""
    out = []
    for block in re.split(r"(?m)^- id:", questions_text or "")[1:]:
        q = re.search(r"(?m)^\s+question:\s*\"?(.*?)\"?\s*$", block)
        answer = re.search(r"(?m)^\s+user_answer:\s*(.*?)\s*$", block)
        decision = re.search(r"(?m)^\s+user_decision:\s*(.*?)\s*$", block)
        answered = answer and answer.group(1) not in ("", "null", "~", '""')
        deferred = decision and decision.group(1).strip() == "deferred"
        if q and (not answered or deferred):
            out.append(q.group(1))
    section = re.search(r"(?ms)^## Open questions\s*\n(.*?)(?=^## |\Z)", plan_text or "")
    for line in (section.group(1) if section else "").splitlines():
        m = re.match(r"^\s*[-*]\s+(.*\S)", line)
        if m and not re.match(r"^(none|nothing)\b", m.group(1), re.I):
            out.append(m.group(1))
    return out


def latest_runs(names):
    """The last run record of each command: {command: time}, from file names."""
    out = {}
    for name in names:
        m = RUN_NAME.match(os.path.basename(name))
        if m and m.group(2) > out.get(m.group(1), ""):
            out[m.group(1)] = m.group(2)
    return out


def last_run(runs):
    if not runs:
        return None
    command = max(runs, key=lambda c: (runs[c], c))
    return {"command": command, "time": runs[command]}


def left_to_fix(pr, git, accepted, head):
    """(the must-fix findings no one accepted and no commit fixed, the findings commits fixed since)."""
    found = rr.newest_review(pr.get("comments"))
    if not found or not found["data"]:
        return [], {}
    done = rr.fixed_since(git, found["sha"], head) if git else {}
    return [f["id"] for f in rr.not_accepted(found, accepted, pr.get("number")) if f["id"] not in done], done


def review_state(pr, git=None, accepted=(), head="HEAD"):
    """approved, changes_requested, accepted (a person accepted every must-fix finding), fixed (fix-work
    fixed what was left, and no review has checked it), stale (a verdict for an older commit) or none.
    `git` reads one git answer, for the commits after the verdict; `head` is the issue's branch here,
    which can be ahead of the one on the host."""
    if pr["review"] in ("approved", "changes_requested"):
        return pr["review"]
    found = rr.newest_review(pr.get("comments"))
    if not found:
        return "none"
    if pr["state"] == "open" and rr.must_fix(found):
        left, done = left_to_fix(pr, git, accepted, head)
        if done:
            return "changes_requested" if left else "fixed"
    read = git or (lambda *a: (1, ""))
    if pr.get("head_sha") and pr["state"] == "open" and not rr.is_fresh(read, found["sha"], pr["head_sha"], rr.base_ref(read, pr.get("base")))[0]:
        return "stale"
    if rr.not_accepted(found, accepted, pr.get("number")):
        return "changes_requested"
    if found["value"] == "approve":
        return "approved"
    return "accepted" if found["data"] else "changes_requested"


def qa_left_out(pr):
    """What the last QA verdict says it did not check, or None: a pass is a pass for what was checked."""
    for c in reversed(rr.trusted((pr or {}).get("comments"))):
        body = c.get("body")
        if QA_HEAD.search(body or ""):
            m = re.search(r"(?m)^\*\*Not checked:\*\* (.+)$", body)
            return m.group(1).strip() if m else None
    return None


def qa_from_comments(pr):
    for c in reversed(rr.trusted((pr or {}).get("comments"))):
        m = QA_HEAD.search(c.get("body") or "")
        if m:
            return m.group(1).lower()
    return None


# --- the repository, read only --------------------------------------------------------------

class Repo:
    place = None  # where the code of the issue shown is, when it is in a repository of its own

    def __init__(self, root, run=tracker.default_run):
        self.root, self.run = root, run
        self.ids = issue_id.of(root)

    def git(self, *args):
        code, out, _err = self.run(["git", "-C", self.root] + list(args))
        return out if code == 0 else None

    def answer(self, *args):
        """(exit code, text), as review_record asks git: about the code."""
        if self.place:
            code, out, _err = self.run(["git", "-C", self.place.code or self.place.team] + list(args))
            return (0, out) if code == 0 else (1, "")
        out = self.git(*args)
        return (1, "") if out is None else (0, out)

    def branch(self):
        out = self.git("branch", "--show-current")
        if out is None:
            raise CannotRead("%s is not a git repository" % self.root)
        return out.strip()

    def file(self, path, ref=None):
        if ref:
            return self.git("show", "%s:%s" % (ref, path))
        full = os.path.join(self.root, path)
        try:
            with open(full, encoding="utf-8") as fh:
                return fh.read()
        except OSError:
            return None

    def names(self, folder, ref=None):
        if ref:
            out = self.git("ls-tree", "--name-only", "%s:%s" % (ref, folder))
            return [n for n in (out or "").splitlines() if n]
        try:
            return sorted(os.listdir(os.path.join(self.root, folder)))
        except OSError:
            return []

    def issue_refs(self):
        """{issue: {ref, branch}} for every branch named <kind>/<n>-..., the local one before the
        remote one."""
        out = self.git("for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes") or ""
        found = {}
        for full in sorted(out.split(), key=lambda r: (not r.startswith("refs/heads/"), r)):
            if full.startswith("refs/heads/"):
                branch = full[len("refs/heads/"):]
                ref = branch
            else:
                parts = full[len("refs/remotes/"):].split("/", 1)
                if len(parts) < 2 or parts[1] == "HEAD":
                    continue
                branch, ref = parts[1], "/".join(parts)
            issue = self.ids.in_branch(branch, loose=True)
            if issue is not None and issue not in found:
                found[issue] = {"ref": ref, "branch": branch}
        return found

    def statuses(self, issue):
        folder = places.path("checkpoint", self.root, issue=issue)
        out = {}
        for name in self.names(folder):
            command, repository = where.command_of(name[:-5])
            if name.endswith(".json") and command in COMMANDS:
                key = command if not repository or self.place and repository == self.place.repository else "%s in %s" % (command, repository)
                try:
                    data = json.loads(self.file("%s/%s" % (folder, name)) or "{}")
                    out[key] = "not kept, started %s" % str(data.get("updated") or "")[:16].replace("T", " ") \
                        if data.get("evidence") == "off" else data.get("step")
                except ValueError:
                    out[key] = "unreadable"
        return out


# --- the facts of one issue -----------------------------------------------------------------

def find_pr(client, issue, branch, ids):
    """The branch's pull request; when the branch has none (or is gone), the newest one the
    tracker finds for the issue: an open one first, else a merged one, else the newest."""
    raw = client.view_pr(branch) if ids.in_branch(branch, loose=True) is not None else None
    if raw:
        return raw
    found = client.find_prs(issue=issue)
    pick = next((p for p in found if p["state"] == "open"), None) or \
        next((p for p in found if p["state"] == "merged"), None) or (found[0] if found else None)
    return client.view_pr(pick["number"]) or pick if pick else None


def request_of(repo):
    """The request the home remembers for the issue, read on the host of its repository, or None."""
    if not where.record(repo.place)["request"]:
        return None
    return where.request_of(repo.place, tracker.Tracker(where.tracker_config(repo.place), repo.run))


def code_lines(home, folder):
    """One line for each repository the issue needs."""
    out = []
    for name, data in where.parts(home, folder).items():
        request = data.get("request") or {}
        said = ["on %s" % data["branch"] if data.get("branch") else "not started"] + (["request %s" % (request.get("url") or "number %s" % request["number"])] if request.get("number") else [])
        plan, todo = tasklist.of_place(where.Place(home, None, folder, name))
        left = len(tasklist.open_items(tasklist.parse_todo(todo)["items"])) if todo and len(where.parts(home, folder)) > 1 else 0
        said += ["%d of its tasks open" % left] if left else []
        out.append("%s: %s, %s" % (name, ", ".join(said), "landed" if data.get("landed") else "not landed yet"))
    return out


def place_of(root, issue):
    """The Place of an issue whose code is in a repository of its own, or None. A folder that is wrong is said, never guessed. Of several
    repositories the one this session works in, else the first that has not landed."""
    folder = places.issue_dir(issue, root)
    if not where.setting(root) or not where.parts(root, folder):
        return None
    try:
        first = (where.waits(root, folder) or list(where.parts(root, folder)))[0]
        return where.of_run(root, folder, where.repository_here(root, folder) or first)
    except where.Stop as exc:
        raise CannotRead(str(exc)) from exc


def gather(repo, client, issue, ref=None, branch=None, problems=None, known=None, config=None):
    """Everything the view prints for one issue. `ref` is the branch to read the plan from (None:
    the working tree). `known` is the issue as the all view's list already read it."""
    problems = problems if problems is not None else []
    plan = repo.file(places.path("plan", repo.root, issue=issue), ref)
    todo = repo.file(places.path("todo", repo.root, issue=issue), ref)
    if plan is not None and repo.ids.on_line(plan) not in (None, issue):
        plan, todo = None, None
    items, mismatches = parse_tasks(todo or "", plan or "") if (plan or todo) else ([], [])
    problems.extend("Issue %s: %s" % (issue_id.shown(issue), m) for m in mismatches)
    here = repo.place.repository if repo.place else None
    tasks = [i for i in items if i["kind"] == "task" and tasklist.is_of(i, here)]
    folder = places.issue_dir(issue, repo.root)
    evidence = places.path("evidence", repo.root, issue_dir=folder)
    names = repo.names(evidence) + (repo.names(evidence, ref) if ref else [])
    runs = latest_runs(names)
    record_texts = [repo.file("%s/validate-work-%s.md" % (evidence, runs["validate-work"]), ref)
                    or repo.file("%s/validate-work-%s.md" % (evidence, runs["validate-work"]))] \
        if "validate-work" in runs else []
    title, state, pr, qa, left_out = None, None, None, None, None
    kept = repo.file("%s/%s" % (folder, rr.ACCEPTED)) or (repo.file("%s/%s" % (folder, rr.ACCEPTED), ref) if ref else None)
    accepted = rr.acceptances(text=kept)
    asked = None
    if repo.place and client is not None:  # the request's host is another than the issues' tracker, so each may fail alone
        try:
            asked = request_of(repo)
        except (tracker.HostError, tracker.Unsupported, where.Stop, ValueError, OSError) as exc:
            problems.append("The request of %s could not be read: %s" % (repo.place.repository, exc))
    if client is not None:
        try:
            found = None
            if repo.place:
                try:
                    found = known or client.view_issue(issue)
                except (tracker.HostError, tracker.Unsupported) as exc:
                    problems.append("The tracker could not be reached: %s" % exc)
            else:
                found = known or client.view_issue(issue)
            title = found["title"] if found else None
            state = found["state"] if found else None
            raw = find_pr(client, issue, branch, repo.ids) if not repo.place else asked
            if raw:
                pr = {"number": raw["number"], "state": raw["state"], "url": raw.get("url"),
                      "head_sha": raw.get("head_sha"), "review": raw.get("review"),
                      "comments": raw.get("comments") or []}
                accepted = rr.acceptances(pr["comments"], text=kept)
                head = (where.record(repo.place)["branch"] if repo.place else None) or ref or branch or "HEAD"
                its = rr.acceptances(pr["comments"], text=kept, repository=repo.place.repository) if repo.place else accepted  # two requests may have one number
                pr["review"] = review_state(pr, repo.answer, its, head)
                pr["to_fix"] = left_to_fix(pr, repo.answer, its, head)[0]
            qa, left_out = qa_from_comments(pr), qa_left_out(pr)
            if qa is None and pr and pr["state"] == "merged" and found:
                # validate-work posts on the issue when no pull request is open
                noted = client.view_issue(issue, comments=True)
                qa, left_out = qa_from_comments(noted), qa_left_out(noted)
        except (tracker.HostError, tracker.Unsupported, ValueError, OSError) as exc:
            problems.append("The tracker could not be reached: %s" % exc)
    if qa is None:
        for text in record_texts:
            m = QA_RECORD.search(text or "")
            qa = m.group(1).lower() if m else qa
    unguarded = rr.guard_off(pr["comments"] if pr else (), config)
    given = approvals.read(text=repo.file("%s/%s" % (folder, approvals.FILE)) or (repo.file("%s/%s" % (folder, approvals.FILE), ref) if ref else None) or "")
    # the mark /learn-work leaves in each issue of its run, here or on the branch; a yes given there is not enough, since the run can still stop
    mark = learned.path(repo.root, folder)
    is_learned = repo.file(mark) is not None or ref is not None and repo.file(mark, ref) is not None
    folder_of_fix = os.path.join(repo.root, where.mine(os.path.join(places.path("context", repo.root, issue_dir=folder), "fix-work"), repo.root, here))
    fix = plan is None and ((where.record(repo.place)["branch"] if repo.place else branch) or "").startswith("fix/") and (
        "fix-work" in runs or os.path.isfile(os.path.join(folder_of_fix, "analysis.json")))
    facts = {"has_plan": plan is not None, "fix": fix, "open_tasks": sum(1 for t in tasks if not t["done"]),
             "pr": None if pr is None else {k: pr.get(k) for k in ("number", "state", "review", "url", "to_fix")},
             "validate": qa, "not_checked": left_out, "learned": is_learned}
    command, reason, row = next_command(facts)
    plan_back = where.mine("%s/%s" % (folder, rollback.FILE), repo.root, here)
    questions = open_questions(repo.file(places.path("context", repo.root, issue_dir=folder) + "/grounding-questions.md") or "", plan or "")
    return {"issue": issue, "title": title, "state": state, "branch": branch, "facts": facts,
            "product": places.remembered(repo.root, folder),
            "items": items, "code": code_lines(repo.root, folder) if repo.place else [], "runs": runs, "statuses": repo.statuses(issue), "last_run": last_run(runs),
            "questions": questions, "owed": [rr.owed_line(r) for r in rr.owed(accepted)], "not_checked": [unguarded] if unguarded else [],
            "rollback": plan_back if os.path.basename(plan_back) in names else None, "in_code": here if len(where.parts(repo.root, folder)) > 1 else None,
            "no_notes": no_notes(repo, issue, folder, ref, branch, pr), "approvals": given, "next": command, "why": reason, "row": row}


def no_notes(repo, issue, folder, ref, branch, pr):
    """The line that says nothing was kept (keep_note.missing), once the issue's work has begun: it has a pull request, or
    its branch has a commit the default branch lacks. Notes count here or on the issue's branch."""
    base = tracker.default_branch(repo.root, repo.run)
    head = ref or (branch if repo.ids.in_branch(branch, loose=True) is not None else None)
    begun = pr or head and any((repo.git("rev-list", "--count", "%s..%s" % (b, head)) or "0").strip() != "0" for b in ("origin/" + base, base))
    if not begun:
        return None
    here = keep_note.missing_in(repo.root, folder)
    if not here or not ref:
        return here
    names = [n[len(folder) + 1:] for n in (repo.git("ls-tree", "-r", "--name-only", ref, "--", folder + "/") or "").splitlines()]
    return keep_note.missing(names, repo.file("%s/%s" % (folder, keep_note.QUESTIONS), ref), issue)


# --- the two views --------------------------------------------------------------------------

def current_apart(repo, client, issue=None, config=None):
    """The issue typed, else the one this session works on; the home's branch says nothing about it."""
    problems = []
    if issue is None:
        issue = issue_id.of_folder(places.issue_dir(None, repo.root).rsplit("/", 1)[1])
    if issue is None:
        return {"empty": True, "problems": problems, "plain": "This session works on no issue yet. Type /view-work <issue> for one issue, or /view-work all."}
    repo.place = place_of(repo.root, issue)
    view = gather(repo, client, issue, None, None, problems, config=config)
    view.update(empty=False, problems=problems)
    return view


def all_apart(repo, client, config=None, product=None):
    """Every open issue the home has a plan or a record of code for."""
    problems, rows, open_now = [], [], None
    try:
        open_now = {i["number"]: i for i in client.list_issues()}
    except (tracker.HostError, tracker.Unsupported, ValueError, OSError) as exc:
        problems.append("The tracker could not be reached: %s" % exc)
    issues = places.path("issues", repo.root)
    kept = [i for i in map(issue_id.of_folder, repo.names(issues)) if i is not None and (
        where.parts(repo.root, "%s/%s" % (issues, i)) or repo.file(places.path("plan", repo.root, issue=i)) is not None)]
    for issue in sorted(kept, key=issue_id.order):
        if open_now is not None and issue not in open_now:
            continue
        try:
            repo.place = place_of(repo.root, issue)
        except CannotRead as exc:
            problems.append("Issue %s: %s" % (issue_id.shown(issue), exc))
            continue
        row = gather(repo, client if open_now is not None else None, issue, None, None, problems, known=(open_now or {}).get(issue), config=config)
        if product is None or row["product"] == product:
            rows.append(row)
    if not rows:
        return {"empty": True, "rows": [], "problems": problems, "plain": "No open issue%s has code or a plan yet." % (" of the product %s" % product if product else "")}
    return {"empty": False, "rows": rows, "problems": sorted(set(problems))}


def current(repo, client, issue=None, config=None):
    problems = []
    if where.setting(repo.root):
        return current_apart(repo, client, issue, config)
    branch = repo.branch()
    if issue is None:
        issue = repo.ids.in_branch(branch, loose=True)
    plan_here = repo.file(places.path("plan", repo.root, issue=issue)) or ""
    if issue is None:
        issue = repo.ids.on_line(plan_here)
    if issue is None:
        return {"empty": True, "problems": problems,
                "plain": "There is no current issue: the branch %s holds no plan and its name holds no "
                         "issue number. Type /view-work #<n> for one issue, or /view-work all." % (branch or "(none)")}
    ref, pr_branch = None, branch
    if repo.ids.on_line(plan_here) != issue:
        found = repo.issue_refs().get(issue)
        ref, pr_branch = (found["ref"], found["branch"]) if found else (None, None)
    view = gather(repo, client, issue, ref, pr_branch, problems, config=config)
    view.update(empty=False, problems=problems)
    return view


def all_issues(repo, client, config=None, product=None):
    if where.setting(repo.root):
        return all_apart(repo, client, config, product)
    problems = []
    refs = repo.issue_refs()
    here = repo.ids.on_line(repo.file(places.path("plan", repo.root)))
    if here and here not in refs:
        refs[here] = {"ref": None, "branch": repo.branch()}
    open_now = None
    try:
        open_now = {i["number"]: i for i in client.list_issues()}
    except (tracker.HostError, tracker.Unsupported, ValueError, OSError) as exc:
        problems.append("The tracker could not be reached: %s" % exc)
    rows = []
    for issue in sorted(refs, key=issue_id.order):
        if open_now is not None and issue not in open_now:
            continue   # closed, or not on the tracker: the all view shows open issues only
        info = refs[issue]
        ref = None if info["branch"] == repo.branch() else info["ref"]
        row = gather(repo, client if open_now is not None else None, issue, ref, info["branch"], problems,
                     known=(open_now or {}).get(issue), config=config)
        if product is None or row["product"] == product:
            rows.append(row)
    if not rows:
        return {"empty": True, "rows": [], "problems": problems,
                "plain": ("No open issue of the product %s has a branch or a plan. Start one with /shape-work %s."
                          % (product, product)) if product else "No open issue has a branch or a plan. Start one with /shape-work."}
    return {"empty": False, "rows": rows, "problems": sorted(set(problems))}


# --- printing ------------------------------------------------------------------------------

def _pr_line(facts):
    pr = facts["pr"]
    if pr is None:
        return "Pull request: none open."
    words = {"approved": "approved", "changes_requested": "changes requested", "stale":
             "the review is for an older commit", "none": "no review yet",
             "fixed": "changes requested, and fixed since; not reviewed again yet",
             "accepted": "changes requested, and a person accepted every one left"}
    return "Pull request: #%s, %s, %s." % (pr["number"], pr["state"], words.get(pr["review"], pr["review"]))


def render_current(view):
    if view["empty"]:
        return view["plain"] + "\n"
    f, tasks = view["facts"], [i for i in view["items"] if i["kind"] == "task" and tasklist.is_of(i, view.get("in_code"))]
    done = [t for t in tasks if t["done"]]
    out = ["Issue %s: %s" % (issue_id.shown(view["issue"]), view["title"] or "(title not read)")]
    out += ["Product: %s" % view["product"], ""] if view.get("product") else [""]
    if view["next"]:
        out.append("Next: /%s %s%s, because %s." % (view["next"], issue_id.shown(view["issue"]), " --code " + view["in_code"] if view.get("in_code") else "", view["why"]))
    else:
        out.append("Next: nothing, because %s." % view["why"])
    out += ["", "Tasks: %d done, %d open." % (len(done), len(tasks) - len(done)) if f["has_plan"]
            else "Tasks: none, because a fix has no plan." if f.get("fix") else "Tasks: no plan yet."]
    for i in view["items"]:
        mark = "x" if i["done"] else " "
        name = ("Task %s: %s" % (i["id"], i["title"])) if i["kind"] == "task" else "Checkpoint: %s" % i["title"]
        out.append("  [%s] %s%s" % (mark, name, " (%s)" % i["repository"] if i.get("repository") else ""))
    out += ["", "Code:"] + ["  - %s" % line for line in view["code"]] if view.get("code") else []
    out += ["", _pr_line(f)]
    if view["rollback"]:
        out.append("Rollback plan: %s%s." % (view["rollback"], ", and on the pull request" if f["pr"] else ""))
    out += ["QA verdict: %s." % (f["validate"] or "none yet")] + (
        ["  for what was checked; not checked: %s" % f["not_checked"]] if f.get("not_checked") else []) + ["", "Last run of each command:"]
    if view["runs"]:
        for c in COMMANDS:
            if c in view["runs"]:
                step = view["statuses"].get(c)
                out.append("  %s  %s%s" % (c, view["runs"][c], "" if step in (None, "done") or str(step).startswith("not kept") else " (status: step %s)" % step))
    elif not any(str(s).startswith("not kept") for s in view["statuses"].values()):
        out.append("  none yet.")
    for c, step in sorted(view["statuses"].items()):
        if str(step).startswith("not kept"):
            out.append("  %s  %s: evidence is off, so it has no run record and no step is shown" % (c, step))
        elif c not in view["runs"]:
            out.append("  %s  no run record (status: step %s)" % (c, step))
    if view["no_notes"]:
        out += ["", view["no_notes"]]
    if view["approvals"]:
        out += ["", "Approved:"] + ["  - %s" % line for line in approvals.lines(view["approvals"])]
    if view["owed"]:
        out += ["", "Owed (accepted in the review, not fixed):"] + ["  - %s" % o for o in view["owed"]]
    if view["not_checked"]:
        out += ["", "Not checked, and owed:"] + ["  - %s" % o for o in view["not_checked"]]
    out += ["", "Open questions:"] + (["  - %s" % q for q in view["questions"]] or ["  none."])
    out += [""] + ["Note: %s" % p for p in view["problems"]]
    return "\n".join(out).rstrip() + "\n"


def render_all(view):
    if view["empty"]:
        return view["plain"] + "\n" + "".join("Note: %s\n" % p for p in view["problems"])
    out = ["| Issue | Title | Open tasks | Last command run | Next command |", "|---|---|---|---|---|"]
    for r in view["rows"]:
        last = r["last_run"]
        out.append("| %s | %s | %s | %s | %s |" % (
            issue_id.shown(r["issue"]), (r["title"] or "(title not read)").replace("|", "/"),
            r["facts"]["open_tasks"] if r["facts"]["has_plan"] else "no plan",
            "%s (%s)" % (last["command"], last["time"]) if last else "none",
            "/%s" % r["next"] if r["next"] else "nothing left"))
    out += [""] + ["Note: %s" % p for p in view["problems"]]
    return "\n".join(out).rstrip() + "\n"


def main(argv, run=tracker.default_run):
    p = argparse.ArgumentParser(description="Where the work stands. Writes nothing.")
    p.add_argument("mode", choices=("current", "all"))
    p.add_argument("--issue", type=issue_id.argument)
    p.add_argument("--product")
    p.add_argument("--repo", "--home", default=".")
    p.add_argument("--config", default=".garura/core/config.yaml")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    refused = where.refuse("view-work", a.repo)
    if refused:
        print(json.dumps(refused))
        return 1
    repo = Repo(a.repo, run)
    client = tracker.Tracker(tracker.read_config(os.path.join(a.repo, a.config)), run=run)
    try:
        config = tracker.parse_config(repo.file(a.config) or "")
        view = current(repo, client, a.issue, config) if a.mode == "current" else all_issues(repo, client, config, a.product)
    except CannotRead as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    if a.json:
        print(json.dumps(view, indent=1, default=str))
    else:
        sys.stdout.write(render_current(view) if a.mode == "current" else render_all(view))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
