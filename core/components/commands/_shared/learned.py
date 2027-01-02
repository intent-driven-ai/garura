#!/usr/bin/env python3
"""Which finished issues nobody has learned from yet (#1256), and the mark that says /learn-work has finished on one (#1303).

    learned.leave(root, issues, run_of, now)   the mark in the folder of each of these issues; the files it stands in, from the root
    learned.path(root, folder)                 where the mark of an issue's folder stands
    learned.drift(root, base)                  [{"number", "title"}] of each issue that is finished and not learned from, the newest id first

An issue is finished when its own folder has landed on the base. It is learned from when that folder on the base holds the mark,
<evidence>/learned.json, whatever lands later. Only git is asked: no tracker and no product model. A project may leave out the folders
that landed before a day, with `since` under `drift:` in its settings (settings.drift_since).

What an issue is about is read from its folder on the base too: the heading of the issue as it was given to /specify-product, else the line
"About: ..." of its latest note or run record, else the heading of its plan. `title` is None when none of them says it.

Python 3, standard library only. Not run on its own.
"""
import datetime
import json
import os
import re
import subprocess

import issue_id
import places
import settings

MARK = "learned.json"
ABOUT = re.compile(r"(?m)^(?:- )?About: (.+)$")
HEADING = re.compile(r"(?m)^# (.+)$")
PLAN = re.compile(r"(?m)^# Plan: (.+)$")
MOST_IN_A_TITLE = 300


class CannotRead(Exception):
    """git could not say what stands on the base."""


def path(root, folder):
    return "%s/%s" % (places.path("evidence", root, issue_dir=folder), MARK)


def leave(root, issues, run_of=None, now=None):
    """`run_of` is the issue whose folder holds the record of the run. A mark that stands stays as it is."""
    at = (now or datetime.datetime.now(datetime.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = []
    for issue in issues:
        rel = path(root, places.issue_dir(issue, root))
        full, home = os.path.join(root, rel), os.path.join(os.path.realpath(root), ".garura") + os.sep
        if not os.path.realpath(full).startswith(home):
            raise ValueError("a link leads the folder of %s out of the project's .garura folder" % issue_id.shown(issue))
        if not os.path.isfile(full):
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as fh:
                fh.write(json.dumps({"by": "/learn-work", "at": at, "run_of": issue_id.shown(run_of or issue)}) + "\n")
        out.append(rel)
    return out


def git(root, *args, given=None):
    ran = subprocess.run(["git", "-C", root, *args], input=given, capture_output=True)
    if ran.returncode != 0:
        raise CannotRead((ran.stderr.decode("utf-8", "replace").strip() or "git failed").splitlines()[0])
    return ran.stdout


def folders_on(root, commit):
    """{the name of each issue's folder: [its files, from that folder]} as they stand in a commit."""
    top, out = places.path("issues", root), {}
    for name in git(root, "ls-tree", "-r", "-z", "--name-only", "--full-tree", commit, "--", top + "/").decode("utf-8", "surrogateescape").split("\0"):
        folder, _, inside = name[len(top) + 1:].partition("/")
        if inside and issue_id.of_folder(folder) is not None:
            out.setdefault(folder, []).append(inside)
    return out


def texts_of(root, commit, names):
    """{name: its text} of files in a commit, read in one go."""
    names = [n for n in names if "\n" not in n]
    if not names:
        return {}
    raw, out = git(root, "cat-file", "--batch", given="".join("%s:%s\n" % (commit, n) for n in names).encode("utf-8", "surrogateescape")), {}
    for name in names:
        head, _, raw = raw.partition(b"\n")
        said = head.split()
        if len(said) == 3 and said[1] == b"blob":  # else git says "missing" and gives no text
            size = int(said[2])
            out[name], raw = raw[:size].decode("utf-8", "replace"), raw[size + 1:]
    return out


def sources_of(root, folder, files):
    """The files of an issue's folder that may say what it is about, each with how it says it, the surest first."""
    given = ["%s/issue-%s.md" % (places.in_issue("given", root), folder)]
    notes = re.compile(r"%s/[a-z]+(?:-[a-z]+)*-(\d{8}-\d{4,6})\.md\Z" % re.escape(places.in_issue("evidence", root)))
    records = sorted((f for f in files if notes.match(f)), key=lambda f: notes.match(f).group(1), reverse=True)
    wanted = [(f, HEADING) for f in given] + [(f, ABOUT) for f in records] + [(places.in_issue("plan", root), PLAN)]
    return [(f, says) for f, says in wanted if f in files]


def plain(text):
    """A title on one line, with nothing in it that a terminal would act on."""
    return " ".join("".join(c if c.isprintable() else " " for c in text).split())[:MOST_IN_A_TITLE]


def drift(root, base):
    """What the panel shows under Drift. Raises settings.BadSetting for a start date that is no day, and CannotRead."""
    since = settings.drift_since(root)
    commit = git(root, "rev-parse", "--verify", "--quiet", base + "^{commit}").decode().strip()
    mark = "%s/%s" % (places.in_issue("evidence", root), MARK)
    open_ones = {name: files for name, files in folders_on(root, commit).items() if mark not in files}
    if since:
        before = git(root, "rev-list", "-1", "--first-parent", "--before=%sT00:00:00" % since, commit).decode().strip()
        for name in folders_on(root, before) if before else ():
            open_ones.pop(name, None)
    top = places.path("issues", root)
    wanted = {name: sources_of(root, name, set(files)) for name, files in open_ones.items()}
    texts = texts_of(root, commit, ["%s/%s/%s" % (top, name, f) for name, found in wanted.items() for f, _ in found])
    out = []
    for name in sorted(open_ones, key=lambda n: issue_id.order(issue_id.of_folder(n)), reverse=True):
        said = (says.findall(texts.get("%s/%s/%s" % (top, name, f), "")) for f, says in wanted[name])
        titles = (plain(t[0] if says is not ABOUT else t[-1]) for (f, says), t in zip(wanted[name], said) if t)
        out.append({"number": issue_id.of_folder(name), "title": next((t for t in titles if t), None)})
    return out
