#!/usr/bin/env python3
"""What the id of an issue looks like: the one place that knows (#1203).

On most trackers an issue is a whole number: 12, written #12. On a tracker that names its issues by a key, an issue is that
key: PAY-123. Which of the two a project uses is in its settings: a tracker named in `tracker.issues` whose own block names a
`project` gives keys. Without that, only numbers are ids, as they always were.

    ids = issue_id.of(root)     the project's own Ids
    ids.value("#12")            12, or "PAY-123" in a project with keys; None when the text is no id of this project
    ids.in_branch(branch)       the id in a branch's name, feature/<id>-... or fix/<id>-..., or None
    ids.named(text)             every id a text names, in order: #12, or PAY-123
    ids.closed(text)            the ids a text says it closes: "Closes #12", or the line "Issue: PAY-123"
    ids.on_line(text)           the id of the first line "Issue: #12" or "Issue: PAY-123"
    ids.is_folder(name)         True when a folder's name is the id of an issue

    issue_id.shown(id)          "#12" or "PAY-123": how a person reads it
    issue_id.closing(id)        the line that ends a pull request: "Closes #12", or "Issue: PAY-123"

A number is an int and a key is text. A key counts only with the project's own word before the dash, so UTF-8, SHA-256 and
ADR-080 are never issues. No pull request says "Closes" before a key: the code host could close a number of its own.

Python 3, standard library only. Not run on its own.
"""
import argparse
import os
import re

CONFIG = os.path.join(".garura", "core", "config.yaml")
WORD = re.compile(r"[A-Z][A-Z0-9_]*\Z")
KINDS = "feature|fix"  # the branches the commands cut; release/2026-12-cut is no work on issue 2026
CLOSE = r"(?i:\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+)"


class Ids:
    """The ids of one project: numbers, or the keys of `project`."""

    def __init__(self, project=None):
        word = str(project or "").strip().upper()
        if word and not WORD.match(word):
            raise ValueError("%s is no project key: it is letters, digits and _, and starts with a letter, such as PAY" % project)
        self.project = word or None
        self.core = r"%s-[1-9]\d*" % re.escape(word) if word else r"\d+"
        self.mention = r"(?<![\w-])(%s)(?!\w)" % self.core if word else r"#(\d+)\b"
        self._whole = re.compile(r"#?(%s)\Z" % self.core, re.I)
        self._start = re.compile(r"#?(%s)(?![\w-])" % self.core if word else r"#?(\d+)\b", re.I)
        self._branch = re.compile(r"(?:%s)/(%s)-" % (KINDS, self.core))
        self._named = re.compile(self.mention)
        self._line = re.compile(r"(?m)^\s*Issue:\s*#?(%s)\b" % self.core)
        self._closed = re.compile(CLOSE + r"#(\d+)\b")

    def _id(self, text):
        return text.upper() if self.project else int(text)

    def value(self, text):
        m = self._whole.match(str(text if text is not None else "").strip())
        return self._id(m.group(1)) if m else None

    def typed(self, text):
        """The id a person's words start with, or None."""
        m = self._start.match(str(text or "").strip())
        return self._id(m.group(1)) if m else None

    def in_branch(self, branch):
        m = self._branch.match(branch or "")
        return self._id(m.group(1)) if m else None

    def named(self, text):
        return [self._id(m.group(1)) for m in self._named.finditer(text or "")]

    def on_line(self, text):
        m = self._line.search(text or "")
        return self._id(m.group(1)) if m else None

    def closed(self, text):
        found = self._line if self.project else self._closed
        return [self._id(m.group(1)) for m in found.finditer(text or "")]

    def is_folder(self, name):
        return bool(re.match(r"(?:%s)\Z" % self.core, str(name or "")))

    def argument(self, text):
        """For argparse: `type=ids.argument`."""
        found = self.value(text)
        if found is None:
            raise argparse.ArgumentTypeError("%s is no issue of this project: it is written %s" % (text, self.example()))
        return found

    def example(self):
        return "%s-123" % self.project if self.project else "12"


def of_config(data):
    """The Ids of a project's settings, as tracker.parse_config reads them."""
    block = data.get("tracker") if isinstance(data.get("tracker"), dict) else {}
    where = block.get("issues")
    own = data.get(where) if isinstance(where, str) and isinstance(data.get(where), dict) else {}
    project = own.get("project")
    return Ids(project if isinstance(project, str) else None)


def of(root="."):
    import tracker  # tracker and settings import each other, and both may ask this file
    try:
        with open(os.path.join(root or ".", CONFIG), encoding="utf-8") as fh:
            return of_config(tracker.parse_config(fh.read()))
    except OSError:
        return Ids()


def is_number(issue):
    return str(issue).lstrip("#").isdigit()


def shown(issue):
    return "#%s" % str(issue).lstrip("#") if is_number(issue) else str(issue)


def closing(issue):
    return ("Closes %s" if is_number(issue) else "Issue: %s") % shown(issue)
