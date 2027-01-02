#!/usr/bin/env python3
"""One client for the tracker and the code host: GitHub through `gh`, GitLab through `glab`, issues in Jira through `acli`,
or files in the project when there is none.

Every command and skill that reads or writes an issue or a pull request goes through this file,
so the CLI text lives in one place. One setting of `.garura/core/config.yaml`, `tracker.platform`,
says where issues and pull requests live (settings.py reads it), and the host's details (owner,
name, host) sit under that platform's block, `github:` or `gitlab:`:
  local     issues and pull requests are files in each issue's specs/ and review/, and a merge is
            a git merge on this machine (local_tracker.py). It is the value when nothing is set.
  github, gitlab   on the host, through `gh` or `glab`.
`tracker.issues` names the place of the issues when it is another one:
  jira      issues in Jira Cloud (jira_tracker.py); an issue is then a key such as PAY-123, and pull requests stay where
            tracker.platform says.
  ado, linear   accepted, not built: every verb of an issue stops with one plain line.
A write that must be seen before it is made raises `Waiting`: nothing was written, and its waits() say what waits:
{"page": what would be written, "send": the lines that write it, "ask": whether the person is asked first}. The caller hands
that on as "waits"; the command follows _shared/sending-to-the-tracker.md and runs the same script again.
Nothing guesses the platform from the git remote. The code itself (the branch, the push) goes
to the git remote, as it always did.

A command script imports it from the installed `_shared` folder, a sibling of the command's
own folder under `.claude/skills/`:

    HERE = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
    import tracker  # noqa: E402

A skill runs it as a command, one verb at a time, and reads one line of JSON back:

    python3 .claude/skills/_shared/tracker.py view-issue --number 12 [--comments]
    python3 .claude/skills/_shared/tracker.py list-issues [--label bug]
    python3 .claude/skills/_shared/tracker.py find-prs --issue 12 [--branch feature/12-x]
    python3 .claude/skills/_shared/tracker.py create-issue --title T --body B --kind Bug --label bug
    python3 .claude/skills/_shared/tracker.py merge-pr --number 7 --style squash --sha <head>

Verbs: view-issue, list-issues, latest (what is open, and what closed or merged lately), find-issues, create-issue, comment-issue, edit-issue-body,
close-issue, signed-in (the site a write will go to; an error when it is not the project's), open-pr, update-pr, view-pr, find-prs, comment-pr, merge-pr, pr-checks, and me (the username
of the person signed in to the host: {"ok": true, "me": "dwhitfield"}, or null on local or when the host
cannot say).

Every call to a CLI goes through `run`, which is injected: tests pass their own and never reach
`gh` or `glab`. Answers are normalised, so a caller never reads a platform's own field names:

    issue  {"number", "title", "state": "open"|"closed", "body", "url", "labels", "type"},
           and "comments": [{author, body, at, member}] when view_issue is asked for them
    pr     {"number", "state": "open"|"merged"|"closed", "draft", "title", "body", "url",
            "head", "base", "head_sha", "mergeable": "yes"|"no"|"unknown", "merge_id",
            "review": "approved"|"changes_requested"|"none", "review_note": why an approval does
            not count or None, "fork": true|false, "comments": [{author, body, at, member}],
            "reviews": the words of each review, in the same shape; none for one given without words,
            "line_comments": the remarks at a line of the change, in the same shape with "path" and "line",
            "unread": one line for each of these that could not be read; it stops nothing}
           find_prs gives the same shape with "comments": [] and no "reviews", "line_comments", "unread"
           (view_pr reads them), and no review
    An approval on the host counts only when it was given on the commit that is the head now: GitHub
    names the commit of each review; on GitLab the project resets approvals on a push, or the approval is
    newer than the last push. `member` is true when the one who wrote the comment may write to the
    repository, or is the account this runs under; null when the host does not say. On GitLab every author on
    a merge request is looked up, and on an issue only one whose comment holds a block of review-work or a
    verdict of validate-work. GitLab keeps the words of a review as comments, so "reviews" is empty there.
    A read the host refuses is an error; only its "there is none" reads as none.
    checks {"state": "pass"|"fail"|"pending"|"none", "checks": [{"name", "state"}]}

Exit 0 when the verb worked, 1 when the host refused it (the JSON says why), 2 on bad input.
Python 3, standard library only.
"""
import argparse
import datetime
import functools
import json
import os
import re
import subprocess
import sys
from urllib.parse import quote

import issue_id
import jira_tracker
import local_tracker

STYLES = ("squash", "merge", "rebase")
WRITERS = ("OWNER", "MEMBER", "COLLABORATOR")  # GitHub's word for who may write to the repository
DEVELOPER = 30                                 # GitLab's lowest level that may push
COUNTS = re.compile(r"<!--\s*review-work:|(?m:^##\s+QA verdict for #)")  # comments a command acts on
PAGE = 100
NOT_THERE = re.compile(r"(?i)\bno (?:open )?(?:pull|merge) requests?\b|could not resolve to an? (?:pull ?request|issue)\b|"
                       r"\b404\b|\bnot found\b")
UNREACHED = re.compile(r"(?i)could not resolve host|command not found|not installed|(?:repository|project) not found|"
                       r"could not resolve to a repository")


class Unsupported(Exception):
    """The host has no such verb."""


class HostError(RuntimeError):
    """The CLI ran and the host refused, or the CLI could not run."""


class Waiting(HostError):
    """A write that is not made yet: the person sees it, and the command runs the lines that make it."""

    def __init__(self, plain, page="", send=(), ask=True):
        super().__init__(plain)
        self.page, self.send, self.ask = page, list(send), ask

    def waits(self):
        return {"page": self.page, "send": self.send, "ask": self.ask}


# --- the config --------------------------------------------------------------------------------

def _scalar(value):
    value = re.sub(r"\s+#.*$", "", value).strip()
    return value[1:-1] if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'" else value  # a pair, never a quote inside the value


def parse_config(text):
    """A small reader for the nested `key: value` blocks of config.yaml (no lists needed)."""
    root, stack = {}, [(-1, None)]
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        m = re.match(r"^(\s*)([\w.-]+):\s*(.*)$", raw)
        if not m:
            continue
        indent, key, value = len(m.group(1)), m.group(2), _scalar(m.group(3))
        while stack and stack[-1][0] >= indent:
            stack.pop()
        parent = stack[-1][1] if stack and stack[-1][1] is not None else root
        if value == "":
            parent[key] = {}
            stack.append((indent, parent[key]))
        else:
            parent[key] = value
    return root


def has_remote(repo=".", name=None, run=None):
    """True when the repository has a git remote; with `name`, that one."""
    code, out, _ = (run or default_run)(["git", "-C", repo, "remote"])
    remotes = (out or "").split() if code == 0 else []
    return name in remotes if name else bool(remotes)


def default_branch(repo=".", run=None):
    """The branch work lands on: the remote's default, else the first usual name that exists here."""
    run = run or default_run
    code, out, _ = run(["git", "-C", repo, "symbolic-ref", "--short", "refs/remotes/origin/HEAD"])
    if code == 0 and "/" in out.strip():
        return out.strip().split("/", 1)[1]
    for name in ("main", "master", "trunk", "develop"):
        if run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", "refs/heads/" + name])[0] == 0:
            return name
    return "main"


def project_root(config_path):
    """The folder that holds .garura/core/config.yaml, else the current one."""
    path = os.path.abspath(config_path)
    tail = os.path.join("", ".garura", "core", "config.yaml")
    return path[:-len(tail) - 1] or os.sep if path.endswith(os.sep + tail) else "."


def read_config(path=".garura/core/config.yaml", root=None):
    """Where issues and pull requests live, from the project's config: tracker.platform, local when
    nothing is set. `root` is the project's folder, taken from the config's path when not given.
    An unknown value is a ValueError that names the values allowed."""
    import settings  # settings imports this file, so it is read here, when both are loaded
    root = root or project_root(path)
    try:
        with open(path, encoding="utf-8") as fh:
            data = parse_config(fh.read())
    except OSError:
        data = {}
    try:
        platform, _ = settings.tracker_platform(data)
        issues = settings.tracker_issues(data, platform)
    except settings.BadSetting as exc:
        raise ValueError(str(exc)) from exc
    block = data.get(platform) if isinstance(data.get(platform), dict) else {}
    owner, name, host = block.get("owner"), block.get("name"), block.get("host")
    repo = block.get("repo")
    if not repo and owner and name:
        repo = "https://%s/%s/%s" % (host or ("gitlab.com" if platform == "gitlab" else "github.com"), owner, name)
    style = (data.get("merge-work") or {}).get("style") if isinstance(data.get("merge-work"), dict) else None
    return {
        "platform": platform, "notice": settings.NONE_GONE if settings.says_none(data) else None, "owner": owner, "name": name, "host": host, "repo": repo,
        "root": root,
        "issues": data.get(issues) if issues != platform and isinstance(data.get(issues), dict) else {},
        "work": {"platform": issues, "owner": owner, "name": name, "host": host},
        "merge_style": style if style in STYLES else "squash",
        "human": data.get("human") if isinstance(data.get("human"), dict) else {},
    }


ALWAYS = ("fix-work",)  # a person reads the analysis of every fix, and no setting skips it


def human_stop(config, command, default="on"):
    """A person's stop (command standard, rule 7): "on" or "off"."""
    if command in ALWAYS:
        return "on"
    value = str((config.get("human") or {}).get(command, default)).lower()
    return "off" if value in ("off", "false", "no") else "on"


# --- the client --------------------------------------------------------------------------------

def default_run(argv, cwd=None):
    try:
        done = subprocess.run(argv, capture_output=True, text=True, cwd=cwd)
    except FileNotFoundError:
        return 127, "", "%s is not installed" % argv[0]
    return done.returncode, done.stdout, done.stderr


def moment(text):
    """A time the host gave, in seconds, or None."""
    try:
        return datetime.datetime.fromisoformat(str(text).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def pages_of(out):
    """The rows of a list `gh api --paginate` gave: one array, or, from an older gh, one after another for each page."""
    rows, at, text = [], 0, out.strip()
    while at < len(text):
        page, end = json.JSONDecoder().raw_decode(text, at)
        rows += page
        at = end + len(text[end:]) - len(text[end:].lstrip())
    return rows


def gated(empty, issues=False):
    """A verb of the client: a tracker not built yet stops with one plain line, an `issues` verb also when only the issues
    are on it. `empty` is what a read would give where there is nothing to read, and stays for the verbs' sake."""
    def wrap(verb):
        def inner(self, *args, **kwargs):
            import settings  # settings imports this file, so it is read here
            stop = settings.no_pull_requests(self.code) or issues and settings.no_issues(self.issues_on)
            if stop:
                raise HostError(stop)
            return verb(self, *args, **kwargs)
        inner.__name__, inner.__doc__ = verb.__name__, verb.__doc__
        return inner
    return wrap


WRITE = object()
LATEST = 30  # how many issues and pull requests a view of the whole project looks back on
# the words with which a pull request says which issue it finishes
CLOSING = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?|issue:)\s+#\d+\b")


class Tracker:
    """Issues on the work tracker, pull requests on the code host. `run` is injected."""

    def __init__(self, config, run=default_run):
        self.config = config
        if config.get("cwd") and run is default_run:  # the code is in a repository of its own (where.tracker_config)
            run = functools.partial(default_run, cwd=config["cwd"])
        self.run = run
        self.code = config.get("platform", "github")
        self.local = local_tracker.LocalTracker(config.get("root"), run, HostError)
        work = config.get("work") or {}
        self.issues_on = work.get("platform", self.code)
        self.work_slug = "/".join(p for p in (work.get("owner") or config.get("owner"),
                                              work.get("name") or config.get("name")) if p) or None
        self.code_slug = "/".join(p for p in (config.get("owner"), config.get("name")) if p) or None
        self.code_same_as_work = self.work_slug == self.code_slug and self.issues_on in (self.code, "jira")
        ask = human_stop(config, "tracker-writes") == "on"
        self.jira = jira_tracker.JiraTracker(config.get("root"), config.get("issues"), run, HostError,
                                             lambda plain, page, send: Waiting(plain, page, send, ask))
        # the issues' own client, where they are on no code host
        self.own = {"local": self.local, "jira": self.jira}.get(self.issues_on)

    # -- plumbing
    def _call(self, argv, what):
        code, out, err = self.run(argv)
        if code != 0:
            raise HostError("%s failed: %s" % (what, (err or out or "exit %s" % code).strip()[:400]))
        return out

    def _json(self, argv, what):
        out = self._call(argv, what)
        try:
            return json.loads(out) if out.strip() else None
        except ValueError as exc:
            raise HostError("%s gave no JSON: %s" % (what, out.strip()[:200])) from exc

    @staticmethod
    def _none_when_absent(err, out, what):
        """None when the host says there is none; a HostError when it could not say."""
        said = (err or out or "").strip()
        if not said or NOT_THERE.search(said) and not UNREACHED.search(said):
            return None
        raise HostError("%s failed: %s" % (what, said[:400]))

    def _gh_issue_repo(self):
        return ["-R", self.work_slug] if self.work_slug and not self.code_same_as_work else []

    def _gh_code_repo(self):
        return ["-R", self.code_slug] if self.code_slug and not self.code_same_as_work else []

    def _gl_project(self, work=True):
        slug = self.work_slug if work else self.code_slug
        return quote(slug, safe="") if slug else ":fullpath"  # glab fills in the project of this folder

    def _gl_api(self, path, method=None, fields=()):
        argv = ["glab", "api", path]
        if method:
            argv += ["-X", method]
        for k, v in fields:
            argv += ["-f", "%s=%s" % (k, v)]
        of_code = self.code_slug and self.code_slug != self.work_slug and quote(self.code_slug, safe="") in path
        host = self.config.get("host") if of_code else (self.config.get("work") or {}).get("host") or self.config.get("host")
        if host and host != "gitlab.com":
            argv += ["--hostname", host]
        return argv

    def _gl_pages(self, path, what):
        """Every row of a GitLab list, page by page."""
        rows, page = [], 1
        while True:
            more = self._json(self._gl_api("%s%sper_page=%d&page=%d" % (path, "&" if "?" in path else "?", PAGE, page)), what) or []
            rows += more
            if len(more) < PAGE:
                return rows
            page += 1

    # -- who said it
    @staticmethod
    def _gh_comments(rows):
        return [{"author": (c.get("author") or {}).get("login"), "body": c.get("body") or "", "at": c.get("createdAt"),
                 "member": True if c.get("viewerDidAuthor") or c.get("authorAssociation") in WRITERS
                 else False if c.get("authorAssociation") else None} for c in rows or []]

    @staticmethod
    def _gh_reviews(rows):
        return Tracker._gh_comments([dict(r, createdAt=r.get("submittedAt")) for r in rows or [] if (r.get("body") or "").strip()])

    def _gh_line_comments(self, number):
        """(the remarks at a line of the change, the lines that say what could not be read)."""
        try:
            out = self._call(["gh", "api", "--paginate", "repos/%s/pulls/%s/comments" % (self.code_slug or "{owner}/{repo}", number)], "line comments")
            return [{"author": (c.get("user") or {}).get("login"), "body": c.get("body") or "", "at": c.get("created_at"),
                     "member": c["author_association"] in WRITERS if c.get("author_association") else None,
                     "path": c.get("path"), "line": c.get("line") or c.get("original_line")} for c in pages_of(out)], []
        except (HostError, ValueError, TypeError, AttributeError) as exc:
            return [], ["The remarks at a line of pull request #%s could not be read (%s)." % (number, exc)]

    def _gl_said(self, notes):
        """(the comments, the remarks at a line of the change) of a merge request, each with whether its author may write."""
        notes = [n for n in notes if not n.get("system")]
        comments, lines = [], []
        for note, said in zip(notes, self._gl_comments(notes, work=False, everyone=True)):
            at = note.get("position")
            if at:
                lines.append(dict(said, path=at.get("new_path") or at.get("old_path"), line=at.get("new_line") or at.get("old_line")))
            else:
                comments.append(said)
        return comments, lines

    def _gl_comments(self, rows, work, everyone=False):
        """The comments; who may write is looked up of `everyone`, else only of the author of one a command acts on."""
        known, out = {}, []
        for n in rows:
            if n.get("system"):
                continue
            who, body, comment = n.get("author") or {}, n.get("body") or "", {}
            if everyone or COUNTS.search(body):
                if who.get("id") not in known:
                    known[who.get("id")] = self._gl_member(who.get("id"), work)
                comment["member"] = known[who.get("id")]
            out.append(dict(comment, author=who.get("username"), body=body, at=n.get("created_at")))
        return out

    def _gl_member(self, user, work):
        """Is this person an active member of the project who may push? None when the host does not say."""
        if user is None:
            return None
        code, out, err = self.run(self._gl_api("projects/%s/members/all/%s" % (self._gl_project(work=work), user)))
        if code != 0:
            return False if re.search(r"\b404\b", (err or "") + (out or "")) else None
        try:
            row = json.loads(out)
            return int(row["access_level"]) >= DEVELOPER and row.get("state", "active") == "active"
        except (ValueError, KeyError, TypeError):
            return None

    # -- issues
    @staticmethod
    def _issue(raw):
        state = str(raw.get("state", "")).lower()
        labels = raw.get("labels") or []
        names = [l.get("name") if isinstance(l, dict) else l for l in labels]
        itype = raw.get("issueType") or raw.get("issue_type") or raw.get("type")
        if isinstance(itype, dict):
            itype = itype.get("name")
        return {"number": raw.get("number", raw.get("iid")), "title": raw.get("title", ""),
                "state": "open" if state in ("open", "opened") else "closed",
                "body": raw.get("body", raw.get("description")) or "",
                "url": raw.get("url", raw.get("web_url")), "labels": [n for n in names if n],
                "type": itype}

    @gated(None, issues=True)
    def view_issue(self, number, comments=False):
        """The issue, or None when it does not exist. With `comments`, its comments too, oldest
        first, as {author, body, at}."""
        if self.own:
            return self.own.view_issue(number, comments)
        if self.issues_on == "github":
            fields = "number,title,labels,state,body,url" + (",comments" if comments else "")
            argv = ["gh", "issue", "view", str(number), "--json", fields] + self._gh_issue_repo()
        else:
            argv = ["glab", "issue", "view", str(number), "--output", "json"]
        code, out, err = self.run(argv)
        if code != 0 or not out.strip():
            return self._none_when_absent(err, out, "view-issue")
        raw = json.loads(out)
        issue = self._issue(raw)
        if comments and self.issues_on == "github":
            issue["comments"] = self._gh_comments(raw.get("comments"))
        elif comments:
            issue["comments"] = self._gl_comments(self._gl_pages("projects/%s/issues/%s/notes?sort=asc" % (
                self._gl_project(work=True), raw.get("iid", number)), "view-issue comments"), work=True)
        return issue

    @gated(None, issues=True)
    def author_of(self, number):
        """{"by": who wrote the issue, "member": may they write to the project}. True and False are the host's word, by the rule that
        decides whose comments count; None means that it does not say. An issue kept as a file came in with the project's own commits."""
        if self.issues_on == "local":
            return {"by": None, "member": True}
        if self.issues_on == "jira":
            return self.jira.author_of(number)
        if self.issues_on == "github":
            raw = self._json(["gh", "api", "repos/%s/issues/%s" % (self.work_slug or "{owner}/{repo}", number)], "author") or {}
            said = raw.get("author_association")
            return {"by": (raw.get("user") or {}).get("login"), "member": said in WRITERS if said else None}
        who = (self._json(self._gl_api("projects/%s/issues/%s" % (self._gl_project(work=True), number)), "author") or {}).get("author") or {}
        return {"by": who.get("username"), "member": self._gl_member(who.get("id"), work=True)}

    @gated(None, issues=True)
    def latest(self, limit=LATEST):
        """What is open and what was finished lately, for a view of the whole project: {"open": [issue], "done": [{number, title,
        kind: "issue" | "pull request", names: [the issues a pull request is about], at, body, url}]}, each newest first. An
        issue closed as not planned, or as a duplicate, is not finished work."""
        if self.own:
            opened, done = self.own.latest(limit)
        elif self.issues_on == "github":
            fields = "number,title,labels,state,body,url"
            opened = [self._issue(i) for i in self._json(["gh", "issue", "list", "--state", "open", "--json", fields, "--limit",
                                                          str(limit)] + self._gh_issue_repo(), "latest") or []]
            closed = self._json(["gh", "issue", "list", "--state", "closed", "--search", "sort:updated-desc", "--json",
                                 "number,title,body,url,closedAt,stateReason", "--limit", str(limit)] + self._gh_issue_repo(), "latest") or []
            done = [self._done(i, "issue", i.get("closedAt")) for i in closed if i.get("stateReason") not in ("NOT_PLANNED", "DUPLICATE")]
        else:
            base = "projects/%s/issues?sort=desc&per_page=%d" % (self._gl_project(work=True), limit)
            opened = [self._issue(i) for i in self._json(self._gl_api(base + "&order_by=created_at&state=opened"), "latest") or []]
            closed = self._json(self._gl_api(base + "&order_by=updated_at&state=closed"), "latest") or []
            done = [self._done(i, "issue", i.get("closed_at")) for i in closed]
        done += self._merged_lately(limit)
        return {"open": opened, "done": sorted(done, key=lambda d: d["at"] or "", reverse=True)}

    def _merged_lately(self, limit):
        if self.code == "github":
            rows = self._json(["gh", "pr", "list", "--state", "merged", "--search", "sort:updated-desc", "--json",
                               "number,title,body,url,mergedAt", "--limit", str(limit)] + self._gh_code_repo(), "latest") or []
            return [self._done(r, "pull request", r.get("mergedAt")) for r in rows]
        if self.code == "gitlab":
            rows = self._json(self._gl_api("projects/%s/merge_requests?state=merged&order_by=updated_at&sort=desc&per_page=%d"
                                           % (self._gl_project(work=False), limit)), "latest") or []
            return [self._done(r, "pull request", r.get("merged_at")) for r in rows]
        return []

    def _done(self, raw, kind, at):
        number, body = raw.get("number", raw.get("iid")), raw.get("body", raw.get("description")) or ""
        said = raw.get("title", "") + "\n" + "\n".join(m.group(0) for m in CLOSING.finditer(body))
        names = [int(n) for n in re.findall(r"#(\d+)\b", said) if int(n) != number] if kind == "pull request" else []
        if kind == "pull request" and self.issues_on == "jira":  # a number is then always a pull request's
            names = self.jira.ids_in(raw.get("title"), body)
        return {"number": number, "title": raw.get("title", ""), "kind": kind, "names": sorted(set(names), key=issue_id.order), "at": at,
                "body": body if kind == "issue" else "", "url": raw.get("url", raw.get("web_url"))}

    @gated(list, issues=True)
    def list_issues(self, label=None, limit=100):
        """The open issues, newest first; with `label`, only those that carry it."""
        if self.own:
            return self.own.list_issues(label, limit)
        if self.issues_on == "github":
            argv = ["gh", "issue", "list", "--state", "open", "--json", "number,title,labels,state,url",
                    "--limit", str(limit)]
            argv += ["--label", label] if label else []
            argv += self._gh_issue_repo()
        else:
            argv = ["glab", "issue", "list", "--output", "json", "--per-page", str(limit)]
            argv += ["--label", label] if label else []
        return [self._issue(i) for i in (self._json(argv, "list-issues") or [])]

    @gated(list, issues=True)
    def find_issues(self, query, limit=30):
        """Open issues whose text matches the query (the host's own search)."""
        if self.own:
            return self.own.find_issues(query, limit)
        argv = (["gh", "issue", "list", "--state", "open", "--search", query, "--json",
                 "number,title,updatedAt,labels,state", "--limit", str(limit)] + self._gh_issue_repo()
                if self.issues_on == "github" else
                ["glab", "issue", "list", "--state", "opened", "--search", query, "--output", "json"])
        return [self._issue(i) for i in (self._json(argv, "find-issues") or [])]

    @gated(WRITE, issues=True)
    def create_issue(self, title, body, kind=None, labels=()):
        """One new issue. `kind` (Bug, Task, Feature) is set as the issue's type where the host
        has types (GitHub organisations); where it has none, it becomes a label instead."""
        if self.own:
            return self.own.create_issue(title, body, kind, labels)
        labels = [l for l in labels if l]
        if self.issues_on == "github":
            argv = ["gh", "issue", "create", "--title", title, "--body", body, "--assignee", "@me"]
            for label in labels:
                argv += ["--label", label]
            out = self._call(argv + self._gh_issue_repo(), "create-issue")
        else:
            argv = ["glab", "issue", "create", "--title", title, "--description", body, "--yes"]
            all_labels = labels + ([kind.lower()] if kind and kind.lower() not in labels else [])
            if all_labels:
                argv += ["--label", ",".join(all_labels)]
            out = self._call(argv, "create-issue")
        m = re.search(r"\S+/issues/(\d+)", out)
        if not m:
            raise HostError("create-issue gave no issue address: %s" % out.strip()[:200])
        issue = {"number": int(m.group(1)), "title": title, "state": "open", "body": body,
                 "url": m.group(0), "labels": list(labels), "type": None}
        if kind and self.issues_on == "github":
            issue.update(self._set_type_or_label(issue["number"], kind, labels))
        elif kind:
            issue["labels"] = labels + [kind.lower()] if kind.lower() not in labels else labels
        return issue

    def _set_type_or_label(self, number, kind, labels):
        if not self.work_slug:
            return self._kind_label(number, kind, labels)
        code, _out, _err = self.run(["gh", "api", "-X", "PATCH", "repos/%s/issues/%s" % (self.work_slug, number),
                                     "-f", "type=%s" % kind])
        if code == 0:
            return {"type": kind}
        return self._kind_label(number, kind, labels)

    def _kind_label(self, number, kind, labels):
        label = kind.lower()
        if label in labels:
            return {"type": None, "labels": list(labels)}
        self._call(["gh", "issue", "edit", str(number), "--add-label", label] + self._gh_issue_repo(), "add-label")
        return {"type": None, "labels": list(labels) + [label]}

    @gated(WRITE, issues=True)
    def comment_issue(self, number, body):
        if self.own:
            return self.own.comment_issue(number, body)
        argv = (["gh", "issue", "comment", str(number), "--body", body] + self._gh_issue_repo()
                if self.issues_on == "github" else ["glab", "issue", "note", str(number), "--message", body])
        self._call(argv, "comment-issue")

    @gated(WRITE, issues=True)
    def edit_issue_body(self, number, body):
        if self.own:
            try:
                return self.own.edit_issue_body(number, body)
            except jira_tracker.NoSuchVerb as exc:
                raise Unsupported(str(exc)) from exc
        if self.issues_on == "github":
            if not self.work_slug:
                raise Unsupported("edit-issue-body needs the owner and name in the config")
            self._call(["gh", "api", "-X", "PATCH", "repos/%s/issues/%s" % (self.work_slug, number),
                        "-f", "body=%s" % body], "edit-issue-body")
        else:
            self._call(["glab", "issue", "update", str(number), "--description", body], "edit-issue-body")

    @gated(WRITE, issues=True)
    def close_issue(self, number, comment=None, reason="completed"):
        if self.own:
            return self.own.close_issue(number, comment)
        if self.issues_on == "github":
            argv = ["gh", "issue", "close", str(number), "--reason",
                    "not planned" if reason in ("not_planned", "not planned") else "completed"]
            if comment:
                argv += ["--comment", comment]
            self._call(argv + self._gh_issue_repo(), "close-issue")
        else:
            if comment:
                self.comment_issue(number, comment)
            self._call(["glab", "issue", "close", str(number)], "close-issue")

    def closing_says(self, number, comment):
        """What closing this issue will write, for the page a person approves: (the words, the lines that write it, none when it cannot be done now), or None where no
        write is shown first."""
        return self.jira.closing_says(number, comment) if self.issues_on == "jira" and number else None

    def owed(self, number, comment):
        """One line on a comment that closing the issue was to leave and that is not known to be there, or None."""
        return self.jira.owed(number, comment) if self.issues_on == "jira" and number else None

    # -- pull requests
    @gated(WRITE)
    def open_pr(self, head, base, title, body, draft=False):
        """Open a pull request from `head` (the current branch when None) into `base`."""
        if self.code == "local":
            return self.local.open_pr(head, base, title, body, draft)
        if self.code == "github":
            argv = ["gh", "pr", "create", "--title", title, "--body", body, "--base", base]
            argv += ["--head", head] if head else []
            argv += ["--draft"] if draft else []
            out = self._call(argv + self._gh_code_repo(), "open-pr")
        else:
            argv = ["glab", "mr", "create", "--title", title, "--description", body, "--target-branch", base]
            argv += ["--source-branch", head] if head else []
            argv += ["--draft"] if draft else []
            out = self._call(argv + ["--yes"], "open-pr")
        m = re.search(r"https?://\S+/(?:pull|merge_requests|mr)/(\d+)", out or "")
        url = re.search(r"https?://\S+", out or "")
        return {"number": int(m.group(1)) if m else None, "url": url.group(0) if url else None,
                "head": head, "base": base}

    @gated(WRITE)
    def update_pr(self, number, title=None, body=None):
        if self.code == "local":
            return self.local.update_pr(number, title, body)
        if self.code == "github":
            if title:
                self._call(["gh", "pr", "edit", str(number), "--title", title] + self._gh_code_repo(), "update-pr")
            if body is not None and self.code_slug:  # a pull request is an issue on GitHub
                self._call(["gh", "api", "-X", "PATCH", "repos/%s/issues/%s" % (self.code_slug, number),
                            "-f", "body=%s" % body], "update-pr")
            elif body is not None:
                self._call(["gh", "pr", "edit", str(number), "--body", body], "update-pr")
        else:
            argv = ["glab", "mr", "update", str(number)]
            argv += ["--title", title] if title else []
            argv += ["--description", body] if body is not None else []
            self._call(argv, "update-pr")

    GH_PR_FIELDS = ("number,title,body,url,state,isDraft,mergeable,reviewDecision,headRefName,"
                    "headRefOid,baseRefName,mergeCommit,isCrossRepository,reviews,comments")

    @gated(None)
    def view_pr(self, ref=None):
        """The pull request by number, or by its branch name; None when there is none."""
        if self.code == "local":
            found = self.local.view_pr(ref)
            return found and dict(found, reviews=[], line_comments=[], unread=[])
        ref = [str(ref)] if ref else []   # none: the current branch's pull request
        if self.code == "github":
            code, out, err = self.run(["gh", "pr", "view"] + ref + ["--json", self.GH_PR_FIELDS] + self._gh_code_repo())
        else:
            code, out, err = self.run(["glab", "mr", "view"] + ref + ["--output", "json"])
        if code != 0 or not out.strip():
            return self._none_when_absent(err, out, "view-pr")
        try:
            raw = json.loads(out)
        except ValueError as exc:
            raise HostError("view-pr gave no JSON: %s" % out.strip()[:200]) from exc
        if self.code == "github":
            said, unread = self._gh_line_comments(raw.get("number"))
            return dict(self._gh_pr(raw), reviews=self._gh_reviews(raw.get("reviews")), line_comments=said, unread=unread)
        path = "projects/%s/merge_requests/%s" % (self._gl_project(work=False), raw.get("iid"))
        notes = self._gl_pages(path + "/notes?sort=asc", "view-pr comments")
        comments, lines = self._gl_said(notes)
        return dict(self._gl_pr(raw, comments, self._gl_approval(raw, notes, path)), reviews=[], line_comments=lines, unread=[])

    @staticmethod
    def _gh_review(raw):
        """(approved | changes_requested | none, why an approval does not count or None)."""
        decision = str(raw.get("reviewDecision") or "").upper()
        if decision != "APPROVED":
            return ("changes_requested" if decision == "CHANGES_REQUESTED" else "none"), None
        last = {}
        for r in sorted(raw.get("reviews") or [], key=lambda r: r.get("submittedAt") or ""):
            if r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
                last[(r.get("author") or {}).get("login")] = r
        yes = {who: (r.get("commit") or {}).get("oid") for who, r in last.items()
               if r["state"] == "APPROVED" and r.get("authorAssociation") in WRITERS}
        if raw.get("headRefOid") in yes.values():
            return "approved", None
        return "none", "; ".join("%s approved commit %s, which is not the last one" % (who, str(sha)[:7]) for who, sha in yes.items()) \
            or "the host does not say which commit was approved"

    @classmethod
    def _gh_pr(cls, raw):
        state = str(raw.get("state", "")).upper()
        mergeable = {"MERGEABLE": "yes", "CONFLICTING": "no"}.get(str(raw.get("mergeable", "")).upper(), "unknown")
        review, note = cls._gh_review(raw)
        merge = raw.get("mergeCommit") or {}
        return {"number": raw.get("number"), "title": raw.get("title", ""), "body": raw.get("body") or "",
                "url": raw.get("url"), "state": {"OPEN": "open", "MERGED": "merged"}.get(state, "closed"),
                "draft": bool(raw.get("isDraft")), "head": raw.get("headRefName"), "base": raw.get("baseRefName"),
                "head_sha": raw.get("headRefOid"), "mergeable": mergeable, "review": review, "review_note": note,
                "fork": bool(raw.get("isCrossRepository")),
                "merge_id": (merge.get("oid") if isinstance(merge, dict) else None) or None,
                "comments": cls._gh_comments(raw.get("comments"))}

    def _gl_read(self, path):
        """One answer of GitLab, or None when it gives none."""
        code, out, _ = self.run(self._gl_api(path))
        try:
            return json.loads(out) if code == 0 else None
        except ValueError:
            return None

    def _gl_approval(self, raw, notes, path):
        """(approved | none, why an approval does not count or None), for the commit that is the head now."""
        given = self._gl_read(path + "/approvals")
        if not isinstance(given, dict):
            return "none", "the host did not say who approved it"
        yes = {(a.get("user") or {}).get("username"): a.get("approved_at") for a in given.get("approved_by") or []}
        if not yes:
            return "none", None
        project = self._gl_read("projects/%s/approvals" % self._gl_project(work=False))
        if isinstance(project, dict) and project.get("reset_approvals_on_push") is True:
            return "approved", None  # an approval here is always of the last push
        for n in notes:
            who = (n.get("author") or {}).get("username")
            if n.get("system") and n.get("body") == "approved this merge request" and who in yes:
                yes[who] = max(yes[who] or "", n.get("created_at") or "")  # an older host gives no approved_at
        pushes = self._gl_read(path + "/versions")
        last = max(pushes, key=lambda v: moment(v.get("created_at")) or 0) if isinstance(pushes, list) and pushes else {}
        pushed = moment(last.get("created_at")) if last.get("head_commit_sha") == raw.get("sha") else None
        names = " and ".join(str(w) for w in yes)
        if pushed is None or not any(yes.values()):
            return "none", "%s approved it, and the host cannot tell whether that was before or after the last push" % names
        if any((moment(at) or 0) > pushed for at in yes.values()):
            return "approved", None
        return "none", "%s approved before the last push" % names

    @staticmethod
    def _gl_pr(raw, notes, review):
        state = str(raw.get("state", "")).lower()
        status = str(raw.get("detailed_merge_status") or raw.get("merge_status") or "").lower()
        if raw.get("has_conflicts") or status in ("cannot_be_merged", "conflict", "broken_status"):
            mergeable = "no"
        elif status in ("can_be_merged", "mergeable"):
            mergeable = "yes"
        else:
            mergeable = "unknown"
        return {"number": raw.get("iid"), "title": raw.get("title", ""), "body": raw.get("description") or "",
                "url": raw.get("web_url"), "state": {"opened": "open", "merged": "merged"}.get(state, "closed"),
                "draft": bool(raw.get("draft") or raw.get("work_in_progress")),
                "head": raw.get("source_branch"), "base": raw.get("target_branch"), "head_sha": raw.get("sha"),
                "mergeable": mergeable, "review": review[0], "review_note": review[1],
                "fork": raw.get("source_project_id") != raw.get("target_project_id"),
                "merge_id": raw.get("merge_commit_sha") or raw.get("squash_commit_sha") or None,
                "comments": notes, "pipeline": (raw.get("head_pipeline") or {}).get("status")}

    GH_PR_LIST_FIELDS = ("number,title,body,url,state,isDraft,mergeable,reviewDecision,headRefName,"
                         "headRefOid,baseRefName,mergeCommit")

    @gated(list)
    def find_prs(self, issue=None, branch=None, limit=50):
        """Every pull request, open, merged or closed, from `branch`, or that belongs to `issue`
        (its branch is <kind>/<issue>-..., or its title or body names #<issue>), newest first.
        Comments are not read here: view_pr reads them for one pull request."""
        if issue is None and branch is None:
            raise ValueError("find-prs needs an issue or a branch")
        if self.code == "local":
            found = self.local.find_prs(branch)
        elif self.code == "github":
            argv = ["gh", "pr", "list", "--state", "all", "--json", self.GH_PR_LIST_FIELDS, "--limit", str(limit)]
            argv += ["--head", branch] if branch else ["--search", str(issue)]
            found = [self._gh_pr(dict(raw, comments=[])) for raw in (self._json(argv + self._gh_code_repo(),
                                                                                  "find-prs") or [])]
        else:
            query = ("source_branch=%s" % quote(branch, safe="")) if branch else ("search=%s" % issue)
            path = "projects/%s/merge_requests?state=all&per_page=%d&%s" % (self._gl_project(work=False), limit, query)
            found = [self._gl_pr(raw, [], ("none", None)) for raw in (self._json(self._gl_api(path), "find-prs") or [])]
        if issue is not None and branch is None:
            own = re.compile(r"(?:^|/)%s-" % re.escape(str(issue)))
            named = issue_id.names(issue)
            found = [p for p in found if own.search(p.get("head") or "")
                     or named.search(p.get("title") or "") or named.search(p.get("body") or "")]
        return sorted(found, key=lambda p: -(p.get("number") or 0))[:limit]

    @gated(WRITE)
    def comment_pr(self, number, body):
        if self.code == "local":
            return self.local.comment_pr(number, body)
        argv = (["gh", "pr", "comment", str(number), "--body", body] + self._gh_code_repo()
                if self.code == "github" else ["glab", "mr", "note", str(number), "--message", body])
        self._call(argv, "comment-pr")

    def landing_style(self, style):
        """(the style a merge really uses here, why it differs from the one asked for or None)."""
        return local_tracker.landing_style(style) if self.code == "local" else (style, None)

    @gated(WRITE)
    def merge_pr(self, number, style="squash", sha=None):
        """Merge with the given style. With `sha`, the host merges only if the head is still that
        commit, so what lands is what was checked. It never deletes the branch: the caller does.
        A local merge gives back {"merge_id", "style", "note"}; a host's is read with view_pr."""
        if style not in STYLES:
            raise ValueError("merge style must be one of %s" % ", ".join(STYLES))
        if self.code == "local":
            return self.local.merge_pr(number, style, sha, close_issues=self.issues_on == "local")
        if self.code == "github":
            argv = ["gh", "pr", "merge", str(number), "--" + style]
            argv += ["--match-head-commit", sha] if sha else []
            self._call(argv + self._gh_code_repo(), "merge-pr")
        else:
            argv = ["glab", "mr", "merge", str(number), "--yes"]
            argv += ["--squash"] if style == "squash" else (["--rebase"] if style == "rebase" else [])
            argv += ["--sha", sha] if sha else []
            self._call(argv, "merge-pr")

    @gated(lambda: {"state": "none", "checks": []})
    def pr_checks(self, number):
        """The host's checks on the pull request's head: pass, fail, pending or none. Local: the
        project's own test command, run now."""
        if self.code == "local":
            return self.local.pr_checks(number)
        if self.code == "github":
            code, out, err = self.run(["gh", "pr", "checks", str(number), "--json", "name,state,bucket"]
                                      + self._gh_code_repo())
            text = (out or "").strip()
            if not text.startswith("["):
                if "no checks" in ((out or "") + (err or "")).lower():
                    return {"state": "none", "checks": []}
                raise HostError("pr-checks failed: %s" % ((err or out or "exit %s" % code).strip()[:300]))
            rows = [{"name": c.get("name"), "state": str(c.get("bucket") or c.get("state") or "").lower()}
                    for c in json.loads(text)]
            return {"state": self._sum_checks([r["state"] for r in rows]), "checks": rows}
        raw = self._json(["glab", "mr", "view", str(number), "--output", "json"], "pr-checks") or {}
        status = str((raw.get("head_pipeline") or {}).get("status") or "").lower()
        if not status:
            return {"state": "none", "checks": []}
        bucket = {"success": "pass", "skipped": "pass", "manual": "pass", "failed": "fail",
                  "canceled": "fail"}.get(status, "pending")
        return {"state": bucket, "checks": [{"name": "pipeline", "state": bucket}]}

    @staticmethod
    def _sum_checks(states):
        if not states:
            return "none"
        if any(s in ("fail", "failure", "cancel", "cancelled", "error", "timed_out", "action_required")
               for s in states):
            return "fail"
        if any(s in ("pending", "queued", "in_progress", "waiting", "expected", "requested") for s in states):
            return "pending"
        return "pass"

    # -- who is signed in
    def me(self):
        """The username of the person signed in to the host: GitHub's login, GitLab's username. None on the local
        tracker, on a tracker not built yet, or when the host cannot say (not signed in, not installed)."""
        import settings  # settings imports this file, so it is read here
        if self.code == "local" or self.code in settings.ISSUES_ONLY:
            return None
        try:
            if self.code == "gitlab":
                found = (self._json(self._gl_api("user"), "me") or {}).get("username")
            else:
                found = self._call(["gh", "api", "user", "--jq", ".login"], "me").strip()
        except (HostError, AttributeError):
            return None
        return (str(found).strip() or None) if found else None


def me(root=".", run=None):
    """The username of the person signed in to the project's host, or None (Tracker.me)."""
    try:
        config = read_config(os.path.join(root, ".garura", "core", "config.yaml"), root)
    except ValueError:
        return None
    return Tracker(config, run=run or default_run).me()


# --- the command line, for skills ---------------------------------------------------------------

def main(argv=None, run=default_run):
    ap = argparse.ArgumentParser(description="One client for the tracker and the code host.")
    ap.add_argument("--config", default=".garura/core/config.yaml")
    sub = ap.add_subparsers(dest="verb", required=True)
    s = sub.add_parser("view-issue")
    s.add_argument("--number", required=True)
    s.add_argument("--comments", action="store_true")
    s = sub.add_parser("list-issues")
    s.add_argument("--label")
    s = sub.add_parser("latest")
    s.add_argument("--limit", type=int, default=LATEST)
    s = sub.add_parser("find-issues")
    s.add_argument("--query", required=True)
    s = sub.add_parser("create-issue")
    s.add_argument("--title", required=True)
    s.add_argument("--body", required=True)
    s.add_argument("--kind")
    s.add_argument("--label", action="append", default=[])
    s = sub.add_parser("comment-issue")
    s.add_argument("--number", required=True)
    s.add_argument("--body", required=True)
    s = sub.add_parser("edit-issue-body")
    s.add_argument("--number", required=True)
    s.add_argument("--body", required=True)
    s = sub.add_parser("close-issue")
    s.add_argument("--number", required=True)
    s.add_argument("--comment")
    s.add_argument("--reason", default="completed")
    s = sub.add_parser("open-pr")
    for k in ("--head", "--base", "--title", "--body"):
        s.add_argument(k, required=True)
    s = sub.add_parser("update-pr")
    s.add_argument("--number", required=True)
    s.add_argument("--title")
    s.add_argument("--body")
    s = sub.add_parser("view-pr")
    s.add_argument("--ref", required=True, help="the number or the branch")
    s = sub.add_parser("find-prs")
    s.add_argument("--issue", type=issue_id.typed_text)
    s.add_argument("--branch")
    s = sub.add_parser("comment-pr")
    s.add_argument("--number", required=True)
    s.add_argument("--body", required=True)
    s = sub.add_parser("merge-pr")
    s.add_argument("--number", required=True)
    s.add_argument("--style", choices=STYLES)
    s.add_argument("--sha")
    s = sub.add_parser("pr-checks")
    s.add_argument("--number", required=True)
    sub.add_parser("me")
    sub.add_parser("signed-in")
    a = ap.parse_args(argv)

    try:
        config = read_config(a.config)
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    t = Tracker(config, run=run)
    try:
        if a.verb == "view-issue":
            found = t.view_issue(a.number, comments=a.comments)
            result = {"ok": found is not None, "issue": found}
        elif a.verb == "list-issues":
            result = {"ok": True, "issues": t.list_issues(a.label)}
        elif a.verb == "latest":
            result = dict(t.latest(a.limit), ok=True)
        elif a.verb == "find-issues":
            result = {"ok": True, "issues": t.find_issues(a.query)}
        elif a.verb == "create-issue":
            result = {"ok": True, "issue": t.create_issue(a.title, a.body, a.kind, a.label)}
        elif a.verb == "comment-issue":
            t.comment_issue(a.number, a.body)
            result = {"ok": True}
        elif a.verb == "edit-issue-body":
            t.edit_issue_body(a.number, a.body)
            result = {"ok": True}
        elif a.verb == "close-issue":
            t.close_issue(a.number, a.comment, a.reason)
            result = {"ok": True}
        elif a.verb == "open-pr":
            result = {"ok": True, "pr": t.open_pr(a.head, a.base, a.title, a.body)}
        elif a.verb == "update-pr":
            t.update_pr(a.number, a.title, a.body)
            result = {"ok": True}
        elif a.verb == "view-pr":
            found = t.view_pr(a.ref)
            result = {"ok": found is not None, "pr": found}
        elif a.verb == "find-prs":
            result = {"ok": True, "prs": t.find_prs(a.issue, a.branch)}
        elif a.verb == "comment-pr":
            t.comment_pr(a.number, a.body)
            result = {"ok": True}
        elif a.verb == "signed-in":  # the first half of a line that writes: the next half runs only when this exits 0
            if t.issues_on != "jira":
                raise HostError("The settings of this folder keep no issues in Jira, so nothing was written there.")
            result = {"ok": True, "site": t.jira.signed_in()}
        elif a.verb == "me":
            result = {"ok": True, "me": t.me()}
        elif a.verb == "merge-pr":
            result = dict(t.merge_pr(a.number, a.style or config["merge_style"], a.sha) or {}, ok=True)
        else:
            result = {"ok": True, "checks": t.pr_checks(a.number)}
    except Waiting as exc:
        print(json.dumps({"ok": False, "error": str(exc), "waits": exc.waits()}))
        return 1
    except (HostError, Unsupported) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 1
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    if config.get("notice"):
        result = dict(result, notice=config["notice"])
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
