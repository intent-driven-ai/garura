#!/usr/bin/env python3
"""The issues of a project that keeps them in Jira Cloud, read through Atlassian's command-line tool, `acli` (#1203).

tracker.py calls this when the settings name `jira` in tracker.issues. It is the only file that knows `acli` and Jira's own
words, so another tool or another Jira changes this file alone. A person signs in once with `acli jira auth login --web`;
nothing here asks for, sees or keeps a token. Not run on its own.

    jira:
      site: https://<the team's address>
      project: PAY       the word before the dash of its issues
      done: Done         the state a finished issue moves to; Done when nothing is set

Reading is done here. **Nothing is ever written here.** A verb that writes first looks whether the write is in Jira already.
If so, it answers as if it had just made it. If not, it raises `waiting` with
    page   what would be written, in plain words, for the person to read
    send   the `acli` lines that write it, each for a call of its own in plain sight, once the person said yes
and the caller runs its script again after the lines ran. So a retry never writes twice, and a person's own rules on what an
AI may run see every write. The text of a write, and what `acli` answered, stay in the issue's folder, in
<context>/to-send/, which git never sees.

A search shows a new issue only after seconds or minutes, so a new issue is first known by what `acli` answered. When that
answer was lost, nothing is sent again until the search had time to show it.

A comment counts as one of a person who may write (`member`) only when it was sent from this checkout: Jira tells nobody but
an administrator what others may do.

Python 3, standard library only.
"""
import glob
import hashlib
import json
import os
import re
import shlex
import time
from urllib.parse import urlsplit

import issue_id
import jira_text

DONE = "Done"
SHOWN_BY = 300  # seconds after which the search shows a new issue
TYPES = {"bug": ("Bug", "Task"), "feature": ("Feature", "Story", "Task")}  # what a kind is called, the best first
FIELDS = "key,summary,status,issuetype,labels"
SIGN_IN = "run `acli jira auth login --web` in your own terminal, and then the command again."
SAYS = (
    (r"command not found|is not installed", "Garura reads Jira through acli, Atlassian's command-line tool, and it is not installed. Install it, then " + SIGN_IN),
    (r"unauthori[sz]ed|\b401\b|not (?:logged|signed) in|auth login|token (?:is )?(?:expired|invalid)|unauthenticated",
     "Jira did not accept your sign-in: " + SIGN_IN),
    (r"\b403\b|forbidden|do(?:es)? not have (?:the )?(?:necessary )?permission(?! to see)", "Your Jira account may not do this in {project}."),
    (r"no such host|timed? ?out|timeout|connection (?:refused|reset)|network is unreachable|\b50[0234]\b|dial tcp", "Jira did not answer."),
    (r"\b429\b|rate limit", "Jira asks to wait: too many calls were made. Try again in a minute."),
)
ABSENT = re.compile(r"(?i)does not exist|do not have permission to see|\b404\b|not found")


class NoSuchVerb(Exception):
    """Jira is never asked to do this. tracker.py gives its own `Unsupported` for it."""


def documents(text):
    """Every JSON value of a text: `acli` may print one for each page."""
    out, at, read = [], 0, json.JSONDecoder()
    text = (text or "").strip()
    while at < len(text):
        value, at = read.raw_decode(text, at)
        out.append(value)
        while at < len(text) and text[at].isspace():
            at += 1
    return out


def rows_of(text, *names):
    """The rows of a list, however its pages are wrapped."""
    out = []
    for page in documents(text):
        if isinstance(page, dict):
            page = next((page[n] for n in names if isinstance(page.get(n), list)), [page] if page.get("key") else [])
        out += [r for r in page or [] if isinstance(r, dict)]
    return out


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


class JiraTracker:
    """`error` is the client's HostError, `waiting` the one it raises for a write that is not in Jira yet, `run` its runner."""

    def __init__(self, root, settings, run, error, waiting):
        self.root, self.run, self.error, self.waiting = root or ".", run, error, waiting
        settings = settings if isinstance(settings, dict) else {}
        self.site, self.project = str(settings.get("site") or "").rstrip("/"), str(settings.get("project") or "").strip().upper()
        self.done = str(settings.get("done") or DONE).strip()
        self._status = None

    # -- plumbing
    def _set_up(self):
        where = urlsplit(self.site)
        if where.scheme != "https" or not where.hostname:
            raise self.error("The settings name jira, and jira.site is not set: give the address of the site, starting with https://.")
        try:
            self.ids = issue_id.Ids(self.project)
        except ValueError as exc:
            raise self.error("The settings name jira, and jira.project is wrong: %s." % exc) from exc
        if not self.project:
            raise self.error("The settings name jira, and jira.project is not set: give the word before the dash of its issues, such as PAY.")
        return where.hostname.lower()

    def _signed_in(self, to_write=False):
        """Is acli signed in to the site of the settings? Asked before anything is read or prepared."""
        ours = self._set_up()
        if self._status is None:
            code, out, err = self.run(["acli", "jira", "auth", "status"])
            if code != 0:
                raise self._refusal(err or out or "not signed in", "auth status")
            self._status = out or err or ""
        named = re.search(r"(?im)^\W*(?:site|url)\s*:\s*(?:https?://)?([\w.-]+)", self._status)
        theirs = named.group(1).lower() if named else None
        if theirs and theirs != ours:
            raise self.error("You are signed in to %s, and this project keeps its issues on %s: %s" % (theirs, ours, SIGN_IN))
        if to_write and not theirs:
            raise self.error("acli does not say which site you are signed in to, so nothing was prepared for Jira.")

    def _refusal(self, said, what):
        said = " ".join(str(said).split())
        for pattern, plain in SAYS:
            if re.search("(?i)" + pattern, said):
                return self.error(plain.replace("{project}", self.project or "this project"))
        return self.error("Jira refused (%s): %s" % (what, said[:300] or "it gave no reason"))

    def _call(self, *argv, to_write=False):
        self._signed_in(to_write)
        return self.run(["acli", "jira"] + list(argv))

    def _rows(self, what, argv, *names):
        code, out, err = self._call(*argv)
        if code != 0:
            raise self._refusal(err or out, what)
        try:
            return rows_of(out, *names)
        except ValueError as exc:
            raise self.error("%s gave no JSON: %s" % (what, (out or "").strip()[:200])) from exc

    def _key(self, number):
        self._set_up()
        key = self.ids.value(number)
        if not key:
            raise self.error("%s is no issue of this project: it is written %s." % (number, self.ids.example()))
        return key

    # -- reading
    def _is_done(self, fields):
        status = fields.get("status") if isinstance(fields.get("status"), dict) else {"name": fields.get("status")}
        group = status.get("statusCategory") or {}
        return str(group.get("key") or "").lower() in ("done", "completed") or str(group.get("name") or "").lower() == "done" \
            or str(status.get("name") or "").lower() == self.done.lower()

    def _issue(self, raw, key=None):
        fields, kind = raw.get("fields") or {}, (raw.get("fields") or {}).get("issuetype")
        key = key or raw.get("key")
        return {"number": key, "title": fields.get("summary") or "", "state": "closed" if self._is_done(fields) else "open",
                "body": jira_text.markdown(fields.get("description")), "url": "%s/browse/%s" % (self.site, key),
                "labels": list(fields.get("labels") or []), "type": kind.get("name") if isinstance(kind, dict) else kind}

    def _view(self, key):
        """The issue as acli gives it, or None when there is none, or none this person may see."""
        code, out, err = self._call("workitem", "view", key, "--fields", "summary,status,issuetype,labels,description", "--json")
        if code != 0:
            if ABSENT.search(err or out or ""):
                return None
            raise self._refusal(err or out, "view-issue")
        try:
            return (rows_of(out, "issues") or [None])[0]
        except ValueError as exc:
            raise self.error("view-issue gave no JSON: %s" % (out or "").strip()[:200]) from exc

    def view_issue(self, number, comments=False):
        key = self._key(number)
        raw = self._view(key)
        if not raw:
            return None
        issue = self._issue(raw, key)  # an issue that moved to another project is still found by the key this work has
        if comments:
            issue["comments"] = self._comments(key)
        return issue

    def _comments(self, key):
        rows = self._rows("view-issue comments", ("workitem", "comment", "list", "--key", key, "--paginate", "--json"), "comments", "results", "values")
        sent, out = self._sent(key), []
        for c in rows:
            who, body = c.get("author"), jira_text.markdown(c.get("body"))
            out.append({"author": (who.get("displayName") or who.get("emailAddress")) if isinstance(who, dict) else who, "body": body,
                        "at": c.get("created"), "member": True if any(jira_text.same(body, s) for s in sent) else None})
        return out

    def _search(self, what, state, limit, fields=FIELDS, order="created DESC", extra=""):
        jql = 'project = "%s" AND statusCategory %s Done%s ORDER BY %s' % (self.project, "!=" if state == "open" else "=", extra, order)
        return self._rows(what, ("workitem", "search", "--jql", jql, "--fields", fields, "--limit", str(limit), "--json"), "issues", "results", "values")

    def list_issues(self, label=None, limit=100):
        self._set_up()
        extra = ' AND labels = "%s"' % re.sub(r'[\s"\\]+', "-", label) if label else ""
        return [self._issue(r) for r in self._search("list-issues", "open", limit, extra=extra)]

    def find_issues(self, query, limit=30):
        """Open issues whose title shares a word with the query."""
        self._set_up()
        words = list(dict.fromkeys(w.lower() for w in re.findall(r"\w{3,}", query or "") if w.lower() not in ("and", "not", "the", "for")))[:8]
        if not words:
            return []
        extra = " AND (%s)" % " OR ".join('summary ~ "%s"' % w for w in words)
        return [self._issue(r) for r in self._search("find-issues", "open", limit, extra=extra)]

    def latest(self, limit=30):
        """(the open issues, the ones done lately), newest first. `at` is None when acli does not give the time."""
        self._set_up()
        opened = [self._issue(r) for r in self._search("latest", "open", limit)]
        try:
            rows = self._search("latest", "done", limit, FIELDS + ",resolutiondate,description", "updated DESC")
        except self.error as exc:
            if "field" not in str(exc):
                raise
            rows = self._search("latest", "done", limit, order="updated DESC")
        done = []
        for r in rows:
            i = self._issue(r)
            done.append({"number": i["number"], "title": i["title"], "kind": "issue", "names": [],
                         "at": (r.get("fields") or {}).get("resolutiondate"), "body": i["body"], "url": i["url"]})
        return opened, done

    def me(self):
        """The address of the person signed in to Jira, or None."""
        try:
            self._signed_in()
        except self.error:
            return None
        m = re.search(r"(?im)^\W*email\s*:\s*(\S+@\S+)", self._status)
        return m.group(1) if m else None

    # -- what waits to be sent
    def _folder(self, key=None):
        import places  # it asks issue_id.py, as this file does
        return "/".join((places.issue_dir(key, self.root) if key else "%s/_unfiled" % places.path("issues", self.root), places.in_issue("context", self.root), "to-send"))

    def _keep(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self._hide(os.path.dirname(rel))
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return rel

    def _hide(self, folder):
        """Keep what waits out of git, as the local tracker keeps its own files out."""
        code, out, _ = self.run(["git", "-C", self.root, "rev-parse", "--git-path", "info/exclude"])
        if code != 0:
            return
        path, line = os.path.join(self.root, out.strip()), "**/to-send/"
        there = read(path) or ""
        if line not in there.splitlines():
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(("" if not there or there.endswith("\n") else "\n") + "# Garura: what waits for a yes before it is sent to the tracker\n%s\n" % line)

    @staticmethod
    def _name(kind, *parts):
        return "%s-%s" % (kind, hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()[:10])

    def _line(self, rel, *argv):
        """An acli line whose answer goes to a file beside what it sends."""
        return "%s > %s 2>&1" % (" ".join(shlex.quote(a) for a in ("acli", "jira") + argv), shlex.quote(rel + ".answer"))

    def _sent(self, key):
        """The texts of the comments that were sent to this issue from here."""
        found = glob.glob(os.path.join(glob.escape(os.path.join(self.root, self._folder(key))), "comment-*.md"))
        return [read(p) for p in found if os.path.isfile(p[:-3] + ".json.answer")]

    # -- writing: prepared here, sent by the line
    def _type(self, kind):
        """What this project calls a kind: Bug, Story, Task."""
        want = TYPES.get(str(kind or "").lower(), ("Task", "Story"))
        code, out, _ = self._call("project", "view", "--key", self.project, "--json", to_write=True)
        try:
            found = documents(out)[0].get("issueTypes") if code == 0 else None
        except (ValueError, IndexError, AttributeError):
            found = None
        have = [t["name"] for t in found or [] if isinstance(t, dict) and t.get("name") and not t.get("subtask")]
        if not have:
            return want[1] if kind and want[0] == "Feature" else want[0]
        return next((w for w in want if w in have), have[0])

    def _asked_before(self, title, answer):
        """The key of the issue this title already became, or None when it was never sent. `answer` is the file acli's answer went to."""
        said = read(answer)
        key = None
        if said is not None:
            try:
                key = next((self.ids.value(d.get("key")) for d in documents(said) if isinstance(d, dict) and d.get("key")), None)
            except ValueError:
                key = (self.ids.named(said) or [None])[0]
        if key:
            there = self.view_issue(key)
            if there and there["state"] == "open":
                return there
            os.remove(answer)  # that one is finished: the same title is new work
            return None
        found = next((i for i in self.find_issues(title, 50) if " ".join(i["title"].split()) == " ".join(title.split())), None)
        if found or said is None:
            return found
        if said.strip():
            os.remove(answer)
            raise self.error("Jira did not take the new issue: %s File it in Jira yourself and type its key, or try again." % self._why(said))
        if time.time() - os.path.getmtime(answer) < SHOWN_BY:
            raise self.error("The new issue was sent and Jira's answer was lost, so it may already be there. Look in %s, and type its key; "
                             "or try again in five minutes." % self.project)
        os.remove(answer)
        return None

    @staticmethod
    def _why(said):
        """What Jira said was wrong, one sentence for each."""
        try:
            found = documents(said)[0]
            lines = list(found.get("errorMessages") or []) + ["%s: %s" % kv for kv in (found.get("errors") or {}).items()]
        except (ValueError, IndexError, AttributeError):
            lines = []
        text = " ".join(" ".join(str(l).split()) for l in lines or [said])[:300].strip()
        return text if text.endswith((".", "!", "?")) else text + "."

    def create_issue(self, title, body, kind=None, labels=()):
        self._signed_in(to_write=True)
        title = " ".join((title or "").split())
        labels = [re.sub(r"\s+", "-", l.strip()) for l in labels if l and l.strip()]
        rel = "%s/%s.json" % (self._folder(), self._name("issue", title))
        there = self._asked_before(title, os.path.join(self.root, rel + ".answer"))
        if there:
            return there
        named = self._type(kind)
        if kind and named.lower() != kind.lower() and named == "Task" and kind.lower() not in labels:
            labels.append(kind.lower())
        self._keep(rel, json.dumps({"projectKey": self.project, "type": named, "summary": title, "labels": labels,
                                    "description": jira_text.document(body)}, ensure_ascii=False, indent=1) + "\n")
        raise self.waiting("A new issue waits for a yes before it goes to %s." % self.project,
                           "**New %s in %s: %s**%s\n\n%s" % (named, self.project, title, "\n\nLabels: %s" % ", ".join(labels) if labels else "", body or ""),
                           [self._line(rel, "workitem", "create", "--from-json", rel, "--json")])

    def _comment(self, key, body):
        """(what to show, the line), or None when the comment is on the issue."""
        if any(jira_text.same(c["body"], body) for c in self._comments(key)):
            return None
        rel = "%s/%s" % (self._folder(key), self._name("comment", key, body))
        self._keep(rel + ".md", body)
        self._keep(rel + ".json", json.dumps(jira_text.document(body), ensure_ascii=False) + "\n")
        return "**Comment on %s:**\n\n%s" % (key, body), \
            self._line(rel + ".json", "workitem", "comment", "create", "--key", key, "--body-file", rel + ".json", "--json")

    def comment_issue(self, number, body):
        key = self._key(number)
        self._signed_in(to_write=True)
        waits = self._comment(key, body)
        if waits:
            raise self.waiting("A comment on %s waits for a yes before it goes to Jira." % key, waits[0], [waits[1]])

    def close_issue(self, number, comment=None):
        key = self._key(number)
        self._signed_in(to_write=True)
        raw = self._view(key)
        if not raw:
            raise self.error("There is no issue %s, or your Jira account may not see it." % key)
        fields = raw.get("fields") or {}
        if self._is_done(fields):
            return
        waits = [w for w in [self._comment(key, comment) if comment else None] if w]
        status = fields.get("status")
        now = (status.get("name") if isinstance(status, dict) else status) or "its state"
        rel = "%s/%s" % (self._folder(key), self._name("move", key, self.done))
        said = read(os.path.join(self.root, rel + ".answer"))
        self._keep(rel, "%s to %s\n" % (key, self.done))
        waits.append(("**Move %s from %s to %s.**" % (key, now, self.done),
                      self._line(rel, "workitem", "transition", "--key", key, "--status", self.done, "--yes", "--json")))
        plain = "%s waits for a yes before it moves to %s." % (key, self.done)
        if said and said.strip():
            plain = "%s is still open: Jira did not move it from %s to %s. It said: %s Move it in Jira, or name the team's own state in jira.done." % (
                key, now, self.done, self._why(said))
        raise self.waiting(plain, "\n\n".join(w[0] for w in waits), [w[1] for w in waits])

    def closing_says(self, number):
        return "%s moves to %s in the tracker, with a comment that names the merge." % (self._key(number), self.done)

    def edit_issue_body(self, number, body):
        raise NoSuchVerb("an issue's description in Jira is the team's own, and is never rewritten")
