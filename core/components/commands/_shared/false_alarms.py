#!/usr/bin/env python3
"""Record a review finding that a person dismissed as a false alarm, with their reason, in one place of the issue.

Usage (from the project's root; <I> is the issue's folder):
    python3 false_alarms.py add  --issue-dir <I> --command <name> --raised-by <role>[,<role>] --finding "<what it said>"
                                 --reason "<their words, as typed>" [--id F3] [--where <file:line>] [--pr <n>]
                                 [--by "<who>"] [--repo .] [--no-commit]
    python3 false_alarms.py list --issue-dir <I>

A reviewer raises a finding, and a person says it is not a problem, and why: at review-work (--not-a-problem, through
accept_findings.py), at validate-work (--not-a-problem), or at any stop where a fresh-eyes reviewer's finding is
answered (asking-a-person.md). Each such answer is kept in <I>/<review>/false-alarms.md, one section for each finding,
with a hidden block a script reads back:
    <!-- review-work:false-alarm {"command", "raised_by": [...], "id", "what", "where", "why", "by", "at", "pr"} -->
learn-work's collect script gathers them, and the lessons analyst drafts each as a lesson for the project's context
("When <situation>, <the finding> is not a problem, because <reason>"), written there on the person's yes. A reviewer that
asks the context in its role then finds it, and does not raise the finding again.

Refused, with nothing written: no reason, or a reason that says nothing ("ok", "fine", "not a problem"); a finding with
no words; a role that raises no findings.

`add` commits the file alone, never with anything else, and never pushes; with --no-commit, or when git cannot take the
file (it is ignored, or this is no repository), it is kept here and `note` says so.

Prints one line of JSON: {"ok", "recorded": {...}, "file", "note", "plain"}. Exit 0 recorded, 1 refused.
Python 3, standard library only.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import places  # noqa: E402
import review_record as rr  # noqa: E402

FILE = os.path.join(places.in_issue("review"), "false-alarms.md")
KIND = "false-alarm"
RAISERS = ("code-reviewer", "security-auditor", "coverage-reviewer", "fresh-eyes-reviewer", "accessibility-auditor",
           "performance-auditor", "floor-guard", "scan")
SAYS_NOTHING = {"ok", "yes", "fine", "sure", "approved", "whatever", "because", "none", "na", "lgtm", "no", "nope",
                "sounds good", "looks good", "whatever you think", "no reason", "your call", "up to you",
                "not a problem", "no problem", "false alarm", "it is fine", "its fine", "ignore it", "ignore"}
HEAD = ("# False alarms: #%s\n\nFindings a person dismissed as not a problem, each with the reason. They are not owed. "
        "/learn-work turns each into a lesson for the project's context, so a later review does not raise it again.\n")


class Refused(Exception):
    pass


def check_reason(why):
    plain = " ".join(re.findall(r"[^\W_]+", (why or "").lower()))
    if not plain or plain in SAYS_NOTHING:
        raise Refused("a false alarm needs the reason it is not a problem, in the person's words: what makes it right here")
    return " ".join(why.split()).strip("\"'")


def entry(command, raised_by, what, why, by, at=None, fid=None, where=None, pr=None):
    roles = [r.strip() for r in (raised_by if isinstance(raised_by, list) else str(raised_by or "").split(",")) if r.strip()]
    wrong = [r for r in roles if r not in RAISERS]
    if not roles or wrong:
        raise Refused("%s raises no findings; name who raised it: %s" % (", ".join(wrong) or "nobody", ", ".join(RAISERS)))
    what = " ".join(str(what or "").split())
    if not what:
        raise Refused("say what the finding said, in its own words")
    if not str(by or "").strip():
        raise Refused("no one is named as the person who dismissed it; pass --by")
    return {"command": command, "raised_by": roles, "id": fid, "what": what, "where": where, "why": check_reason(why),
            "by": by.strip(), "at": at or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "pr": pr}


def body_of(e):
    lines = ["## %s%s" % ("%s: " % e["id"] if e.get("id") else "", e["what"]), "",
             "- Raised by: %s, in /%s%s" % (", ".join(e["raised_by"]), e["command"], " (pull request #%s)" % e["pr"] if e.get("pr") else ""),
             "- Where: %s" % (e.get("where") or "the work as a whole"),
             "- Dismissed by: %s, on %s" % (e["by"], e["at"][:10]),
             "- Why it is not a problem: %s" % e["why"], "", rr.pack(KIND, e), ""]
    return "\n".join(lines)


def path_of(issue_dir):
    return os.path.join(issue_dir, FILE)


def write(issue_dir, issue, entries):
    """Append each entry to the issue's record; the path."""
    path = path_of(issue_dir)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new = not os.path.isfile(path)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write((HEAD % issue if new else "") + "".join("\n" + body_of(e) for e in entries))
    return path


def read(issue_dir=None, text=None):
    """Every false alarm of the issue, oldest first."""
    if text is None and issue_dir:
        try:
            with open(path_of(issue_dir), encoding="utf-8") as fh:
                text = fh.read()
        except OSError:
            text = None
    found = [e for e in rr.unpack(KIND, text) if e.get("what") and e.get("why")]
    return sorted(found, key=lambda e: e.get("at") or "")


def line(e):
    """One false alarm in plain words, as a lesson is drafted from it."""
    return "%s raised in /%s: %s (%s). %s dismissed it as not a problem, because %s" % (
        " and ".join(e["raised_by"]), e["command"], e["what"].rstrip(". "), e.get("where") or "the work as a whole",
        e["by"], e["why"].rstrip(". ") + ".")


def commit(repo, path, issue):
    rel = os.path.relpath(os.path.realpath(path), os.path.realpath(repo))
    run = lambda *a: subprocess.run(["git", "-C", repo] + list(a), capture_output=True, text=True)  # noqa: E731
    if run("rev-parse", "--git-dir").returncode or run("check-ignore", "-q", "--", rel).returncode == 0:
        return "The record is kept in %s; git does not keep that folder here, so it was not committed." % rel
    if run("add", "--", rel).returncode or run("commit", "-q", "-m", "docs(review): a false alarm, not a problem, for #%s" % issue,
                                               "--", rel).returncode:
        return "The record is written to %s but could not be committed; commit it." % rel
    return None


def issue_of(issue_dir):
    return os.path.basename(os.path.normpath(issue_dir))


def main(argv=None):
    p = argparse.ArgumentParser(description="Record a finding a person dismissed as a false alarm.")
    p.add_argument("do", choices=("add", "list"))
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--command")
    p.add_argument("--raised-by")
    p.add_argument("--finding")
    p.add_argument("--reason")
    p.add_argument("--id")
    p.add_argument("--where")
    p.add_argument("--pr")
    p.add_argument("--by")
    p.add_argument("--repo", default=".")
    p.add_argument("--no-commit", action="store_true")
    a = p.parse_args(argv)
    if a.do == "list":
        found = read(os.path.join(a.repo, a.issue_dir))
        print(json.dumps({"ok": True, "false_alarms": found, "plain": [line(e) for e in found]}))
        return 0
    try:
        if not a.command:
            raise Refused("name the command whose review raised it, --command")
        by = a.by or subprocess.run(["git", "-C", a.repo, "config", "user.name"], capture_output=True, text=True).stdout.strip()
        e = entry(a.command, a.raised_by, a.finding, a.reason, by, fid=a.id, where=a.where, pr=a.pr)
    except Refused as exc:
        print(json.dumps({"ok": False, "plain": "Nothing was recorded: %s." % exc}))
        return 1
    path = write(os.path.join(a.repo, a.issue_dir), issue_of(a.issue_dir), [e])
    note = None if a.no_commit else commit(a.repo, path, issue_of(a.issue_dir))
    print(json.dumps({"ok": True, "recorded": e, "file": os.path.relpath(path, a.repo), "note": note,
                      "plain": "Recorded as a false alarm, not owed: %s. /learn-work turns it into a lesson for the project's context."
                               % e["what"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
