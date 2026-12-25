#!/usr/bin/env python3
"""The author's self-review of a change, before it goes up for review (S2). A script, so the same change gives the same list.

Usage:
    python3 self_review.py --merge-base <sha> --issue <n> [--plan <specs>/plan.md] --out <W>/self-review.md [--repo .]

It checks the branch's change since the merge base the way its author should before asking anyone to look, and writes a
short checklist that travels in the pull request's body. It informs the people who read the pull request; it is never the
verdict, which comes from the reviewers, and no reviewer sees it. Each line is ticked `[x]`, crossed `[ ]` with the place
that broke it, or `[?]` with what a person looks at, because only a person can tell.

Scope
  Matches the issue     every changed file is one the plan names ("Files likely touched"), a test of one, or Garura's own
                        documents of the work; the others are named
  Reasonable size       at most 300 changed lines; past that, a person checks that the tasks explain it
  No stray artifacts    no debug print, debugger call or scratch file in what the change adds
Quality
  Tests present         a change of code changes a test too
  Commits are clean     each commit subject has the conventional form, type(scope): subject, and names the issue
  No secrets            no changed file looks like a secret (_shared/secret_check.py); the file is named, never its words
  Docs in step          for a person: whether the docs follow the change
  Nothing broken        a TODO or FIXME the change adds is named for a person

It reads the commit subjects, which the author wrote; it reads no review and no eval. Prints
{"ok", "out", "failed", "for_a_person"}. Exit 0 written, 2 git or a file cannot be read.

Python 3, standard library only.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import git_plain  # noqa: E402
import issue_id  # noqa: E402
import issue_name  # noqa: E402
import places  # noqa: E402
import secret_check  # noqa: E402
import tasks as tasklist  # noqa: E402
import where  # noqa: E402

TEST = re.compile(r"(^|/)(tests?|__tests__|specs?|fixtures)/|(^|/)test_[^/]*$|_test\.\w+$|\.(test|spec)\.\w+$|Tests?\.(java|cs)$")
DOCS = re.compile(r"\.(md|mdx|rst|txt|adoc)$|(^|/)docs?/", re.I)
STRAY = re.compile(r"\b(console\.log|print\(|println!?\(|System\.out\.print|debugger\b|pdb\.set_trace|breakpoint\(\)|binding\.pry|var_dump\(|dd\()")
SCRATCH = re.compile(r"(^|/)(scratch|tmp|temp|untitled)[^/]*$|\.(orig|bak|swp|rej)$", re.I)
UNFINISHED = re.compile(r"\b(TODO|FIXME|XXX)\b")
SUBJECT = re.compile(r"^(feat|fix|docs|refactor|test|tests|chore|perf|build|ci|style|revert)(\([^)]+\))?!?: \S")
MOST_LINES = 300
SHOWN = 4  # places named on one line


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError("git %s: %s" % (" ".join(args), p.stderr.strip()))
    return p.stdout


def added_lines(diff):
    """{path: [(line, text)]} of what the change adds."""
    out, path, n = {}, None, 0
    for line in diff.splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("@@"):
            n = int(re.search(r"\+(\d+)", line).group(1))
        elif path and line.startswith("+"):
            out.setdefault(path, []).append((n, line[1:]))
            n += 1
        elif path and not line.startswith("-"):
            n += 1
    return out


def named(items):
    shown = ", ".join("`%s`" % i for i in items[:SHOWN])
    return shown + (" and %d more" % (len(items) - SHOWN) if len(items) > SHOWN else "")


def line(state, name, why):
    return "- [%s] %s: %s" % (state, name, why)


def review(repo, base, plan_path, issue, home=None, place=None):
    home = home or repo
    files = [f for f in git_plain.names(git(repo, "diff", "--name-only", "--no-renames", "-z", "--diff-filter=d", "%s..HEAD" % base)) if f]
    diff = git(repo, "diff", "--no-color", "%s..HEAD" % base)
    added = added_lines(diff)
    try:
        with open(os.path.join(home, plan_path), encoding="utf-8") as fh:
            blocks = tasklist.parse_plan(fh.read())["blocks"]
    except OSError:
        blocks = []
    planned = [f.split(" ")[0] for b in blocks for f in b.get("files") or []]
    ours = (places.path("issues", home) + "/",) + tuple(places.path(w, home) + "/" for w in ("product", "ux", "arch"))
    subject = lambda p: re.sub(r"(?i)(^test[_-]?|[._-]?(tests?|spec)$)", "", re.sub(r"(\.(test|spec))?\.\w+$", "", os.path.basename(p))).lower()  # noqa: E731
    mapped = lambda p: p.startswith(ours) or p in ("CHANGELOG.md",) or any(  # noqa: E731
        p == f or p.startswith(f.rstrip("/*") + "/") for f in planned) or TEST.search(p) and any(subject(f) == subject(p) for f in planned)
    code = [f for f in files if not TEST.search(f) and not DOCS.search(f) and not f.startswith(ours)]
    out = ["Rules: the self-review of the author, by script (the same change gives the same list). It informs; the reviewers decide.", "", "### Scope"]
    stray_files = [f for f in files if not planned or not mapped(f)]
    if not planned:
        out.append(line("?", "Matches the issue", "the plan names no files, so a person checks that each changed file belongs to it"))
    else:
        out.append(line(" " if stray_files else "x", "Matches the issue", "%s no task names" % named(stray_files) if stray_files else
                        "every changed file is one a task names, a test of one, or a document of the work"))
    size = sum(int(a) + int(b) for a, b, *_ in (r.split("\t") for r in git(repo, "diff", "--numstat", "%s..HEAD" % base).splitlines()) if a.isdigit() and b.isdigit())
    out.append(line("x" if size <= MOST_LINES else "?", "Reasonable size", "%d lines changed%s" % (
        size, "" if size <= MOST_LINES else "; a person checks that the tasks explain it")))
    stray = ["%s:%d" % (p, n) for p, rows in sorted(added.items()) if not TEST.search(p) and not DOCS.search(p) for n, t in rows if STRAY.search(t)]
    stray += [f for f in files if SCRATCH.search(f)]
    out.append(line(" " if stray else "x", "No stray artifacts", "%s keeps debug output or a scratch file" % named(stray) if stray else "no debug output or scratch file is added"))
    out += ["### Quality"]
    tests = [f for f in files if TEST.search(f)]
    if code and not tests:
        out.append(line(" ", "Tests present", "%s changed and no test did" % named(code)))
    else:
        out.append(line("x", "Tests present", "%d test file(s) changed with the code" % len(tests) if code else "no code changed"))
    commits = [c.split(" ", 1) for c in git(repo, "log", "--format=%h %s %(trailers:key=Issue,separator=%x20)", "%s..HEAD" % base).splitlines() if c.strip()]
    bad = [h for h, s in commits if not SUBJECT.match(s) or issue_name.said(issue, home, place) not in s]
    name = issue_name.said(issue, home, place)
    out.append(line(" " if bad else "x", "Commits are clean", "%s lack the form type(scope): subject%s" % (named(bad), name and ", or " + name) if bad else
                    "%d commit(s), each in the conventional form%s" % (len(commits), name and " and naming " + name)))
    secrets = [s["file"] for s in secret_check.found(repo, files)]
    out.append(line(" " if secrets else "x", "No secrets", "%s looks like a secret" % named(secrets) if secrets else "no changed file looks like a secret"))
    out.append(line("?", "Docs in step", "a person checks that the docs and the README follow the change" if code else "only documents changed"))
    left = ["%s:%d" % (p, n) for p, rows in sorted(added.items()) for n, t in rows if UNFINISHED.search(t)]
    out.append(line("?" if left else "x", "Nothing obviously broken", "%s adds a TODO; a person checks it blocks nothing" % named(left) if left else "no TODO or FIXME is added"))
    text = "\n".join(out) + "\n"
    return {"text": text, "failed": text.count("- [ ]"), "for_a_person": text.count("- [?]")}


def main(argv=None):
    ap = argparse.ArgumentParser(description="The author's self-review of a change, by script.")
    ap.add_argument("--merge-base", required=True)
    ap.add_argument("--issue", type=issue_id.typed_text, required=True)
    ap.add_argument("--plan")
    ap.add_argument("--out", required=True)
    where.arguments(ap)
    ns = ap.parse_args(argv)
    try:
        where.folders(ns)
        plan = ns.plan or tasklist.plan_of(ns.home, issue_dir=os.path.join(places.path("issues", ns.home), str(ns.issue)))
        result = review(ns.repo, ns.merge_base, plan, ns.issue, ns.home, ns.place)
        os.makedirs(os.path.dirname(os.path.abspath(ns.out)), exist_ok=True)
        with open(ns.out, "w", encoding="utf-8") as fh:
            fh.write(result["text"])
    except (RuntimeError, OSError, ValueError, where.Stop, places.settings.BadSetting) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    print(json.dumps({"ok": True, "out": ns.out, "failed": result["failed"], "for_a_person": result["for_a_person"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
