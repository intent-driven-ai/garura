#!/usr/bin/env python3
"""Nothing is left behind when work lands: which uncommitted files belong to it, and which do not (S17).

Usage (from the project's root; <I> is the issue's folder):
    python3 left_behind.py sort  --issue-dir <I> [--base main] [--out <W>/left.json]
    python3 left_behind.py aside --issue-dir <I> (--files <path> ... | --unsure)
    python3 left_behind.py back  --issue-dir <I>
    python3 left_behind.py check --issue-dir <I> [--out <W>/clean.json]

sort   lists every uncommitted and untracked file, ignored ones left out, and puts each in one place:
         secret  it looks like a secret or an environment file, by its name or by what is in it. It is never
                 committed: the command names it and stops for the person
         work    it belongs to this work: a file the plan names ("Files likely touched"), a file this branch already
                 changed, a test of either, product/, design/, tasks/, docs/adr/, CONSTRAINTS.md, CHANGELOG.md,
                 or a committed record of this issue
         unsure  nothing says whose it is. Each has a proposed answer and what it rests on: commit, leave out
                 or ignore
       `groups` puts the files of the work in sensible commits. `ask` is true when a person has to decide.
       What an earlier run had set aside is put back first.
aside  sets the files a person leaves out of this work aside, so the tree is clean for the review and the
       merge: a copy in <W>/aside/, and the tree as the last commit has it. Nothing is lost. --unsure takes
       every file `sort` was not sure about: what the command does when no person is asked (the stop is off).
back   puts them back as they were, at the end of the run, whatever its end. A file the merge also changed is
       not written over: its copy stays in <W>/aside/, and the answer says where.
check  is the tree clean? `kept` lists what a person left out, which is theirs and is no problem.

It prints one line of JSON. Exit 0 done (check: clean), 1 something needs a person (check: not clean), 2 git
or a file cannot be read. It commits nothing and deletes nothing.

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
import rollback  # noqa: E402
import tasks as tasklist  # noqa: E402
import tracker  # noqa: E402

SECRET_NAME = re.compile(r"(^|/)(\.env([._-][\w.-]+)?|\.netrc|\.npmrc|\.pypirc|\.htpasswd|id_(rsa|dsa|ecdsa|ed25519)|"
                         r"[^/]*(credentials?|secrets?|service[-_]?account)[^/]*\.(json|ya?ml|txt|ini|toml|env|csv))$|"
                         r"\.(pem|key|p12|pfx|jks|keystore|kdbx)$", re.I)
EXAMPLE = re.compile(r"\.(example|sample|template|dist)$", re.I)
SECRET_TEXT = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\bAKIA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{30,}|\bglpat-[\w-]{20,}|"
                         r"\bxox[abprs]-[\w-]{10,}|\bsk-[A-Za-z0-9_-]{24,}|"
                         r"(?i:\b(?:password|passwd|secret|api[_-]?key|access[_-]?token)\b[\"']?\s*[:=]\s*[\"'][^\"'\s$<{]{12,}[\"'])")
MADE = re.compile(r"(^|/)(__pycache__|node_modules|\.pytest_cache|\.mypy_cache|\.ruff_cache|\.venv|venv|dist|build|coverage|htmlcov|target|"
                  r"\.next|\.idea|\.vscode)/|(^|/)(\.DS_Store|Thumbs\.db|\.coverage)$|\.(log|tmp|swp|pyc|bak|orig)$")
DOCUMENTS = ("product/", "design/", "docs/adr/")
DOCUMENT_FILES = ("CONSTRAINTS.md", "CHANGELOG.md")
LOCAL = re.compile(r"^\.garura/project/issues/[^/]+/(status|briefs|context/[a-z]+-(work|product|ux|tech))/")  # a run's own, never committed
BIG = 1_000_000


class CannotRead(Exception):
    pass


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    if p.returncode:
        raise CannotRead("git %s: %s" % (" ".join(args), p.stderr.strip() or "failed"))
    return p.stdout


def changes(repo):
    """{path: "new" | "changed" | "deleted"} of everything not committed."""
    out, entries = {}, git(repo, "status", "--porcelain", "-z", "--untracked-files=all", "--no-renames").split("\0")
    for entry in entries:
        if len(entry) > 3 and not LOCAL.match(entry[3:]):
            state, path = entry[:2], entry[3:]
            out[path] = "new" if state == "??" or state[0] == "A" else "deleted" if "D" in state else "changed"
    return out


def words_in(repo, path):
    full = os.path.join(repo, path)
    if not os.path.isfile(full) or os.path.getsize(full) > BIG:
        return ""
    with open(full, encoding="utf-8", errors="ignore") as fh:
        return fh.read()


def secret(repo, path, state):
    """Why a file looks like a secret, or None. Nothing of what is in it is ever printed."""
    if SECRET_NAME.search(path) and not EXAMPLE.search(path):
        return "its name is the name of a secret or an environment file"
    if state != "deleted" and SECRET_TEXT.search(words_in(repo, path)):
        return "it holds something that looks like a key or a password"
    return None


def subject(path):
    """What a test file is named after: tests/test_book.py and book.spec.ts give book."""
    return re.sub(r"(?i)(^test[_-]?|[._-]?(tests?|spec)$)", "", re.sub(r"(\.(test|spec))?\.\w+$", "", os.path.basename(path))).lower()


def planned(root):
    """{path or folder the plan names: the task}."""
    out = {}
    for b in tasklist.parse_plan(rollback.read(root, tasklist.PLAN) or "")["blocks"]:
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
    if path.startswith(own):
        return "records", None
    if path.startswith(DOCUMENTS) or path in DOCUMENT_FILES:
        return "documents", None
    if path.startswith("tasks/"):
        return "plan", None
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
    if os.path.exists(os.path.join(root, left_out_file(issue_dir))):
        os.remove(os.path.join(root, left_out_file(issue_dir)))  # what an earlier run left out is asked about again
    found = changes(root)
    own = issue_dir.rstrip("/") + "/"
    out = {"ok": True, "ask": False, "branch": here, "secret": [], "work": [], "unsure": [], "groups": [], "put_back": put["back"]}
    if not found:
        return out
    if here in (base, "HEAD"):
        return dict(out, ok=False, plain="You are on %s, and these files are not committed: %s. Switch to the branch of the work first."
                    % (here, ", ".join(sorted(found))))
    plan = planned(root)
    ref = next((r for r in ("origin/" + base, base) if subprocess.run(["git", "-C", root, "rev-parse", "--verify", "--quiet", r],
                                                                   capture_output=True).returncode == 0), None)
    branch = set(git(root, "diff", "--name-only", "%s...HEAD" % ref).split("\n")) - {""} if ref else set()
    groups = {}
    for path, state in sorted(found.items()):
        why = secret(root, path, state)
        if why:
            out["secret"].append({"file": path, "state": state, "why": why})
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

def shelf(issue_dir):
    return os.path.join(issue_dir, "context", "merge-work", "aside")


def left_out_file(issue_dir):
    """The names a person left out in this run."""
    return os.path.join(issue_dir, "context", "merge-work", "left-out.json")


def read_shelf(root, issue_dir):
    try:
        with open(os.path.join(root, shelf(issue_dir), "list.json"), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return []


def write_shelf(root, issue_dir, rows):
    folder = os.path.join(root, shelf(issue_dir))
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "list.json"), "w", encoding="utf-8") as fh:
        json.dump(rows, fh, indent=1)
        fh.write("\n")


def blob(root, path, ref="HEAD"):
    """The id git gives a file at a commit, or None when the commit does not hold it."""
    p = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "--quiet", "%s:%s" % (ref, path)], capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def aside(root, issue_dir, files):
    found, rows = changes(root), read_shelf(root, issue_dir)
    strange = [f for f in files if f not in found]
    if strange:
        raise CannotRead("no uncommitted change is in %s" % ", ".join(strange))
    for path in files:
        copy = os.path.join(root, shelf(issue_dir), "files", path)
        if found[path] != "deleted":
            os.makedirs(os.path.dirname(copy), exist_ok=True)
            shutil.copy2(os.path.join(root, path), copy)
        rows.append({"file": path, "state": found[path], "was": blob(root, path)})
        write_shelf(root, issue_dir, rows)  # the list first, so a run that breaks off here still puts it back
        if blob(root, path):
            git(root, "checkout", "--quiet", "HEAD", "--", path)
        else:
            subprocess.run(["git", "-C", root, "rm", "--cached", "--quiet", "--ignore-unmatch", "--", path], capture_output=True)
            os.remove(os.path.join(root, path))
    return {"ok": True, "aside": files}


def back(root, issue_dir):
    """Put every file back that can be. {"ok", "back", "stayed", "plain"}"""
    done, stayed = [], []
    for row in read_shelf(root, issue_dir):
        path, full = row["file"], os.path.join(root, row["file"])
        copy = os.path.join(root, shelf(issue_dir), "files", path)
        if blob(root, path) != row["was"] or (row["was"] is None and os.path.exists(full)):
            stayed.append(row)  # the merge, or someone, changed it since
        elif row["state"] == "deleted":
            os.remove(full)
            done.append(path)
        else:
            os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
            shutil.copy2(copy, full)
            os.remove(copy)
            done.append(path)
    if done or stayed:
        write_shelf(root, issue_dir, stayed)
    out = {"ok": not stayed, "back": done, "stayed": [r["file"] for r in stayed]}
    if stayed:
        out["plain"] = "Not put back, because the file changed meanwhile: %s. Your copy is in %s/files." % (", ".join(out["stayed"]), shelf(issue_dir))
    return out


def check(root, issue_dir):
    held, found = {r["file"] for r in read_shelf(root, issue_dir)}, changes(root)
    try:
        with open(os.path.join(root, left_out_file(issue_dir)), encoding="utf-8") as fh:
            kept = set(json.load(fh))
    except (OSError, ValueError):
        kept = set()
    left = sorted(f for f in found if f not in kept)
    out = {"ok": not left, "left": left, "kept": sorted((kept & set(found)) | held)}
    if left:
        out["plain"] = "The tree is not clean: %s." % ", ".join(left)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="Which uncommitted files belong to the work that lands.")
    p.add_argument("do", choices=("sort", "aside", "back", "check"))
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--base")
    p.add_argument("--files", nargs="*")
    p.add_argument("--unsure", action="store_true")
    p.add_argument("--repo", default=".")
    p.add_argument("--out")
    a = p.parse_args(argv)
    folder = a.issue_dir.rstrip("/")
    try:
        a.base = a.base or tracker.default_branch(a.repo)
        if a.do == "sort":
            result = sort(a.repo, folder, a.base)
        elif a.do == "aside":
            files = [u["file"] for u in sort(a.repo, folder, a.base)["unsure"]] if a.unsure else a.files or []
            result = aside(a.repo, folder, files)
            names = os.path.join(a.repo, left_out_file(folder))
            os.makedirs(os.path.dirname(names), exist_ok=True)
            with open(names, "w", encoding="utf-8") as fh:
                json.dump(files, fh)
        elif a.do == "back":
            result = back(a.repo, folder)
        else:
            result = check(a.repo, folder)
    except (CannotRead, OSError, KeyError) as exc:
        result = {"ok": False, "cannot_run": str(exc)}
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result))
    return 2 if "cannot_run" in result else 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
