#!/usr/bin/env python3
"""The issues of a project that keeps them in Jira Cloud, read through Atlassian's command-line tool, `acli` (#1203).

tracker.py calls this when the settings name `jira` in tracker.issues. It is the only file that knows `acli` and Jira's own
words, so another tool or another Jira changes this file alone. A person signs in once with `acli jira auth login --web`;
nothing here asks for, sees or keeps a token. Not run on its own.

    jira:
      site: https://<the team's address>
      project: PAY       the word before the dash of its issues
      done: Done         the state a finished issue moves to; Done when nothing is set

Reading is done here. **Nothing is ever written here.** A verb that writes hands back what waits: it raises `waiting` with
    page   what would be written and on which site, in plain words, for the person to read
    send   the lines that write it, each for a call of its own in plain sight, once the person said yes. Each line first
           checks that `acli` is signed in to the project's own site, and then holds the `acli` command itself
and the caller runs its script again after the lines ran. That second run reads what `acli` answered. So a person's own rules
on what an AI may run see every write, and a write whose answer was lost is never offered again.

What is prepared and what was answered stay in the repository's .git folder, in garura-to-send/<issue>/, which no commit,
no branch and no other person can put a file into. An answer is one of three:
    done      Jira took it. The id in the answer says which comment is this person's, and nothing else does: such a comment
              counts as one of a `member`. Without an id it was sent, and whose it is stays unknown.
    refused   Jira said no, and why. Only then may the same write be offered again.
    unknown   the connection broke, or the answer says neither. It may be in Jira: that is said, and nothing new is offered.

A search shows a new issue only after seconds or minutes, so a new issue is known by the key `acli` answered.

Who may do what: Jira says who opened an issue and who wrote a comment, and only an administrator can ask whether that person
may write in the project. So author_of gives the name, and `member` is True only for an issue filed from this repository, by
the key Jira answered; for every other it is None, not known.

Python 3, standard library only.
"""
import datetime
import hashlib
import json
import os
import re
import shlex
from urllib.parse import urlsplit

import issue_id
import jira_text

DONE = "Done"
NOT_SENT = "The comment on %s was not sent."
LONGEST_TITLE = 255
LONGEST_TEXT = 30000  # Jira takes a little more than this in one comment or description
CUT = "\n\n(Cut here: the whole text is with the work in the repository.)"
HERE = os.path.dirname(os.path.abspath(__file__))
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
BROKE = re.compile(r"(?i)time[d ]*-?out|deadline exceeded|connection (?:was |is )?(?:refused|reset|closed|lost|aborted)|reset by peer|\bEOF\b|broken pipe|"
                   r"no such host|network is (?:unreachable|down)|network error|dial tcp|\b50[0-9]\b|internal server error|bad gateway|service unavailable|"
                   r"context canceled|interrupted|killed|invalid character|looking for beginning|unexpected end|cannot unmarshal|unmarshal")
NO = re.compile(r"(?i)\b(?:400|401|403|404|409|413|422|429)\b|unauthori[sz]ed|unauthenticated|forbidden|permission|is required|not allowed|"
                r"no allowed|invalid|does not exist|cannot be|can[’']t be|not found|rate limit|bad request")
NOT = re.compile(r"(?i)\b(?:not|no|never|fail(?:ed|ure)?|error|unable|cannot|refused|denied|(?:ca|is|was|could|did|does|has|wo)n[’']t)\b")
OFF = re.compile(r"(?i)won['’]?t|will not|not planned|duplicate|declined|cancel|cannot reproduce|incomplete|rejected|obsolete|abandon|withdrawn")
YES = re.compile(r"(?i)✓|\b(?:success(?:ful|fully)?|created|added|commented|transitioned|moved)\b")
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


def dicts(value):
    """Every dict inside a JSON value, the outer ones first."""
    if isinstance(value, dict):
        yield value
    for v in value.values() if isinstance(value, dict) else value if isinstance(value, list) else ():
        yield from dicts(v)


def answers(text):
    """The JSON values in what acli printed, also behind a line of warning."""
    out, at, reader, opens = [], 0, json.JSONDecoder(), re.compile(r"(?m)^[ \t]*(?=[{\[])")
    while True:
        m = opens.search(text or "", at)
        if not m:
            return out
        try:
            value, at = reader.raw_decode(text, m.end())
            out.append(value)
        except ValueError:
            at = m.end() + 1


def bare(text):
    """The text without the keys in it: the 403 of PAY-403 is no answer of the network."""
    return re.sub(r"\b[A-Za-z][A-Za-z0-9_]*-\d+\b", "", text or "")


def outcome(said):
    """What an answer of acli says: ("done", its dicts), ("refused", why) or ("unknown", why). A line with a tick stands above a warning
    beside it, and not above an error; a line with only a word of success counts when nothing in it speaks against it. Whatever
    is still in doubt is unknown: taken for done it would lose the write, and taken for a no it would be sent twice."""
    said, wrong = (said or "").strip(), []
    found = [d for v in answers(said) for d in dicts(v)]
    for d in found:
        many, each = d.get("errorMessages"), d.get("errors")
        wrong += [str(m) for m in many if m] if isinstance(many, list) else []
        wrong += ["%s: %s" % kv for kv in each.items()] if isinstance(each, dict) else [str(e) for e in each] if isinstance(each, list) else []
        wrong += [str(d["error"])] if d.get("error") and isinstance(d["error"], str) else []
        if isinstance(d.get("status"), str) and re.match(r"(?i)fail|error", d["status"]):
            wrong.append(str(d.get("message") or d["status"]))
    if wrong:
        text = " ".join(" ".join(w.split()) for w in dict.fromkeys(wrong))[:300]
        return "unknown" if BROKE.search(bare(text)) else "refused", text
    lines = [bare(line).strip() for line in said.splitlines() if line.strip()]
    ticked = any(line.startswith("✓") for line in lines)
    text = " ".join(said.split())[:300]
    if ticked and any(re.match(r"(?i)\W*(?:error|failed|failure)\b", line) for line in lines if not line.startswith("✓")):
        return "unknown", text
    if found or ticked or any(YES.search(line) and not NOT.search(line) and not NO.search(line) for line in lines):
        return "done", found
    return "refused" if NO.search(bare(text)) and not BROKE.search(bare(text)) else "unknown", text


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

    def signed_in(self):
        """The site acli is signed in to, when it is this project's; else an error. Asked before anything is read or prepared,
        and by each line that writes, right before it does. What acli printed is never repeated: it may hold more than a name."""
        ours = self._set_up()
        if self._status is None:
            code, out, err = self.run(["acli", "jira", "auth", "status"])
            if code != 0:
                raise self.error(self._plain(err or out or "") or SAYS[1][1])
            self._status = out or err or ""
        named = re.search(r"(?im)^\W*(?:site|url)\s*:\s*(?:https?://)?([\w.-]+)", self._status)
        theirs = named.group(1).lower() if named else None
        if not theirs:
            raise self.error("acli does not say which site you are signed in to, so nothing is read from Jira or prepared for it.")
        if theirs != ours:
            raise self.error("You are signed in to %s, and this project keeps its issues on %s: %s" % (theirs, ours, SIGN_IN))
        return ours

    def _refusal(self, said, what):
        said = " ".join(str(said).split())
        return self.error(self._plain(said) or "Jira refused (%s): %s" % (what, said[:300] or "it gave no reason"))

    def _plain(self, said):
        """The plain words for a failure this file knows, or None."""
        return next((plain.replace("{project}", self.project) for pattern, plain in SAYS if re.search("(?i)" + pattern, bare(said))), None)

    def _call(self, *argv):
        self.signed_in()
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
            if ABSENT.search(bare(err or out)):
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
        mine, out = set(self._ids(key)), []
        for c in rows:
            who, body = c.get("author"), jira_text.markdown(c.get("body"))
            out.append({"author": (who.get("displayName") or who.get("emailAddress")) if isinstance(who, dict) else who, "body": body,
                        "at": c.get("created"), "id": str(c.get("id") or ""),
                        "member": True if str(c.get("id") or "") in mine else None})
        return out

    def _search(self, what, state, limit, fields=FIELDS, order="created DESC", extra=""):
        jql = 'project = "%s" AND statusCategory %s Done%s ORDER BY %s' % (self.project, "!=" if state == "open" else "=", extra, order)
        return self._rows(what, ("workitem", "search", "--jql", jql, "--fields", fields,
                                 *(("--limit", str(limit)) if limit else ("--paginate",)), "--json"), "issues", "results", "values")

    def list_issues(self, label=None, limit=None):
        """Every open issue, over all pages: one left out here would look closed to a caller. `limit` is not used."""
        self._set_up()
        extra = ' AND labels = "%s"' % re.sub(r'[\s"\\]+', "-", label) if label else ""
        return [self._issue(r) for r in self._search("list-issues", "open", None, extra=extra)]

    def find_issues(self, query, limit=30):
        """Open issues whose title shares a word with the query."""
        self._set_up()
        words = list(dict.fromkeys(w.lower() for w in re.findall(r"\w{3,}", query or "") if w.lower() not in ("and", "not", "the", "for")))[:8]
        if not words:
            return []
        extra = " AND (%s)" % " OR ".join('summary ~ "%s"' % w for w in words)
        return [self._issue(r) for r in self._search("find-issues", "open", limit, extra=extra)]

    def author_of(self, number):
        """{"by": who opened the issue, "member": True when it was filed from this repository, else None: Jira does not say}."""
        key = self._key(number)
        rows = self._rows("author", ("workitem", "view", key, "--fields", "creator", "--json"), "issues") if self._view(key) else []
        who = ((rows or [{}])[0].get("fields") or {}).get("creator") or {}
        return {"by": who.get("displayName") or who.get("emailAddress"), "member": True if key in self._held(self._path(None, "filed.json"), []) else None}

    def _with_more(self, state, limit, more, order):
        """A search that also wants fields acli may not give: when it refuses, without `resolution`, and then without any of them."""
        less = ",".join(f for f in more.split(",") if f != "resolution")
        for fields in dict.fromkeys((FIELDS + "," + more, FIELDS + "," + less)):
            try:
                return self._search("latest", state, limit, fields, order)
            except self.error as exc:
                if "field" not in str(exc):
                    raise
        return self._search("latest", state, limit, order=order)

    @staticmethod
    def _utc(text):
        """Jira's time, with the person's own time zone, as the other trackers give it: 2026-12-02T04:30:00Z."""
        try:
            return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%S.%f%z").astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        except (TypeError, ValueError):
            return None

    def ids_in(self, title, body):
        """The issues a pull request is about: those its title names, and the ones its body has on a line of their own."""
        self._set_up()
        return self.ids.named(title) + self.ids.closed(body)

    @staticmethod
    def _called_off(raw):
        """Closed as not wanted, by its resolution, else by the name of its state: that is no finished work."""
        fields = raw.get("fields") or {}
        said = [f.get("name") if isinstance(f, dict) else f for f in (fields.get("resolution") or fields.get("status"),)]
        return bool(OFF.search(str(said[0] or "")))

    def latest(self, limit=30):
        """(the open issues, the ones done lately), newest first. `at` is None when acli does not give the time. Work that was called off is
        in neither."""
        self._set_up()
        opened = [self._issue(r) for r in self._with_more("open", limit, "description", "created DESC")]
        rows = [r for r in self._with_more("done", limit, "resolution,resolutiondate,description", "updated DESC") if not self._called_off(r)]
        done = []
        for r in rows:
            i = self._issue(r)
            done.append({"number": i["number"], "title": i["title"], "kind": "issue", "names": [],
                         "at": self._utc((r.get("fields") or {}).get("resolutiondate")), "body": i["body"], "url": i["url"]})
        return opened, done

    # -- what waits to be sent
    def _path(self, key, name):
        """Where a file of what waits stands: in the repository's own .git folder, shared by its worktrees. A link on the way
        is refused, since it would lead a write somewhere else."""
        code, out, _ = self.run(["git", "-C", self.root, "rev-parse", "--git-common-dir"])
        if code != 0 or not (out or "").strip():
            raise self.error("What waits for Jira is kept in the repository's .git folder, and this folder is no git repository.")
        path = os.path.join(os.path.realpath(os.path.join(self.root, out.strip())), "garura-to-send", key or "new", name)
        for each in (path, path + ".answer", path + ".seen"):
            if os.path.realpath(each) != each:
                raise self.error("A link stands at %s and leads out of the repository's .git folder, so nothing was prepared. Remove it." % self._shown(each))
        return path

    def _shown(self, path):
        return os.path.relpath(path, os.path.realpath(self.root))

    def _write(self, path, value):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(value, ensure_ascii=False, indent=1) + "\n")

    @staticmethod
    def _held(path, empty):
        try:
            value = json.loads(read(path) or "")
        except ValueError:
            return empty
        return value if isinstance(value, type(empty)) else empty

    def _comments_sent(self, key):
        """[{"words": the hash of its text, "id": the id Jira answered, or None}] of each comment this repository sent, in order."""
        return [c for c in self._held(self._path(key, "comments-sent.json"), []) if isinstance(c, dict)]

    def _ids(self, key):
        return [c["id"] for c in self._comments_sent(key) if c.get("id")]

    @staticmethod
    def _hash(text):
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:10]

    def _line(self, path, *argv):
        """One line for a shell: the site is checked, then acli writes, and its answer goes to a file beside what it sends."""
        check = "python3 %s signed-in" % shlex.quote(os.path.relpath(os.path.join(HERE, "tracker.py"), os.path.realpath(self.root)))
        return "%s && %s > %s 2>&1" % (check, " ".join(shlex.quote(a) for a in ("acli", "jira") + argv), shlex.quote(self._shown(path) + ".answer"))

    @staticmethod
    def _forget(path):
        for name in (path, path + ".answer", path + ".seen"):
            if os.path.lexists(name):
                os.remove(name)

    def _may_be_there(self, what, where, path):
        return self.error("%s was sent, and Jira's answer does not say whether it took it, so it may already be there. Look %s. If it is not there, "
                          "remove %s and run this again." % (what, where, self._shown(path) + ".answer"))

    def _why(self, said):
        """What was wrong, in the plain words of this file where it has some, else in Jira's own."""
        text = self._plain(said) or said or "it gave no reason"
        return text if text.endswith((".", "!", "?")) else text + "."

    def _on_site(self):
        return "On %s:" % self.site

    @staticmethod
    def _cut(text):
        text = text or ""
        return text if len(text) <= LONGEST_TEXT else text[:LONGEST_TEXT].rstrip() + CUT

    # -- a new issue
    def _type(self, kind):
        """What this project calls a kind: Bug, Story, Task."""
        want = TYPES.get(str(kind or "").lower(), ("Task", "Story"))
        code, out, _ = self._call("project", "view", "--key", self.project, "--json")
        try:
            found = documents(out)[0].get("issueTypes") if code == 0 else None
        except (ValueError, IndexError, AttributeError):
            found = None
        have = [t["name"] for t in found or [] if isinstance(t, dict) and t.get("name") and not t.get("subtask")]
        if not have:
            return want[1] if kind and want[0] == "Feature" else want[0]
        return next((w for w in want if w in have), have[0])

    @staticmethod
    def _title(text):
        return " ".join((text or "").split())

    def _with_title(self, title):
        return next((i for i in self.find_issues(title, 50) if self._title(i["title"]) == title), None)

    def _asked_before(self, title, path):
        """The issue this title already became, or None when it may be offered."""
        said = read(path + ".answer")
        if said is None:
            return self._with_title(title)
        kind, what = outcome(said)
        if kind == "refused":
            self._forget(path)
            raise self.error("Jira did not take the new issue: %s File it in Jira yourself and type its key, or try again." % self._why(what))
        named = [self.ids.value(d.get("key")) for d in what if self.ids.value(d.get("key"))] if kind == "done" else []
        for key in dict.fromkeys(named or self.ids.named(said)):
            there = self.view_issue(key)
            if there and self._title(there["title"]) == title:
                filed = self._path(None, "filed.json")
                if named and key not in self._held(filed, []):
                    self._write(filed, self._held(filed, []) + [key])
                if there["state"] == "open":
                    return there
                self._forget(path)  # that one is finished: the same title is new work
                return None
        found = self._with_title(title)
        if found:
            return found
        raise self._may_be_there("The new issue%s" % (" (%s)" % ", ".join(named) if named else ""),
                                 "in %s, and type its key when you find it" % self.project, path)

    def create_issue(self, title, body, kind=None, labels=()):
        self.signed_in()
        title, body = self._title(title), self._cut(body)
        if len(title) > LONGEST_TITLE:
            raise self.error("The title is %d characters, and Jira takes at most %d: give the issue a shorter one." % (len(title), LONGEST_TITLE))
        labels = [re.sub(r"\s+", "-", l.strip()) for l in labels if l and l.strip()]
        path = self._path(None, "issue-%s.json" % self._hash(title))
        there = self._asked_before(title, path)
        if there:
            return there
        named = self._type(kind)
        if kind and named.lower() != kind.lower() and named == "Task" and kind.lower() not in labels:
            labels.append(kind.lower())
        self._write(path, {"projectKey": self.project, "type": named, "summary": title, "labels": labels, "description": jira_text.document(body)})
        raise self.waiting("A new issue waits for a yes before it goes to %s." % self.project,
                           "%s\n\n**New %s in %s: %s**%s\n\n%s" % (self._on_site(), named, self.project, title,
                                                                  "\n\nLabels: %s" % ", ".join(labels) if labels else "", body),
                           [self._line(path, "workitem", "create", "--from-json", self._shown(path), "--json")])

    # -- a comment
    def _comment_line(self, key, path):
        return self._line(path, "workitem", "comment", "create", "--key", key, "--body-file", self._shown(path), "--json")

    def _comment(self, key, body, path):
        """How this very comment stands: ("wait", None), ("done", None), ("refused", why) or ("unknown", why)."""
        doc = jira_text.document(body)
        said = read(path + ".answer") if self._held(path, {}) == doc else None  # else the answer is to other words that stood here
        if said is not None:
            kind, what = outcome(said)
            if kind != "done":
                return kind, what
            number = next((str(d["id"]) for d in what if d.get("id") and ("body" in d or "author" in d or "/comment/" in str(d.get("self") or "") or len(what) == 1)), None)
            words = self._hash(json.dumps(doc, sort_keys=True))
            if read(path + ".seen") is None:  # the first look after the line ran: this is the write that was asked for
                self._write(self._path(key, "comments-sent.json"), self._comments_sent(key) + [{"words": words, "id": number}])
                self._write(path + ".seen", {"id": number})
                return "done", None
            if (self._comments_sent(key) or [{}])[-1].get("words") == words and not self._said_since(key, body, number):
                return "done", None  # the script ran once more
        self._forget(path)  # never sent, or the same words again after other words: a comment of its own
        self._write(path, doc)
        return "wait", None

    def _said_since(self, key, body, number):
        """Did somebody give another verdict after ours? One of the same heading, such as "## QA verdict for PAY-1", with other words. A
        remark or a bot's line is none, and with no id nobody can tell what came after."""
        heading = lambda text: re.match(r"#+ [^:\n]+:", (text or "").lstrip())  # noqa: E731
        mine, after = heading(body), False
        for c in self._comments(key) if mine and number else []:
            theirs = heading(c["body"])
            if after and theirs and theirs.group(0) == mine.group(0) and not jira_text.same(c["body"], body):
                return True
            after = after or c["id"] == number
        return False

    def comment_issue(self, number, body):
        key, body = self._key(number), self._cut(body)
        self.signed_in()
        path = self._path(key, "comment-%s.json" % self._hash(body))
        state, what = self._comment(key, body, path)
        if state == "refused":
            self._forget(path)
            raise self.error("Jira did not take the comment on %s: %s" % (key, self._why(what)))
        if state == "unknown":
            raise self._may_be_there("The comment on %s" % key, "at %s/browse/%s" % (self.site, key), path)
        if state == "wait":
            raise self.waiting("A comment on %s waits for a yes before it goes to Jira." % key,
                               "%s\n\n**Comment on %s:**\n\n%s" % (self._on_site(), key, body), [self._comment_line(key, path)])

    # -- the end of an issue
    def _closing(self, key):
        """The files of the comment and the move that end an issue. They have one name each, so a page can show their lines before the merge."""
        return self._path(key, "comment-closing.json"), self._path(key, "move.json")

    def _move_line(self, key, path):
        return self._line(path, "workitem", "transition", "--key", key, "--status", self.done, "--yes", "--json")

    def close_issue(self, number, comment=None):
        """Move the issue to done, with a comment. None when it is there; owed() says what became of the comment."""
        key = self._key(number)
        self.signed_in()
        raw = self._view(key)
        if not raw:
            raise self.error("There is no issue %s, or your Jira account may not see it." % key)
        fields = raw.get("fields") or {}
        if self._is_done(fields):
            return
        page, send, (words, move) = [self._on_site()], [], self._closing(key)
        if comment and self._comment(key, comment, words)[0] == "wait":
            page.append("**Comment on %s:**\n\n%s" % (key, comment))
            send.append(self._comment_line(key, words))
        status, said = fields.get("status"), read(move + ".answer")
        now = (status.get("name") if isinstance(status, dict) else status) or "its state"
        kind, why = outcome(said) if said is not None else (None, None)
        self._forget(move)
        self._write(move, {"from": now, "to": self.done})
        page.append("**Move %s from %s to %s.**" % (key, now, self.done))
        send.append(self._move_line(key, move))
        plain = "%s waits for a yes before it moves to %s." % (key, self.done)
        if kind == "refused":
            plain = "%s is still open: Jira did not move it from %s to %s. It said: %s Move it in Jira, or name the team's own state in jira.done." % (
                key, now, self.done, self._why(why))
        elif kind == "unknown":
            plain = "%s is still open, and Jira did not answer when it was asked to move it to %s. Asking again does no harm." % (key, self.done)
        raise self.waiting(plain, "\n\n".join(page), send)

    def owed(self, number, comment):
        """What is still owed of the comment that was to go with the move, in one line, or None."""
        key = self._key(number)
        path = self._closing(key)[0]
        if read(path + ".answer") is None or self._held(path, {}) != jira_text.document(comment):
            return NOT_SENT % key
        kind, what = outcome(read(path + ".answer"))
        if kind == "done":
            if read(path + ".seen") is None:
                self._comment(key, comment, path)  # its id is kept
            return None
        return ("The comment on %s is still owed, because Jira did not take it: %s" if kind == "refused" else
                "The comment on %s may be missing, because Jira did not say whether it took it: %s") % (key, self._why(what))

    def closing_says(self, number, comment):
        """For the page a person approves before a merge: (what closing the issue will write, in one sentence, the lines that write it)."""
        key = self._key(number)
        try:
            self.signed_in()
        except self.error as exc:
            return "%s will stay open after the merge: %s" % (key, exc), []
        words, move = self._closing(key)
        return "After the merge, on %s: %s moves to %s, with the comment \"%s\". Your yes covers the two lines below that write this." % (
            self.site, key, self.done, comment), [self._comment_line(key, words), self._move_line(key, move)]

    def edit_issue_body(self, number, body):
        raise NoSuchVerb("an issue's description in Jira is the team's own, and is never rewritten")
