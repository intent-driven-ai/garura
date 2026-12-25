#!/usr/bin/env python3
"""What a person approved at each stop: who, when and their own words, in one file of the issue,
<evidence>/approvals.md, which is committed. It is kept at every value of `evidence`.

    who(root, issue_dir, command)   who approves: the run's `approver` in <I>/context/<command>/run.json; when it has none,
                              the tracker's username of the person signed in (tracker.me), kept there, else
                              "the product owner". Never the git name
    add(issue_dir, entry)     one line for one approval; the same approval is written once
    read(issue_dir, text)     [{"at", "command", "by", "words"}], oldest first
    carry(issue_dir)          take over what was approved before the issue had a number (_unfiled)

run_check.py writes it when it records an answer. The yes to a merge is written by merge_run.py, on the
branch the change landed on. merge-work, view-work and learn-work read it.

Python 3, standard library only. Not run on its own.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import issue_id  # noqa: E402
import places  # noqa: E402
import tracker  # noqa: E402

FILE = os.path.join(places.in_issue("evidence"), "approvals.md")
HEAD = "# Approvals: %s\n\nWho approved what at each stop, when, and their own words.\n\n"
LINE = re.compile(r'^- (\S+), /([\w-]+), (.+?): "(.*)"$')
NOBODY_KNOWN = "the product owner"


def line_of(entry):
    return '- %s, /%s, %s: "%s"' % (entry["at"], entry["command"], entry["by"], " ".join(str(entry["words"]).split()))


def who(root=".", issue_dir=None, command=None):
    """Who approves in this run: run.json's `approver`; when it has none, the tracker's username, asked once and kept
    there; else "the product owner". Never `git config user.name`."""
    import where
    run = os.path.join(root, where.mine(os.path.join(places.path("context", root, issue_dir=issue_dir), command, "run.json"), root)) if issue_dir and command else None
    try:
        with open(run, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, TypeError, ValueError):
        data = None
    if isinstance(data, dict) and data.get("approver"):
        return data["approver"]
    name = " ".join(str(tracker.me(root) or "").replace(":", " ").split()) or NOBODY_KNOWN
    if isinstance(data, dict):
        data["approver"] = name
        with open(run, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=1)
            fh.write("\n")
    return name


def read(issue_dir=None, text=None):
    if text is None:
        try:
            with open(os.path.join(issue_dir, FILE), encoding="utf-8") as fh:
                text = fh.read()
        except OSError:
            text = ""
    return [dict(zip(("at", "command", "by", "words"), m.groups())) for m in map(LINE.match, text.splitlines()) if m]


def add(issue_dir, entry):
    """Write one approval. Returns the file, or None when it already holds it."""
    path = os.path.join(issue_dir, FILE)
    line = line_of(entry)
    if line in [line_of(e) for e in read(issue_dir)]:
        return None
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new = not os.path.isfile(path)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write((HEAD % issue_id.shown(os.path.basename(issue_dir.rstrip("/"))) if new else "") + line + "\n")
    return path


def carry(issue_dir):
    """Move the approvals given while the work had no issue into the issue's own file."""
    old = os.path.join(os.path.dirname(issue_dir.rstrip("/")), "_unfiled")
    found = read(old)
    if not found or os.path.basename(issue_dir.rstrip("/")) == "_unfiled":
        return 0
    for entry in found:
        add(issue_dir, entry)
    os.remove(os.path.join(old, FILE))
    return len(found)


def lines(found):
    """The approvals in plain words, one line each."""
    return ["%s approved at /%s on %s: \"%s\"" % (e["by"], e["command"], e["at"][:10], e["words"]) for e in found]
