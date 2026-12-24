#!/usr/bin/env python3
"""The `local` platform of the shared tracker client: issues and pull requests kept as files.

tracker.py calls this when the config's `tracker.platform` is `local`, or names no platform. Nothing
here reaches a host. Not run on its own.

    <issues>/<n>/specs/issue.md       the issue: front matter (number, title, state, labels, type),
                                      then its body
    <issues>/<n>/review/comments.md   its comments, oldest first, each with its time and author
    <issues>/<n>/review/pr.json       a pull request: branch, base, title, body, state, head commit,
                                      merge commit and comments

The folders are the issue's places (places.py): specs/ and review/, as the config names them.

Numbers. An issue takes the next number after the highest folder. Issues and pull requests share
the numbers, as they do on GitHub: the first pull request of issue 12 is number 12, beside the
issue; a second one, opened after the first merged or closed, takes the next number.

Git. These files are the tracker, not the change under review, so git never sees them: the first
write adds them to the repository's own ignore list (.git/info/exclude). A comment on a pull
request would otherwise make a new commit on the branch it reviews. They stay the same on every
branch, and a linked worktree reads and writes the ones of the main folder.

Merging. A merge runs `git merge` in a throwaway worktree on the base branch, and the base moves
only when that worked, so a conflict never touches the person's files. It never forces and never
rewrites a commit.

Python 3, standard library only.
"""
import datetime
import json
import os
import re
import shlex
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import issue_id  # noqa: E402


def issues_folder():
    """The folder of the issues (places.py, imported here so that tracker.py can import this file first)."""
    import places
    return places.path("issues")


# each file of the tracker, and the place inside the issue's folder that holds it
FILES = {"issue.md": "specs", "comments.md": "review", "pr.json": "review"}


def place_of(name):
    """The folder inside an issue's folder that holds one of the tracker's files: specs/ or review/."""
    import places
    return places.in_issue(FILES[name])
ISSUE_IN_BRANCH = re.compile(r"(?:^|/)(\d+)-")
# The same line build-work's run_checks.py reads from the technical design.
TEST_COMMAND = re.compile(r"(?i)test command\W*:?\W*`([^`]+)`")
COMMENT = re.compile(r"(?m)^<!-- comment -->\n\*(\S+), (.*)\*\n\n")
FIELDS = ("number", "title", "state", "labels", "type")
# A merge on a host runs none of the project's git hooks, so a local one runs none either.
QUIET_GIT = ("-c", "core.hooksPath=/dev/null", "-c", "merge.ff=true")


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def landing_style(style):
    """(the style a local merge uses, why it is not the one asked for or None)."""
    if style == "rebase":
        return "merge", ("A local merge does not rebase: a rebase gives every commit a new id, so what lands "
                         "would not be the commits that were reviewed. It lands as a merge commit instead.")
    return style, None


def write_file(path, text):
    """Write whole or not at all."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    part = path + ".part"
    with open(part, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.replace(part, path)


class LocalTracker:
    """Issues and pull requests as files. `error` is the client's HostError, `run` its runner."""

    def __init__(self, root, run, error):
        self.here, self.run, self.error = root or ".", run, error
        self._home = None

    # -- plumbing
    def _git(self, *args, at=None):
        code, out, err = self.run(["git", "-C", at or self.here] + list(args))
        return code, (out or "").strip(), (err or "").strip()

    def _must(self, what, *args, at=None):
        code, out, err = self._git(*args, at=at)
        if code != 0:
            raise self.error("%s: %s" % (what, (err or out or "git failed")[:400]))
        return out

    def _rev(self, branch):
        code, out, _ = self._git("rev-parse", "--verify", "--quiet", "refs/heads/%s^{commit}" % branch)
        return out if code == 0 else None

    def home(self):
        """The project folder that holds the tracker's files: the main folder for a linked worktree."""
        if self._home is None:
            self._home = self.here
            code, common, _ = self._git("rev-parse", "--git-common-dir")
            if code == 0 and os.path.basename(common) == ".git":
                top = os.path.dirname(os.path.normpath(os.path.join(self.here, common)))
                main = os.path.join(top, self._git("rev-parse", "--show-prefix")[1])
                if os.path.isdir(os.path.join(main, ".garura")):
                    self._home = main
        return self._home

    def _path(self, number, name=""):
        if not name:
            return os.path.join(self.home(), issues_folder(), str(number))
        return os.path.join(self.home(), issues_folder(), str(number), place_of(name), name)

    def _url(self, number, name):
        return "/".join((issues_folder(), str(number), place_of(name), name))

    def _numbers(self, name=None):
        """The numbered folders, highest first; with `name`, those that hold that file."""
        found = set()
        for base in {self.home(), self.here}:
            folder = os.path.join(base, issues_folder())
            if os.path.isdir(folder):
                found.update(int(n) for n in os.listdir(folder) if n.isdigit())
        return sorted((n for n in found if not name or os.path.isfile(self._path(n, name))), reverse=True)

    def _claim(self):
        """Make the next number's folder, and give the number."""
        os.makedirs(os.path.join(self.home(), issues_folder()), exist_ok=True)
        number = (self._numbers() or [0])[0] + 1
        while True:
            try:
                os.mkdir(self._path(number))
                return number
            except FileExistsError:   # another run took it
                number += 1

    def _ignore(self):
        """Keep the tracker's files out of git (see the note at the top)."""
        code, path, _ = self._git("rev-parse", "--git-path", "info/exclude")
        if code != 0:
            return
        path = os.path.join(self.here, path)
        lines = ["**/%s" % self._url("*", name) for name in FILES]
        text = ""
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        missing = [l for l in lines if l not in text.splitlines()]
        if missing:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(("" if not text or text.endswith("\n") else "\n")
                         + "# Garura's local tracker: issues, comments and pull requests kept as files\n"
                         + "\n".join(missing) + "\n")

    def _author(self):
        return self._git("config", "user.name")[1] or "local"

    # -- issues
    def _read_issue(self, number):
        try:
            with open(self._path(number, "issue.md"), encoding="utf-8") as fh:
                text = fh.read()
        except OSError:
            return None
        m = re.match(r"---\n(.*?)\n---(?:\n|\Z)(.*)\Z", text, re.S)
        if not m:
            raise self.error("%s has no front matter between two --- lines" % self._url(number, "issue.md"))
        data = {}
        for line in m.group(1).splitlines():
            key, sep, value = line.partition(":")
            if sep:
                data[key.strip()] = self._value(value.strip())
        labels = data.get("labels") or []
        return {"number": int(number), "title": str(data.get("title") or ""),
                "state": "closed" if data.get("state") == "closed" else "open", "body": m.group(2).strip("\n"),
                "url": self._url(number, "issue.md"),
                "labels": [str(l) for l in (labels if isinstance(labels, list) else [labels])],
                "type": data.get("type")}

    @staticmethod
    def _value(text):
        """A front matter value as this file writes it (JSON), or as a person typed it."""
        if text.startswith("[") and text.endswith("]"):
            try:
                return json.loads(text)
            except ValueError:
                return [p.strip().strip("\"'") for p in text[1:-1].split(",") if p.strip()]
        if text in ("", "null", "~"):
            return None
        try:
            return json.loads(text) if text.startswith('"') else text
        except ValueError:
            return text

    def _write_issue(self, issue):
        values = {k: issue[k] if k in ("number", "state") else json.dumps(issue[k], ensure_ascii=False)
                  for k in FIELDS}
        write_file(self._path(issue["number"], "issue.md"), "---\n%s\n---\n\n%s\n" % (
            "\n".join("%s: %s" % (k, values[k]) for k in FIELDS), issue["body"].strip("\n")))

    def _need_issue(self, number):
        issue = self._read_issue(number)
        if not issue:
            raise self.error("there is no local issue #%s" % number)
        return issue

    def view_issue(self, number, comments=False):
        issue = self._read_issue(number)
        if issue and comments:
            issue["comments"] = self._issue_comments(number)
        return issue

    def _issue_comments(self, number):
        try:
            with open(self._path(number, "comments.md"), encoding="utf-8") as fh:
                parts = COMMENT.split(fh.read())
        except OSError:
            return []
        return [{"author": parts[i + 1], "at": parts[i],
                 "body": re.sub(r"(?m)^\\(\\*<!-- comment -->)", r"\1", parts[i + 2].strip("\n"))}
                for i in range(1, len(parts), 3)]

    def list_issues(self, label=None, limit=100):
        found = [self._read_issue(n) for n in self._numbers("issue.md")]
        return [i for i in found if i["state"] == "open" and (not label or label in i["labels"])][:limit]

    def latest(self, limit=30):
        """(the open issues, the ones closed lately), newest first. An issue file says no time: it closed when it was last written."""
        found = [self._read_issue(n) for n in self._numbers("issue.md")]
        done = []
        for i in (i for i in found if i["state"] == "closed"):
            at = datetime.datetime.fromtimestamp(os.path.getmtime(self._path(i["number"], "issue.md")), datetime.timezone.utc)
            done.append({"number": i["number"], "title": i["title"], "kind": "issue", "names": [],
                         "at": at.strftime("%Y-%m-%dT%H:%M:%SZ"), "body": i["body"], "url": i["url"]})
        opened = sorted((i for i in found if i["state"] == "open"), key=lambda i: -i["number"])
        return opened[:limit], sorted(done, key=lambda d: d["at"], reverse=True)[:limit]

    def find_issues(self, query, limit=30):
        """The open issues that share a word with the query, the most shared words first."""
        words = set(re.findall(r"\w{3,}", query.lower()))
        scored = [(len(words & set(re.findall(r"\w{3,}", (i["title"] + " " + i["body"]).lower()))), i)
                  for i in self.list_issues(limit=None)]
        return [i for score, i in sorted(scored, key=lambda s: -s[0]) if score][:limit]

    def create_issue(self, title, body, kind=None, labels=()):
        self._ignore()
        number = self._claim()
        self._write_issue({"number": number, "title": " ".join(title.split()), "state": "open",
                           "labels": [l for l in labels if l], "type": kind, "body": body or ""})
        return self._read_issue(number)

    def comment_issue(self, number, body):
        self._need_issue(number)
        self._ignore()
        safe = re.sub(r"(?m)^(\\*<!-- comment -->)", r"\\\1", body.strip("\n"))
        os.makedirs(os.path.dirname(self._path(number, "comments.md")), exist_ok=True)
        with open(self._path(number, "comments.md"), "a", encoding="utf-8") as fh:
            fh.write("<!-- comment -->\n*%s, %s*\n\n%s\n\n" % (now(), self._author(), safe))

    def edit_issue_body(self, number, body):
        self._write_issue(dict(self._need_issue(number), body=body))

    def close_issue(self, number, comment=None):
        issue = self._need_issue(number)
        if comment:
            self.comment_issue(number, comment)
        self._write_issue(dict(issue, state="closed"))

    # -- pull requests
    def _read_pr(self, number):
        try:
            with open(self._path(number, "pr.json"), encoding="utf-8") as fh:
                return json.load(fh)
        except OSError:
            return None
        except ValueError as exc:
            raise self.error("%s cannot be read: %s" % (self._url(number, "pr.json"), exc)) from exc

    def _write_pr(self, rec):
        write_file(self._path(rec["number"], "pr.json"), json.dumps(rec, indent=2, ensure_ascii=False) + "\n")

    def _need_pr(self, number):
        rec = self._read_pr(number)
        if not rec:
            raise self.error("there is no local pull request #%s" % number)
        return rec

    def _prs(self):
        return [self._read_pr(n) for n in self._numbers("pr.json")]

    def _mergeable(self, base, head):
        b, h = self._rev(base), self._rev(head)
        if not b or not h:
            return "unknown"
        if self._git("merge-base", "--is-ancestor", b, h)[0] == 0:
            return "yes"
        # git 2.38 or later; it merges in memory and touches no file, branch or index
        return {0: "yes", 1: "no"}.get(self._git("merge-tree", "--write-tree", b, h)[0], "unknown")

    def _view(self, rec):
        is_open = rec["state"] == "open"
        return {"number": rec["number"], "title": rec["title"], "body": rec["body"],
                "url": self._url(rec["number"], "pr.json"), "state": rec["state"], "draft": bool(rec.get("draft")),
                "head": rec["branch"], "base": rec["base"],
                "head_sha": (self._rev(rec["branch"]) if is_open else None) or rec["head_commit"],
                "mergeable": self._mergeable(rec["base"], rec["branch"]) if is_open else "unknown",
                "review": "none", "merge_id": rec.get("merge_commit"), "comments": list(rec.get("comments") or [])}

    def _current_branch(self):
        return self._git("branch", "--show-current")[1]

    def open_pr(self, head, base, title, body, draft=False):
        head = head or self._current_branch()
        sha = self._rev(head) if head else None
        if not sha:
            raise self.error("the branch %s is not in this repository" % (head or "(none checked out)"))
        if head == base or not self._rev(base):
            raise self.error("a pull request needs a base branch other than its own; %s is %s" % (
                base, "the branch itself" if head == base else "not in this repository"))
        prs = self._prs()
        there = next((p for p in prs if p["branch"] == head and p["state"] == "open"), None)
        if there:
            raise self.error("pull request #%s is already open for %s" % (there["number"], head))
        numbers = issue_id.Ids()  # a pull request here is always a number
        m = ISSUE_IN_BRANCH.search(head)
        number = int(m.group(1)) if m else next(iter(numbers.closed(body)), None)
        if number is None or self._read_pr(number):
            number = self._claim()
        self._ignore()
        os.makedirs(self._path(number), exist_ok=True)
        self._write_pr({"number": number, "branch": head, "base": base, "title": title, "body": body or "",
                        "state": "open", "draft": bool(draft), "head_commit": sha, "merge_commit": None,
                        "opened": now(), "comments": []})
        return {"number": number, "url": self._url(number, "pr.json"), "head": head, "base": base}

    def update_pr(self, number, title=None, body=None):
        rec = self._need_pr(number)
        rec["title"] = title or rec["title"]
        rec["body"] = rec["body"] if body is None else body
        if rec["state"] == "open":
            rec["head_commit"] = self._rev(rec["branch"]) or rec["head_commit"]
        self._write_pr(rec)

    def view_pr(self, ref=None):
        """By number, or by branch: its open pull request, else its newest."""
        ref = str(ref) if ref else self._current_branch()
        if ref.isdigit():
            rec = self._read_pr(ref)
        else:
            own = [p for p in self._prs() if p["branch"] == ref]
            rec = next((p for p in own if p["state"] == "open"), own[0] if own else None)
        return self._view(rec) if rec else None

    def find_prs(self, branch=None):
        return [dict(self._view(p), comments=[]) for p in self._prs() if branch is None or p["branch"] == branch]

    def comment_pr(self, number, body):
        rec = self._need_pr(number)
        rec.setdefault("comments", []).append({"author": self._author(), "body": body, "at": now()})
        self._write_pr(rec)

    def pr_checks(self, number):
        """The project's own test command (the technical design, <arch>/DESIGN.md, names it), run here on the pull
        request's head. A pass is kept with the commit it was for and not run again."""
        rec = self._need_pr(number)
        import places
        design = places.path("design", self.here)
        try:
            with open(os.path.join(self.here, design), encoding="utf-8") as fh:
                m = TEST_COMMAND.search(fh.read())
        except OSError:
            m = None
        if not m:
            return {"state": "none", "checks": [], "note": "none configured: %s names no test command" % design}
        command, head = m.group(1).strip(), self._view(rec)["head_sha"]
        if self._git("rev-parse", "HEAD")[1] != head:
            return {"state": "fail", "checks": [{"name": "tests not run, because the checkout is not on %s"
                                                 % rec["branch"], "state": "fail"}]}
        if rec.get("checked") != {"commit": head, "command": command}:
            code, _, _ = self.run(["sh", "-c", "cd %s && {\n%s\n}" % (shlex.quote(self.here), command)])
            if code != 0:
                return {"state": "fail", "checks": [{"name": command, "state": "fail"}]}
            rec["checked"] = {"commit": head, "command": command}
            self._write_pr(rec)
        return {"state": "pass", "checks": [{"name": command, "state": "pass"}]}

    # -- merging
    def merge_pr(self, number, style="squash", sha=None, close_issues=True):
        rec = self._need_pr(number)
        if rec["state"] != "open" or rec.get("draft"):
            raise self.error("pull request #%s is %s" % (number, "a draft" if rec["state"] == "open" else rec["state"]))
        head, before = self._rev(rec["branch"]), self._rev(rec["base"])
        if not head or not before:
            raise self.error("the branch %s is not in this repository" % rec["base" if head else "branch"])
        if sha and sha != head:
            raise self.error("%s moved to %s after %s was checked" % (rec["branch"], head[:12], sha[:12]))
        style, note = landing_style(style)
        merged = self._merge_apart(rec, head, before, style)
        self._move_base(rec["base"], before, merged)
        rec.update(state="merged", head_commit=head, merge_commit=merged, merged=now(), style=style)
        self._write_pr(rec)
        for n in sorted(set(issue_id.Ids().closed(rec["body"]))) if close_issues else []:
            issue = self._read_issue(n)
            if issue and issue["state"] == "open":
                self.close_issue(n, "Closed by pull request #%s, merged into %s as %s."
                                 % (rec["number"], rec["base"], merged[:12]))
        return {"merge_id": merged, "style": style, "note": note}

    def _merge_apart(self, rec, head, before, style):
        """The merge commit, made in a throwaway worktree on the base."""
        scratch = tempfile.mkdtemp(prefix="garura-merge-")
        tree = os.path.join(scratch, "tree")

        def git(what, *args):
            return self._must(what, *QUIET_GIT, *args, at=tree)

        title = rec["title"] if re.search(r"#%s(?!\d)" % rec["number"], rec["title"]) \
            else "%s (#%s)" % (rec["title"], rec["number"])
        try:
            self._must("the merge could not start", *QUIET_GIT, "worktree", "add", "--quiet", "--detach", tree, before)
            refused = "%s does not merge into %s" % (rec["branch"], rec["base"])
            if style == "squash":
                subjects = self._must(refused, "log", "--reverse", "--no-merges", "--format=* %s",
                                      "%s..%s" % (before, head))
                git(refused, "merge", "--squash", "--quiet", head)
                git(refused, "commit", "--quiet", "-m", title, "-m", subjects or "No commit of its own.")
            else:
                git(refused, "merge", "--no-ff", "--quiet", "-m", title, head)
            merged = git(refused, "rev-parse", "HEAD")
        finally:
            self._git("worktree", "remove", "--force", tree)
            shutil.rmtree(scratch, ignore_errors=True)
        if merged == before:
            raise self.error("%s holds nothing that %s lacks" % (rec["branch"], rec["base"]))
        return merged

    def _move_base(self, base, before, merged):
        """Move the base forward to the merge, in the folder that has it checked out when one does."""
        where, path = None, None
        for line in self._must("the worktrees cannot be listed", "worktree", "list", "--porcelain").splitlines():
            if line.startswith("worktree "):
                path = line[len("worktree "):]
            elif line == "branch refs/heads/%s" % base:
                where = path
        what = "%s could not move to the merge, so nothing landed" % base
        if where:
            self._must(what, *QUIET_GIT, "merge", "--ff-only", "--quiet", merged, at=where)
        else:
            self._must(what, "update-ref", "refs/heads/%s" % base, merged, before)
