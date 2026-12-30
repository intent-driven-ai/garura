#!/usr/bin/env python3
"""Check that the fix changed only what the analysis named, plus the tests that prove it.

Usage:
    python3 check_scope.py snapshot --files <test file> ... --repo . --out <W>/tests-snapshot.json
                                    [--analysis <W>/analysis.json --shows E1=<test name> ...]
    python3 check_scope.py check --analysis <W>/analysis.json --start-head <sha> --issue <n>
                                 [--tests-snapshot <W>/tests-snapshot.json] [--repo .] [--out <file>]
                                 --work <W> [--not-risky "<why>"]
    python3 check_scope.py check --restored <W>/checks/restore.json --start-head <sha> --issue <n> --work <W> [--repo .] [--out <file>]
    python3 check_scope.py check --none --start-head <sha> --issue <n> [--repo .]

`snapshot` records the sha256 of each test file the test writer wrote or corrected, right after
the tests were shown to fail; `check` later confirms that no one changed them since. With --analysis it also asks which
test shows each expectation the person read (--shows, once for each), and looks for that name in the files.

`check` is ok only when every path changed since the start commit (untracked files included):
  - is a file of the analysis's scope, or a test file in the snapshot; or
  - sits in the issue's own folder (<I>), or is the branch's task list (<specs>/todo.md) with
    nothing changed but a ticked box;
and when nothing under <product>, <ux> or <arch> changed (the quality bar, <arch>/CONSTRAINTS.md, is in it), every snapshot file
is a test by its name or folder, and each still has the sha256 it had at the snapshot. A changed file that looks like
a secret (secret_check.py) is never ok.
For a test on code that is right (the analysis's outcome is "test") the scope is empty, so no product
code may have changed. With --restored (a lowered bar was put back) only the files restore_bar.py names,
and the issue's own folder, may have changed; <arch>/CONSTRAINTS.md too, when it is one of them.
With --none (a run that stopped: cannot reproduce, a new need, a decision or a design change),
only the issue's own folder may have changed.

A test that was there already may gain lines. When one of its lines is changed or taken out (an import is no matter), the analysis must say
that this test is rewritten, so that the person has read it (S23).

With --work, a fix is ok only when the person said yes to its analysis and nothing of it changed since (S16).
With --work, a fix whose analysis is risky (checks/analysis.json) is ok only when the person said yes to its
approach (doubt.py), while checks.doubt-check is on; --not-risky says why its words do not mean it. A yes whose approach, scope,
feature page or revert flags changed since is refused, also with the check off.

It prints one line of JSON and exits 0 when ok, 1 when not, 2 when it cannot run.

Python 3 with PyYAML.
"""
import argparse
import hashlib
import os
import re
import sys

from fix_common import (ISSUES_DIR, BadInput, analysis_of, bad, bar_problem, changes, emit, folders, git, is_protected, is_test,
                        norm, read_json)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_shared"))
import analysis  # noqa: E402
import issue_id  # noqa: E402
import depth as depths  # noqa: E402
import doubt  # noqa: E402
import handoff  # noqa: E402
import run_check  # noqa: E402
import secret_check  # noqa: E402
import tasks as tasklist  # noqa: E402
import where  # noqa: E402


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def snapshot(args):
    files = {}
    for f in args.files:
        full = os.path.join(args.repo, f)
        if not os.path.isfile(full):
            raise BadInput("the test file %s does not exist" % f)
        files[norm(f)] = sha256(full)
    if args.analysis:
        a = analysis_of(args.analysis)
        finding = a.get("finding") or finding_of(args.analysis)
        shows, text = dict(s.split("=", 1) for s in args.shows if "=" in s), "\n".join(read_text(os.path.join(args.repo, f)) for f in files)
        wrong = ["no test is named for %s: %s" % (e.get("id"), e.get("says")) for e in analysis.of_finding(a.get("expectations"), finding) if e.get("id") not in shows]
        wrong += ["the test %s, which should show %s, is in none of the files" % (name, e) for e, name in shows.items() if name.split("::")[-1].strip() not in text]
        if wrong:
            return {"ok": False, "problems": wrong, "plain": "The tests are not what the person read: %s." % "; ".join(wrong)}
    return {"ok": True, "files": files}


def finding_of(path):
    found = doubt.read_json(os.path.join(os.path.dirname(path), "finding.json"))
    return found.get("id") if isinstance(found, dict) else None


def read_text(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


IMPORTS = re.compile(r"^\s*(?:import\b|from\s+\S+\s+import\b|(?:const|let|var)\b.*\brequire\(|using\s+[\w.]+;|#include\b|use\s+[\w:\\]+)|^\s*[)}\]];?\s*$")


HEAD_OF = re.compile(r"^(\s*)(?:(?:async\s+)?(?:def|func|function|fn)\s+(?:\([^)]*\)\s*)?(\w+)|(?:it|test|specify)(?:\.\w+)*\(\s*([\"'`])(.+?)\3|"
                     r"(?:(?:public|private|protected|internal|static|async|final)\s+)*(?:void|Task|fun)\s+`?([\w ]+?)`?\s*\()")


def test_at(lines, n):
    """The name of the function or test that holds line n (counted from 0), or None when it stands in none."""
    indent = lambda ln: len(ln) - len(ln.lstrip())  # noqa: E731
    own = HEAD_OF.match(lines[n])
    if own:
        return own[2] or own[4] or own[5]
    for ln in reversed(lines[:n]):
        found = HEAD_OF.match(ln)
        if found and indent(ln) < indent(lines[n]):
            return found[2] or found[4] or found[5]
        if ln.strip() and indent(ln) == 0 and indent(lines[n]) and not found and not ln.startswith(("@", "#", ")", "}")):
            return None
    return None


def rewrites(repo, start, path, allowed=()):
    """The tests that were there at the start and that the change rewrites though nobody read that it would: a line of one is changed, gone or
    added. `allowed`: the names the analysis gives. New tests, blank lines and imports do not count; a line that stands in no test counts when
    it is changed or gone, for others may lean on it."""
    try:
        before, said = git(repo, "show", "%s:%s" % (start, path)).splitlines(), git(repo, "diff", "--no-renames", "-U0", start, "--", path)
    except BadInput:
        return []
    now, out = read_text(os.path.join(repo, path)).splitlines(), []
    there = {test_at(before, n) for n, ln in enumerate(before) if HEAD_OF.match(ln)}
    for m in re.finditer(r"(?m)^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", said):
        old, new = (range(int(m[i]) - 1, int(m[i]) - 1 + int(m[i + 1] or 1)) for i in (1, 3))
        hit = [(test_at(before, n), True) for n in old if before[n].strip() and not IMPORTS.match(before[n])]
        hit += [(test_at(now, n), False) for n in new if now[n].strip() and not IMPORTS.match(now[n])]
        out += [name or "a line outside its tests" for name, gone in hit if name not in allowed and (gone or name in there)]
    return list(dict.fromkeys(out))


def waits_for_yes(args):
    """Why a fix cannot end while the person's yes to its analysis is missing, or None when the yes counts. No setting turns this off."""
    work = args.work
    full = os.path.join(args.home, work)
    yes = doubt.yes_of(full, root=args.home)
    if yes and yes["counts"]:
        return None
    differs = doubt.changed(full, root=args.home)
    return differs + " Make the page again and ask the person" if differs else "No one said yes to the analysis of this fix: make its page, show it and wait for the answer"


def todo_only_ticked(repo, start):
    """True when the branch's task list differs from the start commit only by boxes going from [ ] to [x]."""
    todo = tasklist.todo_of(repo)
    try:
        before = git(repo, "show", "%s:%s" % (start, todo)).splitlines()
    except BadInput:
        return False
    with open(os.path.join(repo, todo), encoding="utf-8") as fh:
        after = fh.read().splitlines()
    if len(before) != len(after):
        return False
    return all(b == a or b.replace("- [ ]", "- [x]", 1) == a for b, a in zip(before, after))


def check(args):
    changed = changes(args.repo, args.start_head)
    own = "%s%s/" % (ISSUES_DIR, args.issue)
    problems = []
    if args.none:
        for path in sorted(changed):
            if not path.startswith(own):
                problems.append("%s changed, but the run stopped and may change nothing outside its issue folder." % path)
        return {"ok": not problems, "mode": "none", "changed": sorted(changed), "problems": problems}

    if args.restored:
        back = read_json(args.restored, "restore result").get("files") or []
        problems = ["%s changed, but it is not where the quality bar was lowered." % p for p in sorted(changed)
                    if not p.startswith(own) and p not in back]
        if not set(back) & set(changed):
            problems.append("Nothing was put back.")
        secret = secret_check.refusal(args.repo, sorted(changed))
        problems += [secret + "."] if secret else []
        waits = bar_problem(args.work, args.home)
        problems += [waits + "."] if waits else []
        return {"ok": not problems, "mode": "bar", "changed": sorted(changed), "scope": back, "tests": [], "problems": problems}

    a = analysis_of(args.analysis)
    named = analysis.rewritten(a)
    scope = {norm(i.get("file")) for i in a.get("scope") or [] if isinstance(i, dict) and i.get("file")}
    snap = read_json(args.tests_snapshot, "tests snapshot").get("files", {}) if args.tests_snapshot else {}
    for path in sorted(snap):
        if not is_test(path):
            problems.append("%s was written by the test writer but is not a test file; the test writer never changes product code." % path)
        full = os.path.join(args.repo, path)
        if not os.path.isfile(full):
            problems.append("The test %s was removed after it was shown to fail." % path)
        elif sha256(full) != snap[path]:
            problems.append("The test %s changed after it was shown to fail; the builder never changes the tests." % path)
    for path, status in sorted(changed.items()):
        if is_protected(path):
            problems.append("%s changed; a fix never changes the product model, the design or the quality bar." % path)
        elif path.startswith(own) or path in scope or path in snap:
            continue
        elif path == tasklist.todo_of(args.home) and status == "M" and todo_only_ticked(args.repo, args.start_head):
            continue
        else:
            problems.append("%s changed, but it is not in the analysis's scope." % path)
    for path, status in sorted(changed.items()):
        if is_test(path) and status == "M" and named.get(os.path.normpath(path), ()) is not None:
            problems += ["%s::%s was there already and is rewritten, and the analysis you read does not say so." % (path, name)
                         for name in rewrites(args.repo, args.start_head, path, named.get(os.path.normpath(path), ()))]
    if args.place.apart:  # the home is not in the change, so what this run's agents wrote there is asked of the session record
        ours, others = handoff.pages_changed(run_check.Run("fix-work", args.place.issue_dir, args.home))
        problems += ["%s changed; a fix never changes the product model, the design or the quality bar." % p for p in ours]
    secret = secret_check.refusal(args.repo, sorted(changed))
    if secret:
        problems.append(secret + ".")
    work = os.path.join(args.home, args.work)
    decided = os.path.join(work, "depth.json")
    open_still = doubt.unanswered(work, (doubt.read_json(os.path.join(work, "checks", "analysis.json")) or {}).get("risk_words"),
                                  depths.load(decided) if os.path.exists(decided) else None, why=args.not_risky, root=args.home)
    waits = None if open_still else waits_for_yes(args)
    if open_still or waits:
        problems.append((open_still or waits) + ".")
    out = {"ok": not problems, "mode": "fix", "changed": sorted(changed), "scope": sorted(scope), "tests": sorted(snap), "problems": problems}
    if args.place.apart and others:  # named, and not held against this run
        out["changed_by_others"] = others
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="Check the fix stayed inside its scope.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snapshot")
    s.add_argument("--files", nargs="+", required=True)
    where.arguments(s)
    s.add_argument("--out", required=True)
    s.add_argument("--analysis")
    s.add_argument("--shows", action="append", default=[], help="E1=<the name of the test that shows it>")
    c = sub.add_parser("check")
    c.add_argument("--analysis")
    c.add_argument("--start-head", required=True)
    c.add_argument("--issue", type=issue_id.typed_text, required=True)
    c.add_argument("--tests-snapshot")
    c.add_argument("--restored")
    c.add_argument("--work")
    c.add_argument("--not-risky")
    c.add_argument("--none", action="store_true")
    where.arguments(c)
    c.add_argument("--out")
    args = p.parse_args(argv)
    try:
        folders(args)
        if args.cmd == "snapshot":
            return emit(snapshot(args), args.out)
        if not (args.none or args.analysis or args.restored):
            raise BadInput("check needs --analysis, --restored, or --none for a run that stopped")
        if not args.none and not args.work:
            raise BadInput("check needs --work <W>, the run's working folder: the person's yes stands there")
        return emit(check(args), args.out)
    except (BadInput, depths.BadDepth) as exc:
        return bad("check_scope.py", exc)


if __name__ == "__main__":
    sys.exit(main())
