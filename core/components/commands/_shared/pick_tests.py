#!/usr/bin/env python3
"""Pick the tests a run runs, by the setting checks.test-scope: the tests of what the work touched, or the whole suite.

Usage (from the project's root):
    python3 pick_tests.py --depth-file <W>/depth.json --base <ref> [--at checkpoint|end] [--test-command "<cmd>"]
                          [--design <arch>/DESIGN.md] [--repo .] [--out <file>]

The scope is what depth.py decided (`checks.test-scope`, "now"): `checkpoint` at light and standard, `branch` at deep,
`full` when the person set it or typed --rc, a release candidate. With no depth file, outside a command's run, it is what the
project's config sets, and `checkpoint` when that says nothing or `auto`.

Where the work is measured from (S10), kept in `from`: with --at checkpoint (a checkpoint in the middle of a run) and the
scope `checkpoint`, the newest `chore(tasks): checkpoint` commit on the branch, else --base when there is none yet; at
--at end (the run's last checkpoint, and the default, as /fix-work and /review-work use it), or at the scope `branch`,
--base itself.

It names the tests of what the work touched since there (its commits, what is not committed yet and new
files, but nothing under .garura/): each test file it changed or added, and each test file named after another file it
changed (test_<name>.py, <name>_test.go, <name>.test.ts, <name>.spec.js and the like). It appends them to the project's
test command, as the design's "Test command:" line gives it (or --test-command), the way run_checks.py --focus does. It
runs the whole suite instead, and says why in `why`, when it cannot narrow:
  - the test command joins several commands (&&, ||, ;, |) or is a make target: paths cannot be appended to it;
  - the work changed a file every test depends on: a dependency list or lock file, the test runner's settings, a
    conftest.py, a build file;
  - no test is named after any file the work changed.
`untested` lists the files it changed that no test is named after, so a reader knows what the run did not reach.

Whether the test files run apart (ramp_tests.py starts one and adds one only while the machine has room) is the design's
line "Test files run apart: yes" or "Test files run apart: no — <why>", read by run_apart(). They run apart only on a
yes and a test command that takes paths; `apart` says which, `apart_why` why not, and `files` names the files to run
apart (at `full`, every test file of the project). With no, or with no such line, the tests run in one call, as before.

Prints one line of JSON, also kept in --out:
    {"ok": true, "asked": "checkpoint", "at": "checkpoint", "from": "4f2a9c1...", "scope": "changed" | "full", "why": "...",
     "command": "<the command to run>", "tests": [...], "changed": [...], "untested": [...], "base_command": "<the design's>",
     "apart": true | false, "apart_why": "...", "files": [...], "plain": "..."}
Exit 0, or 2 when no test command is known or git cannot be read ("ok": false, "plain" says why).

Python 3, standard library only.
"""
import argparse
import json
import os
import re
import shlex
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import depth as depths  # noqa: E402
import places  # noqa: E402
import where  # noqa: E402

NAME = "checks.test-scope"
CHECKPOINT = "^chore(tasks): checkpoint"  # the message a ticked checkpoint is committed with
TEST_COMMAND = re.compile(r"(?i)test command\W*:?\W*`([^`]+)`")
JOINED = re.compile(r"&&|\|\||;|\||^\s*make\b")
EVERYTHING = re.compile(  # a change to one of these can change what every test does
    r"(?:^|/)(?:package\.json|package-lock\.json|pnpm-lock\.yaml|yarn\.lock|requirements[^/]*\.txt|pyproject\.toml|"
    r"setup\.py|setup\.cfg|poetry\.lock|Pipfile(?:\.lock)?|tox\.ini|pytest\.ini|conftest\.py|go\.mod|go\.sum|Cargo\.toml|"
    r"Cargo\.lock|pom\.xml|build\.gradle(?:\.kts)?|Gemfile(?:\.lock)?|Makefile|tsconfig[^/]*\.json|"
    r"(?:jest|vitest|karma|babel|playwright)\.config\.[a-z]+)$")


APART = re.compile(r"(?im)^\W*test files run apart\W*:?\W*(yes|no)\b[ \t\-\u2014\u2013:]*(.*)$")
CODE = (".py", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".go", ".rb", ".java", ".kt", ".rs", ".cs", ".php", ".swift",
        ".scala", ".ex", ".exs")
NOT_TESTS = re.compile(r"(?:^|/)(?:node_modules|fixtures|vendor|\.garura|\.git)/")


class CannotPick(Exception):
    pass


OF_ONE = re.compile(r"(?i)^(\W*(test command|build command|test files run apart)\W*)\(`?([a-z0-9][a-z0-9-]*)`?\)(.*)$")


def for_repository(text, repository):
    """The design as the code of one repository reads it. Where the code is in several, each has a line of its own, "Test command (api): ...";
    it stands in for the plain one, which counts for a repository that has none."""
    if not repository:
        return text
    lines = text.splitlines()
    own = {m[2].lower() for m in map(OF_ONE.match, lines) if m and m[3] == repository}
    out = []
    for l in lines:
        m = OF_ONE.match(l)
        if m:
            out += [m[1].rstrip() + m[4]] if m[3] == repository else []
        elif not any(re.match(r"(?i)^\W*%s\W" % name, l) for name in own):
            out.append(l)
    return "\n".join(out) + "\n"


def is_test_file(path):
    name = os.path.basename(path)
    return bool(re.match(r"^(test_.*|.*_test\.[a-z]+|.*\.(test|spec)\.[a-z]+|.*_spec\.[a-z]+|.*Tests?\.[a-z]+)$", name))


def runnable(path):
    """A test file a test command can be given on its own: a test file of code, outside fixtures and vendored code."""
    return is_test_file(path) and path.endswith(CODE) and not NOT_TESTS.search(path.replace(os.sep, "/"))


def every_test(repo):
    """Every test file of the project the command could be given, by git, else by walking the folders."""
    try:
        listed = git(repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    except CannotPick:
        listed = []
        for d, dirs, names in os.walk(repo):
            dirs[:] = [x for x in dirs if not x.startswith(".") and x not in ("node_modules", "fixtures", "vendor")]
            listed += [os.path.relpath(os.path.join(d, n), repo) for n in names]
    return sorted(p for p in listed if runnable(p))


def run_apart(repo, design, command, repository=None):
    """(True, "") when the design says the test files run apart and the command takes paths, else (False, why)."""
    try:
        with open(os.path.join(repo, design or places.path("design", repo)), encoding="utf-8") as fh:
            m = APART.search(for_repository(fh.read(), repository))
    except OSError:
        m = None
    if not m:
        return False, "the design does not say the test files can run apart"
    if m.group(1).lower() == "no":
        return False, "the design says %s" % (m.group(2).strip().rstrip(".") or "they cannot run apart")
    if not command or JOINED.search(command):
        return False, "the test command runs more than one thing, so it cannot be given one file at a time"
    return True, ""


def subject(path):
    """The name a test file is named after: test_booking.py, booking_test.go and booking.spec.ts give booking."""
    return re.sub(r"(?i)(^test_?|_?tests?$|_?spec$)", "", os.path.basename(path).split(".")[0]).lower()


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    if p.returncode != 0:
        raise CannotPick("git %s: %s" % (" ".join(args), p.stderr.strip() or "failed"))
    return [n for n in p.stdout.split("\0") if n]


def changed(repo, base):
    """Every file the work changed since base: committed, not yet committed, and new; never what is under .garura/."""
    found = set(git(repo, "diff", "--name-only", "--no-renames", "-z", "%s...HEAD" % base))
    found |= set(git(repo, "diff", "--name-only", "--no-renames", "-z", "HEAD"))
    found |= set(git(repo, "ls-files", "-z", "--others", "--exclude-standard"))
    return sorted(p for p in found if not p.startswith(".garura/"))


def test_command(repo, design, given, repository=None):
    if given:
        return given.strip()
    try:
        with open(os.path.join(repo, design), encoding="utf-8") as fh:
            m = TEST_COMMAND.search(for_repository(fh.read(), repository))
    except OSError:
        m = None
    if not m:
        raise CannotPick("no test command: %s has no line 'Test command%s: `...`'" % (design, " (%s)" % repository if repository else ""))
    return m.group(1).strip()


def with_paths(command, paths):
    sep = " -- " if re.match(r"^(npm|pnpm|yarn)\b", command) and " -- " not in command else " "
    return "%s%s%s" % (command, sep, " ".join(shlex.quote(p) for p in paths))


def asked_of(decision, repo="."):
    """The scope depth.py decided, and who decided it. Outside a command's run nothing was decided: the project's own setting counts."""
    if not decision:
        try:
            given = depths.settings.read(repo)[NAME]
        except depths.settings.BadSetting as exc:
            raise CannotPick(str(exc).rstrip(".")) from exc
        return (given, "the config") if given not in (None, "auto") else ("checkpoint", "the default")
    found = depths.entry(decision, NAME)
    return found["now"], found["from"]


def last_checkpoint(repo, base):
    """The newest ticked checkpoint's commit on the branch since base, or None."""
    found = git(repo, "log", "-z", "-1", "--format=%H", "--grep", CHECKPOINT, "%s..HEAD" % base)
    return found[0].strip() if found else None


def start_of(repo, base, asked, at):
    """(the commit the work is measured from, the checkpoint commit it is or None)."""
    if at == "checkpoint" and asked == "checkpoint":
        found = last_checkpoint(repo, base)
        if found:
            return found, found
    return base, None


def pick(repo, base, decision=None, design=None, command=None, at="end", home=None):
    """`home` holds the design, where it is another folder than the code's."""
    home, place = home or repo, where.place_apart(repo)
    repository = place.repository if place else None
    asked, source = asked_of(decision, home)
    cmd = test_command(home, design or places.path("design", home), command, repository)
    out = {"ok": True, "asked": asked, "decided_by": source, "at": at, "scope": "full", "command": cmd, "tests": [], "changed": [],
           "untested": [], "base_command": cmd, "files": []}
    out["apart"], out["apart_why"] = run_apart(home, design, cmd, repository)
    if asked == "full":
        out["why"] = "this is a release candidate (--rc)" if source == depths.RC else "checks.test-scope is full"
        return said(out, repo)
    start, checkpoint = start_of(repo, base, asked, at)
    out["from"], out["since_checkpoint"] = start, checkpoint
    files = out["changed"] = changed(repo, start)
    whole = [p for p in files if EVERYTHING.search(p)]
    tracked = git(repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    every = [p for p in tracked if is_test_file(p)]
    tests = {p for p in files if is_test_file(p) and os.path.isfile(os.path.join(repo, p))}
    for p in files:
        if is_test_file(p):
            continue
        mine = {t for t in every if subject(t) == subject(p)}
        tests |= mine
        if not mine and not p.endswith((".md", ".txt")):
            out["untested"].append(p)
    if JOINED.search(cmd):
        out["why"] = "the test command runs more than one thing, so it cannot be held to some files"
    elif whole:
        out["why"] = "the work changed %s, which every test depends on" % ", ".join(whole)
    elif not tests:
        out["why"] = "no test is named after a file the work changed"
    else:
        out.update(scope="changed", tests=sorted(tests), command=with_paths(cmd, sorted(tests)),
                   why="the tests of the %d files the work changed" % len(files))
    return said(out, repo)


def said(out, repo="."):
    if out.get("apart"):
        out["files"] = out["tests"] if out["scope"] == "changed" else every_test(repo)
    if out["scope"] == "changed":
        if out.get("since_checkpoint"):
            text = "Tests of what changed since the last checkpoint (%s): %d files." % (out["since_checkpoint"][:7], len(out["tests"]))
        else:
            text = "Tests of what the branch touched since it began: %d files." % len(out["tests"])
        if out["untested"]:
            text += " No test is named after %s." % ", ".join(out["untested"])
    else:
        text = "Tests: the whole suite, because %s." % out["why"]
    if out.get("apart"):
        text += " The %d test files run apart, one more only while the machine has room." % len(out["files"])
    elif "apart_why" in out:
        text += " They run in one call: %s." % out["apart_why"]
    out["plain"] = text
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="Pick the tests a run runs (checks.test-scope).")
    p.add_argument("--depth-file")
    p.add_argument("--base", required=True)
    p.add_argument("--at", choices=("checkpoint", "end"), default="end",
                   help="a checkpoint in the middle of a run, or the run's end (the default)")
    p.add_argument("--test-command")
    p.add_argument("--design")
    where.arguments(p)
    p.add_argument("--out")
    a = p.parse_args(argv)
    try:
        where.folders(a)
        out, code = pick(a.repo, a.base, depths.load(a.depth_file), a.design, a.test_command, a.at, a.home), 0
    except (CannotPick, depths.BadDepth, where.Stop, places.settings.BadSetting) as exc:
        out, code = {"ok": False, "plain": "The tests cannot be picked: %s." % exc}, 2
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=1)
            fh.write("\n")
    print(json.dumps(out))
    return code


if __name__ == "__main__":
    sys.exit(main())
