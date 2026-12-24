#!/usr/bin/env python3
"""What the id of an issue looks like: the one place that knows (#1203).

On most trackers an issue is a whole number: 12, written #12. On a tracker that names its issues by a key, an issue is that
key: PAY-123. Which of the two a project uses is in its settings: a tracker named in `tracker.issues` whose own block names a
`project` gives keys. Without that, only numbers are ids, as they always were.

    ids = issue_id.of(root)     the project's own Ids
    ids.value("#12")            12, or "PAY-123" in a project with keys; None when the text is no id of this project
    ids.typed(text)             the id a person's words start with, or None
    ids.in_branch(branch)       the id in a branch's name, feature/<id>-... or fix/<id>-..., or None; with loose=True also in
                                a name with no kind or with more parts, 12-x and dana/fix/12-x; with strict=True never
                                behind a word that is no kind, john.smith/404-page
    ids.named(text)             every id a text names, in order: #12, or PAY-123; whole=True leaves out #12a
    ids.closed(text)            the ids a text says it closes: "Closes #12", or the line "Issue: PAY-123"

    issue_id.shown(id)          "#12" or "PAY-123": how a person reads it
    issue_id.closing(id)        the line that ends a pull request: "Closes #12", or "Issue: PAY-123"
    issue_id.of_folder(name)    the id a folder of an issue is named by, or None (_unfiled)
    ids.on_line(text)           the id of the line "Issue: #12" or "Issue: PAY-123" of a plan, a task list or a commit
    issue_id.names(id)          a pattern that finds this one issue in a text: #12 and not #123
    issue_id.order(id)          to sort by: PAY-9 before PAY-10
    issue_id.argument           the type of an argument that names an issue: a number, or a key in any case
    issue_id.typed_text         the type of one that is kept as text: a key as it is written, anything else as it was typed

A number is an int and a key is text. In free text a key counts only with the project's own word before the dash, so UTF-8,
SHA-256 and ADR-080 are never issues; the name of an issue's folder may be any key. A branch
such as release/2026-12-cut names a month and no issue (#1202). No pull request says "Closes" before a key: the code host
could close a number of its own.

Python 3, standard library only. Not run on its own.
"""
import argparse
import os
import re

CONFIG = os.path.join(".garura", "core", "config.yaml")
WORD = re.compile(r"[A-Z][A-Z0-9_]*\Z")
KEY = r"[A-Z][A-Z0-9_]*-[1-9]\d*"
ANY = r"(?:#\d+|%s)" % KEY  # an issue as it is shown, where nothing else can stand
CLOSE = r"(?i:\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+)"
MONTH = r"(?!(?:19|20)\d\d-(?:0[1-9]|1[0-2])(?:-|\Z))"  # a year and a month


class Ids:
    """The ids of one project: numbers, or the keys of `project`."""

    def __init__(self, project=None):
        word = str(project or "").strip().upper()
        if word and not WORD.match(word):
            raise ValueError("%s is no project key: it is letters, digits and _, and starts with a letter, such as PAY" % project)
        self.project = word or None
        self.core = core = r"%s-[1-9]\d*" % re.escape(word) if word else r"\d+"
        self._whole = re.compile(r"#?(%s)\Z" % core, re.I)
        self._start = re.compile(r"#?(%s)(?![\w-])" % core if word else r"#?(\d+)\b", re.I)
        self._named = re.compile(r"(?<![\w-])(%s)(?!\w)" % core if word else r"#(\d+)")
        self._line = re.compile(r"(?m)^\s*Issue:\s*(?:#(\d+)\b%s)" % (r"|(%s)(?!\w)" % core if word else ""))
        self.reference = r"(?:#\d+%s)" % ("|" + core if word else "")  # an issue or a pull request, as a title ends with it
        self._closed = re.compile(r"(?m)^\s*Issue:\s*(%s)(?!\w)" % core if word else CLOSE + r"#(\d+)\b")
        self._branch = re.compile(r"(?:(?:feature|fix)/|[\w.-]+/%s)(%s)-" % (MONTH, core))
        self._strict = re.compile(r"(?:(?:feature|fix)/|[a-z]+/%s)(%s)-" % (MONTH, core))
        self._loose = re.compile(r"(?:(?:.*/)?(?:feature|fix)/|(?:.*/)?%s)(%s)-[^/]*\Z" % (MONTH, core))
        self._merged = re.compile(r"(?:^|[\s'\"/])(?:(?:feature|fix)/|[a-z]+/%s)(%s)-[\w.-]+" % (MONTH, core))

    def _id(self, text):
        return text.upper() if self.project else int(text)

    def _first(self, m):
        return self._id(m.group(1)) if m else None

    def value(self, text):
        return self._first(self._whole.match(str(text if text is not None else "").strip()))

    def typed(self, text):
        return self._first(self._start.match(str(text or "").strip()))

    def in_branch(self, branch, loose=False, strict=False):
        return self._first((self._loose if loose else self._strict if strict else self._branch).match(branch or ""))

    def in_merge(self, title):
        """The id in the name of the branch that a merge commit's title names."""
        return self._first(self._merged.search(title or ""))

    def named(self, text, whole=False):
        text = text or ""
        return [self._id(m.group(1)) for m in self._named.finditer(text) if not whole or not re.match(r"\w", text[m.end():])]

    def on_line(self, text):
        m = self._line.search(text or "")
        return (int(m.group(1)) if m.group(1) else m.group(2)) if m else None

    def closed(self, text):
        return [self._id(n) for n in self._closed.findall(text or "")]

    def example(self):
        return "%s-123" % self.project if self.project else "12"


def of_config(data):
    """The Ids of a project's settings, as tracker.parse_config reads them."""
    block = data.get("tracker") if isinstance(data.get("tracker"), dict) else {}
    where = block.get("issues")
    import settings  # it reads tracker.py, which reads this file
    own = data.get(where) if where in settings.ISSUES_ONLY and isinstance(data.get(where), dict) else {}
    project = own.get("project")
    try:
        return Ids(project if isinstance(project, str) else None)
    except ValueError:  # tracker.read_config says what is wrong with it
        return Ids()


def of(root="."):
    import tracker  # tracker and settings import each other, and both may ask this file
    try:
        with open(os.path.join(root or ".", CONFIG), encoding="utf-8") as fh:
            return of_config(tracker.parse_config(fh.read()))
    except OSError:
        return Ids()


def shown(issue):
    text = str(issue).lstrip("#")
    return "#" + text if text.isdigit() else text


def closing(issue):
    said = shown(issue)
    return ("Closes %s" if said.startswith("#") else "Issue: %s") % said


def of_folder(name):
    name = str(name if name is not None else "")
    return int(name) if name.isdigit() else name if re.match(KEY + r"\Z", name) else None


def names(issue):
    said = shown(issue)
    return re.compile((r"%s(?!\d)" if said.startswith("#") else r"(?<![\w-])%s(?!\w)") % re.escape(said))


def order(issue):
    word, _, number = str(issue).rpartition("-")
    return (word, int(number)) if number.isdigit() else (str(issue), 0)


def argument(text):
    found = re.match(r"#?(?:(\d+)|(%s))\Z" % KEY, str(text or "").strip(), re.I)
    if not found:
        raise argparse.ArgumentTypeError("%r is no issue: write its number, such as 12, or its key, such as PAY-123" % text)
    if found.group(1):
        return int(found.group(1))
    key, project = found.group(2).upper(), of().project
    if os.path.isfile(CONFIG) and key.rpartition("-")[0] != project:  # the settings are here, and they know no such key
        raise argparse.ArgumentTypeError("%s is no issue of this project: it is written %s" % (key, of().example()))
    return key


def typed_text(text):
    found = re.match(r"#?(%s)\Z" % KEY, str(text or "").strip(), re.I)
    return found.group(1).upper() if found else text
