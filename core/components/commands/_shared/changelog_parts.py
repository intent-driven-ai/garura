#!/usr/bin/env python3
"""The parts of a CHANGELOG.md, read the same way by the script that writes a change's line (merge-work's changelog.py) and by the one
that says whether a review still stands after it (review_record.py).

    unreleased_bounds(lines)   (first, end) of the unreleased changes, with their heading; (None, None) when there is no such part
    own_line_only(old, new, base)   did only the line of this change come, go or get other words, with its heading?

Python 3, standard library only. Not run on its own.
"""
import re
from collections import Counter

FILE = "CHANGELOG.md"
SECTIONS = ("Added", "Changed", "Deprecated", "Removed", "Fixed", "Security")
HEADER = ["# Changelog", "",
          "All notable changes to this project are written down in this file.", "",
          "The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).", ""]
UNRELEASED = re.compile(r"^## \[?Unreleased\b", re.I)
VERSION = re.compile(r"^## ")
SUB = re.compile(r"^(?:### |\*\*)(%s)(?:\*\*)?\s*$" % "|".join(SECTIONS))


def unreleased_bounds(lines):
    start = next((i for i, l in enumerate(lines) if UNRELEASED.match(l)), None)
    if start is None:
        return None, None
    end = next((i for i in range(start + 1, len(lines)) if VERSION.match(lines[i])), len(lines))
    return start, end


def split(text):
    """(the lines around the unreleased changes, those changes), with no blank line and none's end of line."""
    lines = [l.rstrip() for l in (text or "").splitlines()]
    start, end = unreleased_bounds(lines)
    full = lambda part: [l for l in part if l]  # noqa: E731
    return (full(lines), []) if start is None else (full(lines[:start]) + ["\0"] * bool(full(lines[end:])) + full(lines[end:]), full(lines[start:end]))


def entries(lines):
    return [l for l in lines if l.startswith("- ")]


def own_line_only(old, new, base):
    """(how many entries more there are) when the two texts differ in one entry of the unreleased changes and its heading alone, else None.
    `old` is None when there was no file. An entry that goes has to be one of this change: `base`, the file where the branch left its base,
    does not hold it. A change has one entry: with a second one, the answer is None. With no `base` known none may go, and one may come only
    where the unreleased changes hold none yet, since nobody can tell whose the others are."""
    (around, part), (around_now, part_now) = split(old), split(new)
    if old is None:
        around = [l for l in HEADER if l] if around_now == [l for l in HEADER if l] else around
    if [l for l in around if l != "\0"] != [l for l in around_now if l != "\0"] or part and around != around_now:
        return None
    gone, come = Counter(part) - Counter(part_now), Counter(part_now) - Counter(part)
    if any(not l.startswith("- ") for l in gone) or any(not (l.startswith("- ") or SUB.match(l) or UNRELEASED.match(l) and not part) for l in come):
        return None
    out, more = sum(gone.values()), len(entries(come.elements()))
    if out > 1 or more > 1 or out and (base is None or any(l in entries([x.rstrip() for x in base.splitlines()]) for l in gone)):
        return None
    held = entries([x.rstrip() for x in base.splitlines()]) if base is not None else []
    if len([l for l in entries(part_now) if l not in held]) > 1 if base is not None else more and entries(part):
        return None
    left, kept = list(part), list(part_now)
    for lines, away in ((left, gone), (kept, come)):
        for l in away.elements():
            lines.remove(l)
    return more - out if left == kept else None
