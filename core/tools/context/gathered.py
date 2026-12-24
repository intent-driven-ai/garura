#!/usr/bin/env python3
"""
gathered.py — the pages gathered for one run of a command (ADR 039 section 3, #1084).

A run reads context from copies in its issue's short-term context, never from a tier. gather puts
them there: <short-term root>/<issue>/context/<command>/pages/<the page's path in context>, and
beside the pages folder gather.json, which says for each copy the tier, the path, the version and
the fingerprint it came from, who it is for and why it was chosen, and under "missing" each page no
tier holds. A run with no issue keeps its pages under _unfiled.

The text is copied as it is, never shortened. A copy whose source did not change is left alone, and
one that was changed by hand is written again. Standard library only.
"""

import datetime
import hashlib
import json
import os
import re
import tempfile

from pull import Refusal

UNFILED = "_unfiled"
COPY = re.compile(r"^context/[^/]+/(?:pages(?:/|$)|gather\.json$)", re.I)


KEY = r"[A-Z][A-Z0-9_]*-[1-9][0-9]*"  # an issue on a tracker that names its issues by a key, such as PAY-123


def issue_of(name):
    """The issue a folder is named by, a number or a key, or None."""
    name = str(name)
    return int(name) if name.isdigit() else name if re.fullmatch(KEY, name) else None


def order(issue):
    """To sort issues by: a number before a key, and PAY-9 before PAY-10."""
    word, _, number = str(issue).rpartition("-")
    return (word, int(number)) if number.isdigit() else (str(issue), 0)


def folder_of(issue):
    """The folder of an issue in short-term context; work that has no issue yet has one of its own."""
    return UNFILED if issue is None else str(issue)


def is_copy(path):
    """True for a path inside an issue's folder that is a gathered copy or the list of them."""
    return bool(COPY.match(path))


def fingerprint(text):
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_whole(path, text):
    """Write a file in one move, so a run that stops part way never leaves half a page."""
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)
    handle, part = tempfile.mkstemp(prefix=".gather-", dir=folder)
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        os.chmod(part, 0o644)
        os.replace(part, path)
    except BaseException:
        if os.path.exists(part):
            os.remove(part)
        raise


def same_text(path, text):
    try:
        with open(path, encoding="utf-8", newline="") as fh:
            return fh.read() == text
    except (OSError, UnicodeDecodeError):
        return False


def merged(old, new):
    """One entry for a page asked for twice: every reader is kept, and a must stays a must."""
    if old is None:
        return new
    readers = old["for"] + [r for r in new["for"] if r not in old["for"]]
    return dict(new, must=old["must"] or new["must"], why=old["why"] if old["must"] else new["why"], **{"for": readers})


class Gathered:
    """The copies of one run and their list."""

    def __init__(self, root, issue, command):
        self.root, self.issue, self.command = root, issue, command
        self.base = f"{folder_of(issue)}/context/{command}"
        self.list_path = f"{self.base}/gather.json"

    def full(self, path):
        return os.path.join(self.root, path)

    def listed(self):
        """The list as it is: {"pages": [...], "missing": [...]}; empty when there is none."""
        path = self.full(self.list_path)
        if not os.path.isfile(path):
            return {"pages": [], "missing": []}
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
            return {k: list(data[k]) for k in ("pages", "missing")}
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise Refusal("unreadable", f"{self.list_path} is not a whole list of gathered pages: {exc}. "
                          "Gather again with fresh.", "short-term") from exc

    def gather(self, asked, source, fresh=False):
        """Copy each page asked for. source(page) gives ({tier, path, version}, text) or (None, None).
        Returns the entries of the pages asked for, and of the ones no tier holds."""
        before = {"pages": [], "missing": []} if fresh else self.listed()
        pages = {e["page"]: e for e in before["pages"]}
        missing = {e["page"]: e for e in before["missing"]}
        wanted = []
        for ask in asked:
            page = ask["page"]
            about = {"for": list(dict.fromkeys(ask["for"])), "why": ask["why"], "must": ask.get("must", False)}
            found, text = source(page)
            wanted.append(page)
            if found is None:
                missing[page] = dict(page=page, **{k: v for k, v in merged(missing.get(page), about).items() if k != "page"})
                pages.pop(page, None)
                continue
            missing.pop(page, None)
            copy = f"{self.base}/pages/{page}"
            entry = {"page": page, **found, "fingerprint": fingerprint(text), "copy": copy}
            entry.update({k: merged(pages.get(page), about)[k] for k in ("for", "why", "must")})
            if not same_text(self.full(copy), text):
                write_whole(self.full(copy), text)
            pages[page] = entry
        if fresh:
            self.take_away({e["copy"] for e in pages.values()})
        write_whole(self.full(self.list_path), json.dumps({
            "issue": self.issue, "for_command": self.command,
            "gathered_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "pages": list(pages.values()), "missing": list(missing.values())}, indent=1, ensure_ascii=False) + "\n")
        asked_for = list(dict.fromkeys(wanted))
        return [pages[p] for p in asked_for if p in pages], [missing[p] for p in asked_for if p in missing]

    def take_away(self, kept):
        """Remove the copies of an earlier run that the new list does not name."""
        folder = self.full(f"{self.base}/pages")
        for at, _, names in os.walk(folder, topdown=False):
            for name in names:
                path = os.path.join(at, name)
                if os.path.relpath(path, self.root).replace(os.sep, "/") not in kept:
                    os.remove(path)
            if at != folder and not os.listdir(at):
                os.rmdir(at)
