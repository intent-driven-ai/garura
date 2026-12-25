#!/usr/bin/env python3
"""What the fix-work scripts share: git reads, test-file names and JSON output.

Python 3, standard library only. Not run on its own.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_shared"))
import git_plain  # noqa: E402
import places  # noqa: E402
import where  # noqa: E402

ISSUES_DIR = places.path("issues") + "/"
# the product model, the screens and the technical design with the quality bar: a fix never changes them
PROTECTED = tuple(places.top(w) + "/" for w in ("product", "ux", "arch"))  # every product's
BAR = places.anywhere("constraints")  # every product's quality bar

# A path that is a test by its name or its folder, in the common ecosystems.
TEST_PATH = re.compile(
    r"(?:^|/)(?:tests?|__tests__|spec|specs)/"   # a tests/, test/, __tests__/ or spec/ folder
    r"|(?:^|/)test_[^/]+$"                       # test_booking.py
    r"|_test\.[A-Za-z]{1,5}$"                    # booking_test.go
    r"|\.(?:test|spec)\.[A-Za-z]{1,5}$"          # booking.test.ts, booking.spec.js
    r"|(?:^|/)[A-Z][A-Za-z0-9]*Tests?\.[A-Za-z]{1,6}$")  # BookingTest.java


class BadInput(Exception):
    """The script cannot run: exit 2, never read as a pass."""


def norm(path):
    return os.path.normpath(str(path).strip()).replace(os.sep, "/")


def is_test(path):
    """A test by its name or folder; never a file of an issue's folder (its specs/ holds the plan, not tests)."""
    p = norm(path)
    return not p.startswith(ISSUES_DIR) and bool(TEST_PATH.search(p))


def is_protected(path):
    p = norm(path)
    return bool(BAR.match(p)) or any(p == d.rstrip("/") or p.startswith(d) for d in PROTECTED)


def git(repo, *args):
    try:
        out = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True,
                             check=False)
    except FileNotFoundError as exc:
        raise BadInput("git is not installed") from exc
    if out.returncode != 0:
        raise BadInput("git %s failed: %s" % (" ".join(args), out.stderr.strip()[:300]))
    return out.stdout


def head(repo):
    return git(repo, "rev-parse", "HEAD").strip()


def changes(repo, start):
    """{path: "A" | "M" | "D"} of everything changed since the start commit, untracked included."""
    git(repo, "rev-parse", "--verify", start + "^{commit}")
    out = {}
    for state, path in git_plain.pairs(git(repo, "diff", "--name-status", "--no-renames", "-z", start)):
        out[norm(path)] = state[0]
    for path in git_plain.names(git(repo, "ls-files", "-z", "--others", "--exclude-standard")):
        out[norm(path)] = "A"
    return out


def read_json(path, what):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError) as exc:
        raise BadInput("the %s cannot be read (%s): %s" % (what, path, exc)) from exc


def emit(result, out=None):
    """Print one line of JSON, write it to `out` when given, and return the exit code."""
    text = json.dumps(result)
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(result, indent=2) + "\n")
    print(text)
    return 0 if result.get("ok") else 1


def folders(args):
    """args.home and args.repo, the code (where.py); a folder that is wrong is what the script says and stops on."""
    try:
        return where.folders(args)
    except (where.Stop, places.settings.BadSetting) as exc:
        raise BadInput(str(exc)) from exc


def said_yes(typed, ask):
    """The person's yes to the line that sets a new copy up: an explicit one, typed after the line was shown, as the session record holds
    it. With no record to read there is no yes this way, and the person gives it at a terminal."""
    import run_check
    import session_reads
    said = run_check.words_of(typed)
    if not said:
        return False
    place = ask.place
    session = session_reads.Session([session_reads.current_session(None, place.home)], place.home, since=where.asked_at(place))
    if not session.found:
        raise BadInput("this session's record cannot be read, so the yes cannot be seen. Say it at a terminal, in the home: "
                       "python3 .claude/skills/_shared/where.py allow-setup --issue-dir %s --code %s" % (place.issue_dir, place.repository))
    if said not in [run_check.words_of(t) for t in session.typed()] or not where.says_yes(said):
        return False
    where.allow_setup(place)
    return True


def open_copy(place, branch, typed=""):
    """The copy, or where.NeedsYes when its set-up line waits for the person."""
    was_asked = where.asked_at(place)  # before this call asks again
    try:
        return where.open_copy(place, branch)
    except where.NeedsYes as ask:
        if not typed or not was_asked or not said_yes(typed, ask):
            raise
        return where.open_copy(place, branch)


def bad(script, exc):
    print(json.dumps({"ok": False, "error": "%s cannot run: %s" % (script, exc)}))
    return 2
