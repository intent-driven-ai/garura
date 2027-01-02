#!/usr/bin/env python3
"""Keep a note of work on an issue that no command ran, where /learn-work and the later commands read it (#1196).

    python3 keep_note.py [--issue <n>] [--asked "<question>" --answered "<the person's words>"]
                         [--decided "<what, and why>"] [--corrected "<the person's words>"] [--left-open "<what>"]
                         [--about "<what the issue is about, in a few words>"]

Each option may be given more than once; every --asked has its --answered, in the same order. A question nobody
answered is --left-open. --about is how Drift, in the panel of /view-orchestrator, calls the issue later; the last
one counts. Without --issue the issue is the one in the branch's name, else _unfiled.

  a question and its answer   go to <context>/grounding-questions.md, as the commands write them
  everything else             goes to <evidence>/by-hand-<YYYYMMDD-HHMM>.md, a line each. The notes of one day in one
                              checkout share a file. It is a run record, so no builder, test writer or reviewer opens it

The files are only added to. A note that looks like it holds a secret, or that names the folder of the hidden eval, is
refused, and so is one that a link would take out of the project's .garura folder. Nothing is written then, and a path of this machine is written without the home folder. Prints one line of JSON; exit 0 kept, 1 refused.

    missing(names, asked, issue)  the line /view-work, /review-work and /merge-work say when an issue has no notes, or None
    missing_in(root, folder)      the same, for the issue's folder as it stands in the checkout

Python 3, standard library only.
"""
import argparse
import datetime
import fcntl
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import issue_id  # noqa: E402
import places  # noqa: E402
import secret_check  # noqa: E402

QUESTIONS = "/".join((places.in_issue("context"), "grounding-questions.md"))
EVIDENCE = places.in_issue("evidence")
QUESTIONS_HEAD = "# The questions of this work, and their answers.\n\n"
KINDS = (("decided", "Decided"), ("corrected", "Corrected"), ("left_open", "Left open"), ("about", "About"))
# the folder of the hidden eval, however it is written: a path to it, the folder alone, or its word
EVAL = re.compile(r"(?i)(?<![\w-])(?:%s(?![\w-])|<eval>)" % r">?[\\/]+(?:\.[\\/]+)*".join(re.escape(p) for p in places.in_issue("eval").split("/")))
# what counts as a note: the run records, the approvals, the by-hand notes, a correction or an approved answer
NOTE = re.compile(r"^(?:%s/(?:[a-z]+-[a-z]+-\d{8}-\d{4,6}|approvals)\.md|%s/(?:corrections|answers)/[^/]+\.md)$"
                  % (re.escape(EVIDENCE), re.escape(places.in_issue("context"))))


class Refused(Exception):
    pass


def plain(text, root):
    """One line, with no path as this machine holds it."""
    return " ".join(places.shown(str(text), root).split())


def own(root, rel):
    """True when a path is inside the project's .garura/ once its links are followed, and not in a hidden eval."""
    real, home = os.path.realpath(os.path.join(root, rel)), os.path.join(os.path.realpath(root), ".garura") + os.sep
    return real.startswith(home) and not EVAL.search(real[len(home):].replace(os.sep, "/"))


def add(path, head, make):
    """Add to a file, one writer at a time: `make` is given the text that is there and returns what comes after it."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a+", encoding="utf-8") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.seek(0)
        there = fh.read()
        gap = head if not there else "" if there.endswith("\n") else "\n"
        fh.write(gap + make(there))


def questions(pairs, now):
    def make(there):
        last, out = max([int(n) for n in re.findall(r"\bQ(\d+)\b", there)] or [0]), []
        for n, (asked, answered) in enumerate(pairs, last + 1):
            rows = (("id", "Q%d" % n), ("asked_at", now), ("question", asked), ("source", "by hand"),
                    ("user_decision", "answered"), ("user_answer", answered), ("resolved_at", now))
            out.append("- " + "\n  ".join("%s: %s" % (k, json.dumps(v, ensure_ascii=False)) for k, v in rows) + "\n")
        if there.count("```") and re.search(r"(?m)^```\s*\Z", there):  # the list there is a block of its own in a page of prose
            return "\n```yaml\n%s```\n" % "".join(out)
        return "".join(out)
    return make


def keep(root, issue, asked=(), answered=(), notes=(), now=None):
    """Write the notes. `notes` is [(Decided | Corrected | Left open, text)]. Returns the files written, from the root."""
    now = now or datetime.datetime.now()
    issue = str(issue or "").lstrip("#")
    if issue and issue_id.of(root).value(issue) is None:
        raise Refused("%s is no issue number" % issue)
    asked, answered = [plain(t, root) for t in asked], [plain(t, root) for t in answered]
    notes = [(kind, plain(text, root)) for kind, text in notes]
    if len(asked) != len(answered):
        raise Refused("each --asked needs its --answered; a question nobody answered is --left-open")
    every = asked + answered + [text for _, text in notes]
    if not every:
        raise Refused("nothing to keep: give --asked with --answered, --decided, --corrected, --left-open or --about")
    if not all(every):
        raise Refused("a note is empty")
    if any(EVAL.search(text) for text in every):
        raise Refused("a note never names what is in the hidden eval")
    if any(secret_check.in_words(text) for text in every):
        raise Refused("a note looks like it holds a key or a password")
    folder = places.issue_dir(issue or None, root)
    today = sorted(glob.glob(os.path.join(root, folder, EVIDENCE, now.strftime("by-hand-%Y%m%d-*.md"))))
    name = os.path.basename(today[-1]) if today else now.strftime("by-hand-%Y%m%d-%H%M.md")
    written = ["%s/%s" % (folder, QUESTIONS)] * bool(asked) + ["%s/%s/%s" % (folder, EVIDENCE, name)] * bool(notes)
    if not all(own(root, rel) for rel in written):
        raise Refused("a link leads the issue's notes out of the project's .garura folder, or into the hidden eval")
    if asked:
        rel = written[0]
        add(os.path.join(root, rel), QUESTIONS_HEAD, questions(list(zip(asked, answered)), now.isoformat(timespec="seconds")))
    if notes:
        rel = written[-1]
        title = "# Work done by hand, with no command: %s\n\n" % os.path.basename(folder)
        add(os.path.join(root, rel), title, lambda _: "".join("- %s: %s\n" % n for n in notes))
    return written


def missing(names, asked, issue):
    """The one line to say when nothing was kept. `names` are paths inside the issue's folder, `asked` the text of its questions."""
    if any(NOTE.match(n) for n in names) or re.search(r"(?m)^\s*- id:", asked or ""):
        return None
    return "No notes are kept for %s, so why it was done this way is only in its commits." % issue_id.shown(issue)


def missing_in(root, folder):
    """`missing` for an issue's folder, relative to the root; None for work that has no issue number."""
    issue, base = os.path.basename(folder.rstrip("/")), os.path.join(root, folder)
    if issue_id.of_folder(issue) is None:
        return None
    names = [os.path.relpath(p, base).replace(os.sep, "/") for p in
             glob.glob(os.path.join(base, EVIDENCE, "*.md")) + glob.glob(os.path.join(base, places.in_issue("context"), "*", "*.md"))]
    try:
        with open(os.path.join(base, QUESTIONS), encoding="utf-8") as fh:
            asked = fh.read()
    except OSError:
        asked = ""
    return missing(names, asked, issue)


def main(argv=None):
    p = argparse.ArgumentParser(description="Keep a note of work on an issue that no command ran.")
    p.add_argument("--issue", type=issue_id.typed_text)
    p.add_argument("--root", default=".")
    for name in ("asked", "answered", "decided", "corrected", "left-open", "about"):
        p.add_argument("--" + name, action="append", default=[])
    a = p.parse_args(argv)
    try:
        written = keep(a.root, a.issue, a.asked, a.answered, [(word, t) for key, word in KINDS for t in getattr(a, key)])
    except (Refused, places.settings.BadSetting) as exc:
        print(json.dumps({"ok": False, "plain": "Nothing was kept: %s." % exc}))
        return 1
    print(json.dumps({"ok": True, "written": written, "plain": "Kept in %s. Commit it with the change." % " and ".join(written)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
