#!/usr/bin/env python3
"""Where Garura keeps its work in a project: the one helper every script asks for a path.

Everything Garura writes sits under .garura/, in the layout the product owner set on 2026-04-13:

    .garura/core/                       config, tools, context
    .garura/product/product/            the product model                       <product>
    .garura/product/ux/                 the screens and the design system       <ux>
    .garura/product/arch/               the design, the quality bar, the ADRs   <arch>
    .garura/project/issues/<n>/         one folder for each issue                <I>
      specs/                            the plan and the task list               <specs>
      evidence/                         run records and proofs                   <evidence>
      checkpoint/                       the status of each command and stop      <checkpoint>
      context/                          briefs, hand-ins, what was gathered      <context>
      review/                           review comments and verdicts             <review>

The places are read from the `places` block of .garura/core/config.yaml (settings.places_of checks them
against the layout). Commands, skills and agents name them by the words in angle brackets, as
`<arch>/DESIGN.md` or `<specs>/plan.md`; run_check.py and agent_brief.py fill them in, and `start` prints them.

The words, and what each one is:

    product, ux, arch, issues        the folders of the project
    design, constraints, adr         <arch>/DESIGN.md, <arch>/CONSTRAINTS.md, <arch>/adr
    notes                            .garura/CLAUDE.md: what a command adds to the project's instructions;
                                     the project's own CLAUDE.md is never changed
    specs, evidence, checkpoint,     the folders of an issue
    context, review
    plan, todo                       <specs>/plan.md, <specs>/todo.md
    eval                             <evidence>/eval: the hidden eval. Every agent's limits name it, and run
                                     records too, so no builder, test writer or reviewer reads it
    briefs, asked                    <context>/briefs, <context>/asked

    path(word, root=".", issue=None, issue_dir=None)   the path of a word, relative to the project's root
    issue_dir(issue=None, root=".")                    the issue's folder: the number given, else the one in
                                                       the branch's name, else _unfiled
    words(root=".", issue_dir=None)                    {word: path} for every word
    fill(text, root=".", issue_dir=None)               the text with every <word> filled in
    fill_all(data, root=".", issue_dir=None)           the same for every string of a manifest read from YAML
    in_issue(word, root=".")                           an issue's word inside the issue's folder: evidence/eval
    pattern(text, root=".")                            a glob such as "<issues>/*/<eval>/**", filled in: the
                                                       project's words as paths, an issue's words by in_issue

    python3 places.py [--issue <n> | --issue-dir <I>]  prints the words and their paths as JSON

Python 3, standard library only.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import settings  # noqa: E402

PROJECT = ("product", "ux", "arch", "issues")
ISSUE = settings.IN_ISSUE
# a file or a folder inside one of the places: (the place, the name inside it)
INSIDE = {
    "design": ("arch", "DESIGN.md"),
    "constraints": ("arch", "CONSTRAINTS.md"),
    "adr": ("arch", "adr"),
    "plan": ("specs", "plan.md"),
    "todo": ("specs", "todo.md"),
    "eval": ("evidence", "eval"),
    "briefs": ("context", "briefs"),
    "asked": ("context", "asked"),
}
NOTES = ".garura/CLAUDE.md"
WORDS = PROJECT + ("notes",) + ISSUE + tuple(INSIDE)
BRANCH_ISSUE = re.compile(r"^[\w.-]+/(\d+)-")


def _git_branch(root):
    """The branch's name; also on a branch with no commit yet."""
    p = subprocess.run(["git", "-C", root or ".", "symbolic-ref", "--short", "-q", "HEAD"], capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else ""


def issue_dir(issue=None, root="."):
    """The issue's folder, relative to the root: the number given, else the one in the branch's name, else _unfiled."""
    if not issue:
        m = BRANCH_ISSUE.match(_git_branch(root))
        issue = m.group(1) if m else "_unfiled"
    return "/".join((settings.places_of(root)["issues"], str(issue).lstrip("#")))


def path(word, root=".", issue=None, issue_dir=None):
    """The path of `word`, relative to the project's root. An issue's word takes `issue_dir`, else the issue
    `issue`, else the branch's issue."""
    if word not in WORDS:
        raise KeyError("places has no word %s; the words are %s" % (word, ", ".join(WORDS)))
    where = settings.places_of(root)
    if word == "notes":
        return NOTES
    if word in INSIDE:
        place, name = INSIDE[word]
        return "/".join((path(place, root, issue, issue_dir), name))
    if word in PROJECT:
        return where[word]
    folder = (issue_dir or globals()["issue_dir"](issue, root)).rstrip("/")
    return "/".join((folder, where[word]))


def words(root=".", issue_dir=None, issue=None):
    """{word: path} for every word, the issue's words for the issue folder given or the branch's."""
    folder = issue_dir or globals()["issue_dir"](issue, root)
    return {w: path(w, root, issue_dir=folder) for w in WORDS}


TOKEN = re.compile(r"<(%s)>" % "|".join(WORDS))


def fill(text, root=".", issue_dir=None):
    """The text with each <word> replaced by its path."""
    if not TOKEN.search(text or ""):
        return text
    found = words(root, issue_dir)
    return TOKEN.sub(lambda m: found[m.group(1)], text)


def fill_all(data, root=".", issue_dir=None):
    """Every string of a list or a mapping (a command's manifest) with its words filled in."""
    if isinstance(data, str):
        return fill(data, root, issue_dir)
    if isinstance(data, list):
        return [fill_all(x, root, issue_dir) for x in data]
    if isinstance(data, dict):
        return {k: fill_all(v, root, issue_dir) for k, v in data.items()}
    return data


def in_issue(word, root="."):
    """The path of one of an issue's words inside the issue's folder: evidence for evidence, evidence/eval for eval."""
    if word in INSIDE and INSIDE[word][0] in ISSUE:
        return "/".join((in_issue(INSIDE[word][0], root), INSIDE[word][1]))
    if word not in ISSUE:
        raise KeyError("%s is not a place inside an issue's folder" % word)
    return settings.places_of(root)[word]


def pattern(text, root="."):
    """A glob with its words filled in: the project's words as their paths, an issue's words as their path inside
    the issue's folder, so "<issues>/*/<eval>/**" is ".garura/project/issues/*/evidence/eval/**"."""
    def one(m):
        word = m.group(1)
        if word in ISSUE or word in INSIDE and INSIDE[word][0] in ISSUE:
            return in_issue(word, root)
        return path(word, root)
    return TOKEN.sub(one, text or "")


def main(argv=None):
    p = argparse.ArgumentParser(description="Print where Garura keeps its work in this project.")
    p.add_argument("--issue")
    p.add_argument("--issue-dir")
    p.add_argument("--root", default=".")
    a = p.parse_args(argv)
    try:
        out = {"ok": True, "places": words(a.root, a.issue_dir, a.issue)}
    except settings.BadSetting as exc:
        out = {"ok": False, "plain": str(exc)}
    print(json.dumps(out, indent=1))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
