#!/usr/bin/env python3
"""Nothing is left behind when work lands: which uncommitted files belong to it, and which do not (S17).

Usage (from the project's root; <I> is the issue's folder):
    python3 left_behind.py sort  --issue-dir <I> [--base main] [--out <W>/left.json]
    python3 left_behind.py aside --issue-dir <I> (--files <path> ... | --unsure)
    python3 left_behind.py back  --issue-dir <I>
    python3 left_behind.py check --issue-dir <I> [--out <W>/clean.json]
    python3 left_behind.py ask   --issue-dir <I>
    python3 left_behind.py commit --issue-dir <I> [--files <path> ...] [--ignore <path> ...]

sort   lists every uncommitted and untracked file, ignored ones left out, and puts each in one place:
         secret  it looks like a secret or an environment file, by its name or by what is in it
                 (_shared/secret_check.py). It is never committed: the command names it and stops for the person
         work    it belongs to this work: a file the plan names ("Files likely touched"), a file this branch already
                 changed, a test of either, <product>, <ux>, <arch> (the design, the quality bar, the decision records),
                 the issue's <specs>, CHANGELOG.md,
                 or a committed record of this issue
         unsure  nothing says whose it is. Each has a proposed answer and what it rests on: commit, leave out
                 or ignore
       `groups` puts the files of the work in sensible commits. `ask` is true when a person has to decide.
       What an earlier run had set aside is put back first.
aside  sets the files a person leaves out of this work aside, so the tree is clean for the review and the
       merge: a copy in <W>/aside/, and the tree as the last commit has it. Nothing is lost. --unsure takes
       every file `sort` was not sure about: what the command does when no person is asked (the stop is off).
back   puts them back as they were, at the end of the run, whatever its end. A file that changed meanwhile, by
       the merge or by the person, is not written over: it stays, its copy stays in <W>/aside/, and the answer
       names both places.
check  is the tree clean? `kept` lists what a person left out, which is theirs and is no problem.
ask    writes the question about the files `sort` was not sure about to <W>/files/stop-draft.md, one short paragraph a
       file: what it is, as git sees it, what is proposed and why, and what to type. A script writes it, so the command
       writes nothing; stop_page.py --files checks it.
commit commits the work: one commit for each of the groups `sort` wrote to <W>/left.json, with a message by rule (the documents, the plan,
       a task's code and tests together, named after the task, `fix` on a fix/ branch and `feat` on any other, the
       records), the files the person said to commit (--files) as a group of their own, and a line in .gitignore for each
       file the person said to ignore (--ignore). It stages exactly those files, never all, adds no attribution, pushes
       nothing, and commits nothing when one of them looks like a secret.

It prints one line of JSON. Exit 0 done (check: clean), 1 something needs a person (check: not clean), 2 git
or a file cannot be read. Only `commit` commits, and nothing here deletes.

Running sort again is harmless. After the person answered about the files (<W>/files/answer.json), a sort that
finds nothing they were not asked about says "answered": true and leaves --out as it was.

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
import issue_id  # noqa: E402
import issue_name  # noqa: E402
import places  # noqa: E402
import rollback  # noqa: E402
import secret_check  # noqa: E402
import tasks as tasklist  # noqa: E402
import tracker  # noqa: E402
import where  # noqa: E402
from where import home_of, place_apart  # noqa: E402

MADE = re.compile(r"(^|/)(__pycache__|node_modules|\.pytest_cache|\.mypy_cache|\.ruff_cache|\.venv|venv|dist|build|coverage|htmlcov|target|"
                  r"\.next|\.idea|\.vscode)/|(^|/)(\.DS_Store|Thumbs\.db|\.coverage)$|\.(log|tmp|swp|pyc|bak|orig)$")
DOCUMENTS = tuple(places.top(w) + "/" for w in ("product", "ux", "arch"))  # every product's
DOCUMENT_FILES = ("CHANGELOG.md",)
# a run's own, never committed: the status files, the briefs and each command's working folder
LOCAL = re.compile(r"^%s/[^/]+/(%s|%s|%s/[a-z]+-(work|product|ux|tech)(@[a-z0-9-]+)?)/" % (
    re.escape(places.path("issues")), re.escape(places.in_issue("checkpoint")), re.escape(places.in_issue("briefs")),
    re.escape(places.in_issue("context"))))


class CannotRead(Exception):
    pass


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    if p.returncode:
        raise CannotRead("git %s: %s" % (" ".join(args), p.stderr.strip() or "failed"))
    return p.stdout


def at(root, path):
    """The folder a file stands in: with the code in a repository of its own, what is Garura's is in the home."""
    return home_of(root) if place_apart(root) and path.startswith(".garura/") else root


def changes(repo):
    """{path: "new" | "changed" | "deleted"} of everything not committed. With the code in a repository of its own: all of its copy, and
    of the home only this issue's folder, since other work goes on there."""
    asked = ["status", "--porcelain", "-z", "--untracked-files=all", "--no-renames"]
    team = place_apart(repo)
    out, entries = {}, git(repo, *asked).split("\0")
    if team and where.git(team.home, "rev-parse", "--git-dir")[0] == 0:
        entries += git(team.home, *asked, "--", team.issue_dir).split("\0")
    for entry in entries:
        if len(entry) > 3 and not LOCAL.match(entry[3:]):
            state, path = entry[:2], entry[3:]
            out[path] = "new" if state == "??" or state[0] == "A" else "deleted" if "D" in state else "changed"
    return out


def subject(path):
    """What a test file is named after: tests/test_book.py and book.spec.ts give book."""
    return re.sub(r"(?i)(^test[_-]?|[._-]?(tests?|spec)$)", "", re.sub(r"(\.(test|spec))?\.\w+$", "", os.path.basename(path))).lower()


def planned(root, issue_dir=None):
    """{path or folder the plan names: the task}."""
    out = {}
    for b in tasklist.parse_plan(rollback.read(home_of(root), tasklist.plan_of(home_of(root), issue_dir=issue_dir)) or "")["blocks"]:
        for f in b["files"]:
            out.setdefault(f.split(" ")[0], b["id"])
    return out


def task_of(path, plan):
    for name, task in plan.items():
        if path == name or path.startswith(name.rstrip("/") + "/") or name.endswith("*") and path.startswith(name.rstrip("*")):
            return task
    return None


def place(path, state, own, plan, branch):
    """(the group a file of this work is committed with, its task), or None when nothing says it is."""
    if path.startswith(own + places.in_issue("specs") + "/"):
        return "plan", None
    if path.startswith(own):
        return "records", None
    if path.startswith(DOCUMENTS) or path in DOCUMENT_FILES:
        return "documents", None
    task = task_of(path, plan)
    if task or path in branch:
        return "code", task
    if rollback.TEST.search(path):
        mine = next((p for p in list(plan) + sorted(branch) if not rollback.TEST.search(p) and subject(p) == subject(path)), None)
        if mine:
            return "code", plan.get(mine)
    return None


def proposal(path, plan, branch):
    """The answer to propose for a file nobody can place, and what it rests on."""
    if MADE.search(path):
        return "ignore", "its name is one a tool makes"
    folder = os.path.dirname(path)
    beside = next((p for p in list(plan) + sorted(branch) if folder and os.path.dirname(p) == folder), None)
    if beside:
        return "commit", "it is beside %s, which this work changes" % beside
    return "leave out", "no task names it and nothing this work changes is near it"


def sort(root, issue_dir, base):
    here = git(root, "rev-parse", "--abbrev-ref", "HEAD").strip()
    put = back(root, issue_dir)
    if os.path.exists(os.path.join(home_of(root), left_out_file(issue_dir))):
        os.remove(os.path.join(home_of(root), left_out_file(issue_dir)))  # what an earlier run left out is asked about again
    found = changes(root)
    own = issue_dir.rstrip("/") + "/"
    out = {"ok": True, "ask": False, "branch": here, "secret": [], "work": [], "unsure": [], "groups": [], "answered": False,
           "put_back": put["back"], "stayed": put["stayed"]}
    out.update({"note": put["plain"]} if put["stayed"] else {})
    if not found:
        return out
    if here in (base, "HEAD"):
        return dict(out, ok=False, plain="You are on %s, and these files are not committed: %s. Switch to the branch of the work first."
                    % (here, ", ".join(sorted(found))))
    plan = planned(root, issue_dir)
    ref = next((r for r in ("%s/%s" % (where.remote_name(root), base), base) if subprocess.run(["git", "-C", root, "rev-parse", "--verify", "--quiet", r],
                                                                   capture_output=True).returncode == 0), None)
    branch = set(git(root, "diff", "--name-only", "--no-renames", "-z", "%s...HEAD" % ref).split("\0")) - {""} if ref else set()
    groups, looks_secret = {}, {
        h["file"]: h["why"] for folder in dict.fromkeys(at(root, f) for f in found) for h in secret_check.found(folder, [f for f in found if at(root, f) == folder])}
    for path, state in sorted(found.items()):
        if path in looks_secret:
            out["secret"].append({"file": path, "state": state, "why": looks_secret[path]})
            continue
        mine = place(path, state, own, plan, branch)
        if mine:
            out["work"].append(path)
            groups.setdefault(mine, []).append(path)
        else:
            answer, rests = proposal(path, plan, branch)
            out["unsure"].append({"file": path, "state": state, "answer": answer, "rests_on": rests})
    order = ("documents", "plan", "code", "records")
    out["groups"] = [{"kind": kind, "task": task, "files": files} for (kind, task), files in
                     sorted(groups.items(), key=lambda g: (order.index(g[0][0]), str(g[0][1] or "")))]
    out["ask"] = bool(out["unsure"])
    if out["secret"]:
        out.update(ok=False, plain="Nothing was committed. %s. Move it out of the project or add it to .gitignore, then run this again."
                   % "; ".join("%s looks like a secret: %s" % (s["file"], s["why"]) for s in out["secret"]))
    return out


# --- what a person leaves out -----------------------------------------------------------------------

def own(issue_dir, *names):
    """A file of this run's own, from the home."""
    return where.mine(os.path.join(issue_dir, "context", "merge-work", *names))


def shelf(issue_dir):
    return own(issue_dir, "aside")


def left_out_file(issue_dir):
    """The names a person left out in this run."""
    return own(issue_dir, "left-out.json")


def read_shelf(root, issue_dir):
    try:
        with open(os.path.join(home_of(root), shelf(issue_dir), "list.json"), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return []


def write_shelf(root, issue_dir, rows):
    folder = os.path.join(home_of(root), shelf(issue_dir))
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "list.json"), "w", encoding="utf-8") as fh:
        json.dump(rows, fh, indent=1)
        fh.write("\n")


def blob(root, path, ref="HEAD"):
    """The id git gives a file at a commit, or None when the commit does not hold it."""
    p = subprocess.run(["git", "-C", at(root, path), "rev-parse", "--verify", "--quiet", "%s:%s" % (ref, path)], capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def kept_copy(root, issue_dir, path):
    """A free place on the shelf for a file: a copy an earlier run could not put back is never written over."""
    place, n = os.path.join(shelf(issue_dir), "files", path), 1
    while os.path.lexists(os.path.join(home_of(root), place)):
        n += 1
        place = os.path.join(shelf(issue_dir), "files", "%s.%d" % (path, n))
    return place


def aside(root, issue_dir, files):
    found, rows = changes(root), read_shelf(root, issue_dir)
    strange = [f for f in files if f not in found]
    if strange:
        raise CannotRead("no uncommitted change is in %s" % ", ".join(strange))
    for path in files:
        row = {"file": path, "state": found[path], "was": blob(root, path), "copy": None}
        if found[path] != "deleted":
            row["copy"] = kept_copy(root, issue_dir, path)
            copy = os.path.join(home_of(root), row["copy"])
            os.makedirs(os.path.dirname(copy), exist_ok=True)
            shutil.copy2(os.path.join(at(root, path), path), copy, follow_symlinks=False)
        rows.append(row)
        write_shelf(root, issue_dir, rows)  # the list first, so a run that breaks off here still puts it back
        if blob(root, path):
            git(at(root, path), "checkout", "--quiet", "HEAD", "--", path)
        else:
            subprocess.run(["git", "-C", at(root, path), "rm", "--cached", "--quiet", "--ignore-unmatch", "--", path], capture_output=True)
            os.remove(os.path.join(at(root, path), path))
    return {"ok": True, "aside": files}


def back(root, issue_dir):
    """Put every file back whose place is still as the last commit has it; a file that changed since, in a commit or
    not, is the person's and stays, and so does the copy. {"ok", "back", "stayed", "plain"}"""
    done, stayed, said = [], [], []
    for row in reversed(read_shelf(root, issue_dir)):  # the newest copy of a file first
        path, full = row["file"], os.path.join(at(root, row["file"]), row["file"])
        copy = row.get("copy", os.path.join(shelf(issue_dir), "files", path) if row["state"] != "deleted" else None)
        if row["state"] == "deleted" and not os.path.lexists(full):
            done.append(path)  # it is gone already
        elif blob(root, path) != row["was"] or path in changes(root) or row["was"] is None and os.path.lexists(full):
            stayed.append(row)
            said.append("%s, which stays as it is now. %s" % (path, "Your copy is in %s." % copy if copy
                                                              else "You had deleted it when it was set aside."))
        elif row["state"] == "deleted":
            os.remove(full)
            done.append(path)
        else:
            os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
            if os.path.lexists(full):
                os.remove(full)
            shutil.copy2(os.path.join(home_of(root), copy), full, follow_symlinks=False)
            os.remove(os.path.join(home_of(root), copy))
            done.append(path)
    if done or stayed:
        write_shelf(root, issue_dir, stayed[::-1])
    out = {"ok": not stayed, "back": sorted(done), "stayed": sorted(r["file"] for r in stayed)}
    if stayed:
        out["plain"] = "Not put back, because the file changed meanwhile: %s" % " Also ".join(said)
    return out


def check(root, issue_dir):
    held, found = {r["file"] for r in read_shelf(root, issue_dir)}, changes(root)
    try:
        with open(os.path.join(home_of(root), left_out_file(issue_dir)), encoding="utf-8") as fh:
            kept = set(json.load(fh))
    except (OSError, ValueError):
        kept = set()
    left = sorted(f for f in found if f not in kept)
    out = {"ok": not left, "left": left, "kept": sorted((kept & set(found)) | held)}
    if left:
        out["plain"] = "The tree is not clean: %s." % ", ".join(left)
    return out


def asked_already(root, issue_dir, kept, now):
    """Did the person already answer about every file this sort is not sure about?"""
    answer = os.path.join(home_of(root), own(issue_dir, "files", "answer.json"))
    try:
        with open(kept, encoding="utf-8") as fh:
            before = json.load(fh)
        return os.path.getmtime(answer) >= os.path.getmtime(kept) and before["ok"] and now["ok"] and \
            {u["file"] for u in now["unsure"]} <= {u["file"] for u in before["unsure"]}
    except (OSError, ValueError, KeyError, TypeError):
        return False


def issue_number(issue_dir):
    name = os.path.basename(issue_dir.rstrip("/"))
    return name if issue_id.of_folder(name) is not None else None


def titles(root, issue_dir):
    try:
        return {b["id"]: b["title"] for b in tasklist.parse_plan(rollback.read(home_of(root), tasklist.plan_of(home_of(root), issue_dir=issue_dir)) or "")["blocks"]}
    except (OSError, KeyError):
        return {}


def message(group, issue, kind_of_work, named, team=None):
    tail = " (%s)" % issue if issue else ""
    if group["kind"] == "documents" and team:
        return "docs: the changelog of the work%s" % tail
    if group["kind"] == "documents":
        return "docs: the product model, the design and the changelog of the work%s" % tail
    if group["kind"] == "plan":
        return "docs(plan): the plan and the task list%s" % tail
    if group["kind"] == "records":
        return "docs(runs): the run records%s" % tail
    if group["kind"] == "person":
        return "chore: the files the person put into this work%s" % tail
    if group.get("task"):
        return "%s: task %s, %s%s" % (kind_of_work, group["task"], named.get(group["task"], "the task").rstrip("."), tail)
    return "%s: the rest of the work's code%s" % (kind_of_work, tail)


def commit_work(root, issue_dir, files=(), ignore=()):
    """Commit every group of the work, the files a person put in, and the ignore lines; push nothing."""
    with open(os.path.join(home_of(root), own(issue_dir, "left.json")), encoding="utf-8") as fh:
        found = json.load(fh)  # what sort said, read again: sorting once more would put back what a person set aside
    if not found["ok"]:
        return dict(found, commits=[])
    issue, here = issue_number(issue_dir), found["branch"]
    groups = list(found["groups"]) + ([{"kind": "person", "task": None, "files": list(files)}] if files else [])
    everything = [f for g in groups for f in g["files"]]
    team = place_apart(root)
    codes = [f for f in everything if at(root, f) is root]
    secret = secret_check.refusal(root, codes) or team and secret_check.refusal(team.home, [f for f in everything if f not in codes])
    if secret:
        return {"ok": False, "commits": [], "plain": "Nothing was committed. %s" % secret}
    wrong = team and where.not_the_teams(team, codes)
    if wrong:
        return {"ok": False, "commits": [], "plain": wrong}
    if ignore and os.path.islink(os.path.join(root, ".gitignore")):
        return {"ok": False, "commits": [], "plain": "Nothing was committed. .gitignore is a link to another file, so no line is added to it."}
    began = git(root, "rev-parse", "HEAD").strip()
    kind, named, made = "fix" if here.startswith("fix/") else "feat", titles(root, issue_dir), []
    for group in groups:
        if team and at(root, group["files"][0]) is not root:
            continue
        said = message(group, issue_name.said(issue, home_of(root), team), kind, named, team)
        git(root, "add", "--all", "--", *group["files"])
        git(root, "commit", "-q", "-m", said, "--", *group["files"])
        made.append({"message": said, "files": group["files"]})
    if ignore:
        path = os.path.join(root, ".gitignore")
        before = open(path, encoding="utf-8").read() if os.path.isfile(path) else ""
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(("" if not before or before.endswith("\n") else "\n") + "".join("/%s\n" % f for f in ignore))
        said = "chore: ignore %s%s" % (", ".join(ignore), issue_name.tail(issue, home_of(root), team))
        git(root, "add", "--", ".gitignore")
        git(root, "commit", "-q", "-m", said, "--", ".gitignore")
        made.append({"message": said, "files": [".gitignore"]})
    if team:
        since = [c for c in git(root, "rev-list", "--reverse", "%s..HEAD" % began).split()]
        where.keep(team, commits=since)
        where.leave(team)
        kept = "%s/%s/code/%s.json" % (team.issue_dir, places.in_issue("evidence"), team.repository)  # it knows the commits just made
        for group in [g for g in groups if at(root, g["files"][0]) is not root] + ([{"kind": "records", "files": [kept]}] if since else []):
            said = message(group, issue_name.said(issue, team.home), kind, named)
            if where.commit_home(team, group["files"], said):
                made.append({"message": said, "files": group["files"]})
    return {"ok": True, "commits": made}


WORDS = {"new": "a new file", "changed": "a changed file", "deleted": "a deleted file"}
SAY = {"commit": "commit it", "leave out": "leave it out", "ignore": "ignore it"}


def ask(root, issue_dir):
    """The question about each file nobody can place, one short paragraph a file, as the person reads it."""
    with open(os.path.join(home_of(root), own(issue_dir, "left.json")), encoding="utf-8") as fh:
        left = json.load(fh)
    parts = []
    for u in left.get("unsure") or []:
        full = os.path.join(at(root, u["file"]), u["file"])
        size = ""
        if os.path.isfile(full):
            with open(full, encoding="utf-8", errors="replace") as fh:
                n = sum(1 for _ in fh)
            size = " of %d line%s" % (n, "" if n == 1 else "s")
        parts.append("`%s` is %s%s that no task of this work names. I propose to %s, because %s. Type: commit it, leave it out, or "
                     "ignore it." % (u["file"], WORDS.get(u["state"], "a file"), size, SAY.get(u["answer"], u["answer"]), u["rests_on"]))
    path = os.path.join(home_of(root), own(issue_dir, "files", "stop-draft.md"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n\n".join(parts) + "\n")
    return {"ok": True, "draft": os.path.relpath(path, home_of(root)), "files": [u["file"] for u in left.get("unsure") or []]}


def main(argv=None):
    p = argparse.ArgumentParser(description="Which uncommitted files belong to the work that lands.")
    p.add_argument("do", choices=("sort", "aside", "back", "check", "ask", "commit"))
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--base")
    p.add_argument("--files", nargs="*")
    p.add_argument("--ignore", nargs="*")
    p.add_argument("--unsure", action="store_true")
    where.arguments(p, issue=False)
    p.add_argument("--out")
    a = p.parse_args(argv)
    folder = a.issue_dir.rstrip("/")
    try:
        where.folders(a)
        a.base = a.base or (where.record(a.place)["base"] if a.place.apart else None) or tracker.default_branch(a.repo)
        if a.do == "sort":
            result = sort(a.repo, folder, a.base)
        elif a.do == "aside":
            files = [u["file"] for u in sort(a.repo, folder, a.base)["unsure"]] if a.unsure else a.files or []
            result = aside(a.repo, folder, files)
            names = os.path.join(a.home, left_out_file(folder))
            os.makedirs(os.path.dirname(names), exist_ok=True)
            with open(names, "w", encoding="utf-8") as fh:
                json.dump(files, fh)
        elif a.do == "back":
            result = back(a.repo, folder)
        elif a.do == "ask":
            result = ask(a.repo, folder)
        elif a.do == "commit":
            result = commit_work(a.repo, folder, a.files or [], a.ignore or [])
        else:
            result = check(a.repo, folder)
    except (CannotRead, OSError, KeyError, where.Stop, places.settings.BadSetting) as exc:
        result = {"ok": False, "cannot_run": str(exc), "plain": str(exc)}
    if a.do == "sort" and a.out and "cannot_run" not in result and asked_already(a.repo, folder, a.out, result):
        result["answered"] = True
    elif a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result))
    return 2 if "cannot_run" in result else 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
