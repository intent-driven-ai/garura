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
from open_copy import open_copy  # noqa: E402,F401  (fix_run.py and findings.py take it from here)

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


def analysis_of(path):
    """The analysis of a fix as it is for the finding this run fixes, when one analysis covers several (finding.json beside it names it)."""
    import analysis
    a = read_json(path, "analysis")
    try:
        with open(os.path.join(os.path.dirname(path), "finding.json"), encoding="utf-8") as fh:
            finding = json.load(fh).get("id")
    except (OSError, ValueError, AttributeError):
        finding = None
    return analysis.for_finding(a, finding)


def bar_problem(work, home="."):
    """Why a lowered quality bar may not be put back yet, or None: the person said yes to the page of this run that says what comes back, or
    to the one analysis of several findings that names it."""
    import doubt
    import stop_page
    full = os.path.join(home, work)
    own = (doubt.read_json(os.path.join(full, "finding.json")) or {}).get("id")
    last = next((s for s in reversed((doubt.read_json(os.path.join(full, "run.json")) or {}).get("stops") or []) if s.get("answer")), {})
    if last.get("declined"):
        return "The person said no to putting this back, so it stays as it is"
    yes = doubt.yes_of(full, root=home)
    named = [i.get("finding") for i in (doubt.read_json(os.path.join(full, "analysis.json")) or {}).get("items") or [] if isinstance(i, dict) and i.get("outcome") == "bar"]
    if yes and yes["counts"] and own in named:
        return None
    problem, text = stop_page.standing(full)
    if last and last.get("finding") == own and not problem and stop_page.digest(text) == last.get("page"):
        return None
    return "No one said yes to putting this back: show the person what comes back, and wait for the answer"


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


def bad(script, exc):
    print(json.dumps({"ok": False, "error": "%s cannot run: %s" % (script, exc)}))
    return 2
