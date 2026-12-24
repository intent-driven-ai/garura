#!/usr/bin/env python3
"""How a commit, a pull request or a comment names its issue: only by an id that means the same to whoever reads it there (#1207).

    issue_name.said(issue, home, place)      "#12", "PAY-123", or "" where nobody who reads it could follow the id
    issue_name.line(...)                     the last line of a commit: "Issue: #12"
    issue_name.closing(...)                  the last line of a request: "Closes #12", or "Issue: PAY-123"
    issue_name.tail(...)                     what ends a title or a subject: " (#12)"
    issue_name.run_of(...)                   what ends the subject of a record's commit: " for #12"

Each is "" when the id means nothing there, and then the text names no issue. `home` is the folder that holds Garura; `place` is
where the text goes when the code is in a repository of its own (where.py), left out for a text that stays in the home.

    a key, such as PAY-123                             named everywhere
    a number, and the issues are on GitHub or GitLab   named in that same repository, and nowhere else
    a number, and the issues are files                 named only where there is no git host at all: on a host it is another issue's

What the person sees, the plan, the notes and the names of the issue's folder always hold the id: issue_id.shown.

Python 3, standard library only. Not run on its own.
"""
import os

import issue_id
import tracker
import where


def said(issue, home=".", place=None):
    known = issue_id.of_folder(str(issue if issue is not None else "").strip().lstrip("#"))
    if known is None:
        return ""
    text = issue_id.shown(known)
    if not text.startswith("#"):
        return text
    config = tracker.read_config(os.path.join(home, ".garura", "core", "config.yaml"), root=home)
    issues_on = config["work"]["platform"]
    if place is None or not place.apart:
        return "" if issues_on not in ("github", "gitlab") and tracker.has_remote(home) else text
    there = place.entry.get("remote")
    if issues_on in ("github", "gitlab"):
        return text if place.entry["platform"] == issues_on and there and config["repo"] and where.same_remote(there, config["repo"]) else ""
    return "" if there or place.entry["platform"] != "local" else text


def line(issue, home=".", place=None):
    text = said(issue, home, place)
    return text and "Issue: " + text


def closing(issue, home=".", place=None):
    text = said(issue, home, place)
    return text and issue_id.closing(text)


def tail(issue, home=".", place=None):
    text = said(issue, home, place)
    return text and " (%s)" % text


def run_of(issue, home=".", place=None):
    text = said(issue, home, place)
    return text and " for " + text
