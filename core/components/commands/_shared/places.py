#!/usr/bin/env python3
"""Where Garura keeps its work in a project: the one helper every script asks for a path.

Everything Garura writes sits under .garura/, in the layout the product owner set on 2026-04-13:

    .garura/core/                       config, tools, context
    .garura/product/product/<name>/     the product model of one product        <product>
    .garura/product/ux/<name>/          its screens and design system           <ux>
    .garura/product/arch/<name>/        its design, quality bar and ADRs        <arch>
    .garura/project/issues/<n>/         one folder for each issue                <I>
      specs/                            the plan and the task list               <specs>
      evidence/                         run records and proofs                   <evidence>
      checkpoint/                       the status of each command and stop      <checkpoint>
      context/                          briefs, hand-ins, what was gathered      <context>
      review/                           review comments and verdicts             <review>

One repository holds the model of one product or of several (#1137): each product has a folder of its own, named
by the product, under each of the three product places, and the issues stay shared, since an issue names its product.
Which product a word means is decided by product_of, in this order:

    1. the product named (start's --product, the first word of a command's arguments)
    2. the product remembered for the issue: <checkpoint>/product.json, which start writes
    3. the old single model: a product place that holds _index.yaml at its top is the model itself, as before #1137
       (the install moves it into a folder of its own)
    4. the one product folder the repository holds
    With none, the words mean the product places themselves, where nothing is yet. With several and none named or
    remembered, product_of(strict=True) refuses with the names, and path() falls back to the places themselves.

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

    product_of(root, issue_dir, issue, name, strict)   the product the work is on, or None (see above)
    products(root)                                     the names of the repository's product folders
    remember(name, root, issue_dir)                    keep the product for the issue, so later commands need no name
    top(word, root=".")                                a product place itself, which holds every product's folder
    anywhere(word, root=".")                           a pattern that matches the path of a word for any product:
                                                       what sorts files (a document, the quality bar) names them all
    path(word, root=".", issue=None, issue_dir=None,   the path of a word, relative to the project's root
         product=None)
    issue_dir(issue=None, root=".")                    the issue's folder: the number given, else the one in
                                                       the branch's name, or with the code apart the one the
                                                       session works on, else _unfiled
    words(root=".", issue_dir=None)                    {word: path} for every word
    fill(text, root=".", issue_dir=None)               the text with every <word> filled in
    fill_all(data, root=".", issue_dir=None)           the same for every string of a manifest read from YAML
    in_issue(word, root=".")                           an issue's word inside the issue's folder: evidence/eval
    pattern(text, root=".")                            a glob such as "<issues>/*/<eval>/**", filled in: the
                                                       project's words as paths, an issue's words by in_issue
    shown(text, root=".")                              the text as a record may quote it: the project's own path
                                                       relative to it ("." alone), any other path in the home
                                                       folder starting with ~/

    python3 places.py [--issue <n> | --issue-dir <I>] [--product <name>]   prints the words and their paths as JSON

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
import issue_id  # noqa: E402
import settings  # noqa: E402

PROJECT = ("product", "ux", "arch", "issues")
PER_PRODUCT = ("product", "ux", "arch")  # each holds one folder for each product
NAME = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
REMEMBERED = "product.json"  # in the issue's <checkpoint>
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
    "given": ("context", "sources"),
}
NOTES = ".garura/CLAUDE.md"
WORDS = PROJECT + ("notes",) + ISSUE + tuple(INSIDE)


def _git_branch(root):
    """The branch's name; also on a branch with no commit yet."""
    p = subprocess.run(["git", "-C", root or ".", "symbolic-ref", "--short", "-q", "HEAD"], capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else ""


def issue_dir(issue=None, root="."):
    """The issue's folder, relative to the root: the number given, else the one in the branch's name, else _unfiled."""
    ids = issue_id.of(root)
    if not issue and settings.code_of(root):  # the home's branch says nothing about an issue whose code is elsewhere
        import where  # it asks this file for places
        issue = where.issue_of_session(root, os.environ.get("CLAUDE_CODE_SESSION_ID")) or "_unfiled"
    if not issue:
        issue = ids.in_branch(_git_branch(root)) or "_unfiled"
    return "/".join((settings.places_of(root)["issues"], str(ids.value(issue) or issue).lstrip("#")))


class NoProduct(settings.BadSetting):
    """Several products and none named: the plain words name them."""

    def __init__(self, plain, names=()):
        settings.BadSetting.__init__(self, plain)
        self.names = list(names)


def name_of(text):
    """A folder name for a product: the words in lower case, joined by hyphens (the repository's folder name too)."""
    return re.sub(r"[^a-z0-9]+", "-", str(text or "").lower()).strip("-")[:40].strip("-")


def is_name(text):
    return bool(NAME.match(str(text or "")))


def single(root="."):
    """True when the product place holds one model at its top (_index.yaml), as before #1137."""
    return os.path.isfile(os.path.join(root, settings.places_of(root)["product"], "_index.yaml"))


def products(root="."):
    """The names of the product folders under the product place, sorted; none while it holds a single model."""
    top = os.path.join(root, settings.places_of(root)["product"])
    if single(root) or not os.path.isdir(top):
        return []
    return sorted(n for n in os.listdir(top) if os.path.isdir(os.path.join(top, n)) and is_name(n))


def remembered(root=".", issue_dir=None):
    """The product remembered for the issue, or None."""
    if not issue_dir:
        return None
    try:
        with open(os.path.join(root, issue_dir, settings.places_of(root)["checkpoint"], REMEMBERED), encoding="utf-8") as fh:
            name = json.load(fh).get("product")
    except (OSError, ValueError, AttributeError):
        return None
    return name if is_name(name) else None


def remember(name, root=".", issue_dir=None):
    """Keep the product for the issue, in <checkpoint>/product.json."""
    folder = os.path.join(root, issue_dir or globals()["issue_dir"](None, root), settings.places_of(root)["checkpoint"])
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, REMEMBERED), "w", encoding="utf-8") as fh:
        json.dump({"product": name}, fh)
        fh.write("\n")


def product_of(root=".", issue_dir=None, issue=None, name=None, strict=False):
    """The product the work is on: the name given, else the issue's, else the only one; None when the places hold
    a single model or no product yet. Several and none named: NoProduct when strict, else None."""
    if name:
        if not is_name(name):
            raise settings.BadSetting("%s is not a product name: use lower-case letters, digits and hyphens, such as %s."
                                      % (name, name_of(name) or "shop"))
        return name
    found = remembered(root, issue_dir or globals()["issue_dir"](issue, root))
    if found:
        return found
    names = products(root)
    if len(names) == 1:
        return names[0]
    if len(names) > 1 and strict:
        raise NoProduct("This repository holds the products %s: name the one the work is on, as the first word of the "
                        "command, such as /design-tech %s." % (", ".join(names), names[0]), names)
    return None


def top(word, root="."):
    """The product place itself (product, ux or arch), which holds one folder for each product."""
    if word not in PER_PRODUCT:
        raise KeyError("%s is not a product place; they are %s" % (word, ", ".join(PER_PRODUCT)))
    return settings.places_of(root)[word]


def anywhere(word, root="."):
    """A regular expression that matches a path of `word` for any product, and for the single place before #1137:
    "<arch>/CONSTRAINTS.md" matches .garura/product/arch/CONSTRAINTS.md and .garura/product/arch/argus/CONSTRAINTS.md."""
    if word in PER_PRODUCT:
        return re.compile(r"^%s(?:/|$)" % re.escape(top(word, root)))
    if word in INSIDE and INSIDE[word][0] in PER_PRODUCT:
        place, name = INSIDE[word]
        return re.compile(r"^%s/(?:[^/]+/)?%s(?:/|$)" % (re.escape(top(place, root)), re.escape(name)))
    raise KeyError("%s is not a word of a product place" % word)


def path(word, root=".", issue=None, issue_dir=None, product=None):
    """The path of `word`, relative to the project's root. An issue's word takes `issue_dir`, else the issue
    `issue`, else the branch's issue. A product's word takes `product`, else product_of."""
    if word not in WORDS:
        raise KeyError("places has no word %s; the words are %s" % (word, ", ".join(WORDS)))
    where = settings.places_of(root)
    if word == "notes":
        return NOTES
    if word in INSIDE:
        place, name = INSIDE[word]
        return "/".join((path(place, root, issue, issue_dir, product), name))
    if word in PER_PRODUCT:
        product = product or product_of(root, issue_dir, issue)
        return "/".join((where[word], product)) if product else where[word]
    if word in PROJECT:
        return where[word]
    folder = (issue_dir or globals()["issue_dir"](issue, root)).rstrip("/")
    return "/".join((folder, where[word]))


def words(root=".", issue_dir=None, issue=None, product=None):
    """{word: path} for every word, the issue's words for the issue folder given or the branch's."""
    folder = issue_dir or globals()["issue_dir"](issue, root)
    product = product or product_of(root, folder)
    return {w: path(w, root, issue_dir=folder, product=product) for w in WORDS}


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


def _spellings(path):
    """The ways one folder may be written: as given and with its links followed (/var and /private/var)."""
    return sorted({p for p in (os.path.abspath(path), os.path.realpath(path)) if p != os.sep}, key=len, reverse=True)


def shown(text, root="."):
    """The text with no path as the machine holds it: a path inside the project is relative to it, the project itself is
    ".", and any other path in the home folder starts with ~/. A name that only spells a path with dashes is left alone."""
    if not isinstance(text, str) or not text:
        return text
    for folder in _spellings(root):
        text = re.sub(r"(?<![\w.-])%s(?:/(?=[^\s/])|(?![\w./-]))" % re.escape(folder),
                      lambda m: "" if m.group(0).endswith("/") else ".", text)
    for home in _spellings(os.path.expanduser("~")):
        text = re.sub(r"(?<![\w.-])%s(?=/|(?![\w.-]))" % re.escape(home), "~", text)
    return text


def main(argv=None):
    p = argparse.ArgumentParser(description="Print where Garura keeps its work in this project.")
    p.add_argument("--issue", type=issue_id.typed_text)
    p.add_argument("--issue-dir")
    p.add_argument("--product")
    p.add_argument("--root", default=".")
    a = p.parse_args(argv)
    try:
        folder = a.issue_dir or issue_dir(a.issue, a.root)
        product = product_of(a.root, folder, name=a.product, strict=True)
        out = {"ok": True, "product": product, "products": products(a.root), "places": words(a.root, folder, product=product)}
    except settings.BadSetting as exc:
        out = {"ok": False, "plain": str(exc), "products": getattr(exc, "names", None)}
    print(json.dumps(out, indent=1))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
