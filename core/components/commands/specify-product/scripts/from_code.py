#!/usr/bin/env python3
"""/specify-product --from-code: the product model of a product that exists, built from its code, its tests and its documents
(#1129). The command holds the workflow; this script says what comes next, makes the pages a person answers, and records
the answers. The product manager does the work, one job at a time: first the map, then one job for each capability.

Usage (from the project's root; <I> is the issue's folder, <W> its working folder <I>/context/specify-product):
    python3 from_code.py next   --issue-dir <I>
    python3 from_code.py answer --issue-dir <I> --answer "<their words>" [--change Q4="<their answer>" ...]
                                [--leave C3 ...] [--say "<what is wrong>"]
    python3 from_code.py lines  --issue-dir <I>
    python3 from_code.py drift  [--product <product>]

next    what comes after handoff.py said go-on. It runs handoff.py next itself when the last agent's work was not looked
        at yet. In order:
          - no map yet: start the product manager on the map (job `map`);
          - a map that passes its check and waits for the person: `ask`, with its page <W>/map/stop.md (S22);
          - each capability of the approved map in turn: start a new product manager on it (job `capability`), then
            `ask`, with the capability's page <W>/cap-<id>/stop.md (S23). After a correction, a new one puts it right;
          - every capability written: `go-on`.
        An agent that handed in `done` is never woken: each pass starts a new one (ADR 079). The check's one round of
        fixes counts again for each pass.
answer  the person's words at the page that waits. A plain yes approves the map, or settles the capability's questions as
        proposed. --leave leaves a capability of the map out. --change answers a question otherwise; --say says what is
        wrong. Both start a new product manager to put it right: the map is then shown again. Every answer goes into
        <evidence>/approvals.md and <page folder>/answer.json.
lines   writes <W>/cited-lines.md: every line the model's pages cite from code, tests and documents, as it read at the
        commit each page records, for the fresh-eyes reviewer, who checks each claim against its line (S26).
drift   names every page whose cited lines changed since the commit it records (S27). Exit 1 when one did.

The map is <W>/map/map.json, which the product manager writes; check_map() holds it to its shape (check_product_model.py
runs it while the map waits). The map is:

    {"repositories": [{"name": "shop", "path": ".", "commit": "<the commit read>"}],
     "documents": ["document: shop:docs/ordering.md:1-5"],
     "capabilities": [{"id": "C1", "name": "Place an order", "for": "a shopper",
                       "reached_by": [{"kind": "route", "what": "the checkout sends the basket", "source": "code: shop:orders/app.py:7-15"}],
                       "through": [{"what": "payments hears of the order", "source": "code: shop:orders/app.py:14"}],
                       "tests": ["test: shop:orders/test_orders.py:4-5"], "documents": ["document: shop:docs/ordering.md:3"]}],
     "left_out": [{"what": "the message bus", "why": "how the services talk, not something anyone reaches"}]}

A source is `<kind>: <where>`: `code: <repository>:<path>:<line>[-<line>]`, the same for `test:`, `document:` with or without
the repository (else a path from the project's root, or a file of <product>/sources/), and `person: Q<n>`.

Python 3 with PyYAML.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
sys.path.insert(0, HERE)
import approvals  # noqa: E402
import handoff  # noqa: E402
import places  # noqa: E402
import run_check  # noqa: E402
import stop_page  # noqa: E402

COMMAND = "specify-product"
MODE = "from-code"
REACH = ("screen", "route", "interface", "event", "job", "command", "function", "pipeline")
KINDS = ("code", "test", "document", "person")
SOURCE = re.compile(r"\b(code|test|document|person):\s*((?:[^\s:,;()\[\]]+:)+\d+(?:-\d+)?|Q\d+)(?![\w-])")
SHA = re.compile(r"^[0-9a-f]{7,40}$")
MAP_COVER = [
    "how to find what a user or another system can reach in a codebase of this kind: screens, routes, public interfaces, "
    "events consumed, timed jobs, commands, public functions or pipeline ends, and how to follow the calls behind them",
    "how a capability of a product that exists is told apart from how it is built",
]
PAGE_COVER = [
    "what a feature page holds, and how its acceptance criteria are written",
    "how a decision keeps its trace, and when a proposed answer is left out because nothing backs it",
    "the guide of the subject the product is about",
]


class Wrong(Exception):
    """Something the one who called can put right."""


# --- sources ------------------------------------------------------------------------------------------

def git(path, *args):
    p = subprocess.run(["git", "-C", path, *args], capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else None


def has_commit(path, sha):
    return bool(SHA.match(sha or "")) and git(path, "cat-file", "-e", sha + "^{commit}") is not None


def lines_of(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read().splitlines()
    except OSError:
        return None


def locate(kind, where, repos, product, root="."):
    """{"repo", "path", "file", "start", "end"} of one source, or {"problem"}. `repos` is {name: path}."""
    if kind == "person":
        return {"person": where} if re.fullmatch(r"Q\d+|[\w.-]+\.[A-Za-z]{1,5}:\d+(?:-\d+)?", where) else {
            "problem": "person: %s is neither a question (Q3) nor a line of what the person gave" % where}
    m = re.fullmatch(r"(.+?):(\d+)(?:-(\d+))?", where)
    if not m:
        return {"problem": "%s: %s gives no line: write <path>:<line>" % (kind, where)}
    path, start, end = m[1], int(m[2]), int(m[3] or m[2])
    repo, _, rest = path.partition(":")
    if rest and repo in repos:
        full, path = os.path.join(root, repos[repo], rest), rest
    elif kind in ("code", "test"):
        return {"problem": "%s: %s names no repository of the index: write <repository>:<path>:<line>" % (kind, where)}
    else:
        repo = None
        full = os.path.join(root, path)
        if not os.path.isfile(full):
            full = os.path.join(product, "sources", path)
    lines = lines_of(full)
    if lines is None:
        return {"problem": "%s: %s is not there" % (kind, where)}
    if start < 1 or end < start or end > len(lines):
        return {"problem": "%s: %s cites line %d, and the file has %d lines" % (kind, where, end, len(lines))}
    return {"repo": repo, "path": path, "file": full, "start": start, "end": end}


def repositories(idx, root="."):
    """({name: path}, problems) from the `repositories` of _index.yaml."""
    out, problems = {}, []
    for r in idx.get("repositories") or []:
        if not isinstance(r, dict) or not r.get("name") or not r.get("path"):
            problems.append("a repository of _index.yaml needs a name and a path")
            continue
        out[str(r["name"])] = str(r["path"])
        if git(os.path.join(root, str(r["path"])), "rev-parse", "--git-dir") is None:
            problems.append("the repository %s (%s) is not a git repository" % (r["name"], r["path"]))
    return out, problems


def part_of(text, heading):
    """The lines under `## <heading>`, up to the next heading of that level."""
    out, inside = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip().lower().startswith(heading.lower())
            continue
        if inside:
            out.append(line)
    return out


def page_sources(text):
    """({n: (kind, where)}, {repo: commit}) of a page's Sources part."""
    marks, commits = {}, {}
    for line in part_of(text, "Sources"):
        m = re.match(r"\s*[-*]\s+\[(\d+)\]\s+(code|test|document|person):\s*(\S+)", line)
        if m:
            marks[m[1]] = (m[2], m[3].rstrip(".,;"))
        c = re.match(r"\s*[-*]\s+\**Checked against:?\**:?\s*(.*)$", line, re.I)
        if c:
            for name, sha in re.findall(r"([\w.-]+)\s*(?:@|\s)\s*([0-9a-f]{7,40})\b", c[1]):
                commits[name] = sha
    return marks, commits


def without_sources(text):
    """The text with its source lines and every `<kind>: <where>` taken out: what a person reads as the product's words."""
    keep = [ln for ln in text.splitlines() if not re.match(r"\s*[-*]\s+(\[\d+\]\s+(code|test|document|person):|\**Checked against)", ln, re.I)]
    return SOURCE.sub("", "\n".join(keep))


def marks_in(line):
    return re.findall(r"\[(\d+)\](?!\()", line)


# --- the checks of a model written from code -------------------------------------------------------

CLAIMS = re.compile(r"^(Rules|Acceptance criteria)\s*:\s*(.*)$", re.I)
TAGGED = re.compile(r"(?<![\w-])[AQ]\d+\b")


def claims(text):
    """(line, is it an acceptance criterion or a Must-never line) of each claim under Rules and Acceptance criteria."""
    out, under, depth = [], None, -1
    for line in part_of(text, "Expectation"):
        m = re.match(r"^(\s*)[-*]\s+(.*)$", line)
        if not m:
            continue
        indent, body = len(m[1]), m[2].strip()
        if under is not None and indent <= depth:
            under = None
        label = CLAIMS.match(re.sub(r"\*", "", body))
        if label and indent == 0:
            under, depth = label[1].lower(), indent
            if label[2].strip():
                out.append((body, False))
            continue
        if under:
            out.append((body, under == "acceptance criteria"))
    return out


def check_model(base, idx, texts, live_pages, root=".", errors=None, warnings=None):
    """The rules of a model written from code (S24, S25, S27, S28). `live_pages` are the pages of live parts."""
    errors, warnings = errors if errors is not None else [], warnings if warnings is not None else []
    repos, problems = repositories(idx, root)
    errors += ["[sources-kind] " + p for p in problems]
    readme = texts.get("README.md", "")
    for section in ("Asked for, not built", "Suspected defects"):
        if not re.search(r"(?mi)^#+\s+%s" % re.escape(section), readme):
            errors.append("[readme] README.md has no '%s' section; write None. when there is nothing" % section)
    for rel, text in texts.items():
        marks, commits = page_sources(text)
        for n, (kind, where) in marks.items():
            found = locate(kind, where, repos, base, root)
            if "problem" in found:
                errors.append("[sources-kind] %s [%s]: %s" % (rel, n, found["problem"]))
        for kind, where in SOURCE.findall("\n".join(ln for ln in text.splitlines() if not re.match(r"\s*[-*]\s+\[\d+\]", ln))):
            found = locate(kind, where.rstrip(".,;"), repos, base, root)
            if "problem" in found:
                errors.append("[sources-kind] %s: %s" % (rel, found["problem"]))
        body = "\n".join(ln for ln in text.splitlines() if ln not in part_of(text, "Sources"))
        for n in sorted(set(marks_in(body)) - set(marks), key=int):
            errors.append("[sources-kind] %s uses [%s], which its Sources do not name" % (rel, n))
        cited = {locate(k, w, repos, base, root).get("repo") for k, w in marks.values() if k != "person"} - {None}
        for repo in sorted(cited):
            if repo not in commits:
                errors.append("[commit] %s cites %s and its Sources record no commit of it: '- Checked against: %s <commit>'" % (rel, repo, repo))
            elif not has_commit(os.path.join(root, repos[repo]), commits[repo]):
                errors.append("[commit] %s was checked against %s %s, which that repository does not hold" % (rel, repo, commits[repo]))
        if rel not in live_pages or not marks:
            continue
        for line, criterion in claims(text):
            said = re.sub(r"(?i)\(?\bproven by \[\d+\]\)?", "", line)  # the note on a test is no source of the claim
            used = [marks[n] for n in marks_in(said) if n in marks]
            if not marks_in(said) and not TAGGED.search(said):
                errors.append("[claim] %s: \"%s\" cites no source; add the [n] of its line in Sources, or a tag" % (rel, line[:90]))
            kinds = {k for k, _ in used}
            if kinds and kinds <= {"document"} and not TAGGED.search(line):
                errors.append("[built-from-document] %s: \"%s\" rests on a document only, so it is asked for and not built: "
                              "put it under 'Asked for, not built' in README" % (rel, line[:90]))
            if re.search(r"(?i)suspected defect|\bD\d+\b", line) and not kinds & {"code", "test"}:
                errors.append("[defect] %s: \"%s\" names a suspected defect with no line of code or test: write it as the code behaves" % (rel, line[:90]))
            if criterion:
                proven = re.search(r"(?i)\bproven by \[(\d+)\]", line)
                if proven and marks.get(proven[1], ("",))[0] != "test":
                    errors.append("[proven] %s: \"%s\" says it is proven by [%s], which is no test" % (rel, line[:90], proven[1]))
                elif not proven and not re.search(r"(?i)not proven by a test", line):
                    warnings.append("[proven] %s: \"%s\" says neither 'proven by [n]' nor 'not proven by a test'; a note only" % (rel, line[:90]))
    check_readme(readme, texts, live_pages, repos, base, root, errors)
    return errors, warnings


def readme_part(readme, section):
    out, inside = [], False
    for line in readme.splitlines():
        if line.startswith("#"):
            inside = line.lstrip("#").strip().lower().startswith(section.lower())
            continue
        if inside and re.match(r"\s*[-*]\s+", line):
            out.append(line.strip())
    return out


def kinds_of_line(line, marks):
    return {k for k, _ in SOURCE.findall(line)} | {marks[n][0] for n in marks_in(line) if n in marks}


def check_readme(readme, texts, live_pages, repos, base, root, errors):
    """What a document asked for and the code does not do is open work; a suspected defect stays as the code behaves (S25)."""
    marks = page_sources(readme)[0]
    for line in readme_part(readme, "Asked for, not built"):
        kinds = kinds_of_line(line, marks)
        if "document" not in kinds:
            errors.append("[asked-not-built] README.md: \"%s\" cites no line of a document" % line[:90])
        if kinds & {"code", "test"}:
            errors.append("[asked-not-built] README.md: \"%s\" cites code or a test, so it is built: write it on its feature page" % line[:90])
    listed = {}
    for line in readme_part(readme, "Suspected defects"):
        d = re.match(r"[-*]\s+\**(D\d+)", line)
        if d:
            listed[d[1]] = line
            if not kinds_of_line(line, marks) & {"code", "test"}:
                errors.append("[defect] README.md: %s cites no line of code or test" % d[1])
    stated = {d for rel in live_pages for d in re.findall(r"\b(D\d+)\b", texts.get(rel, ""))}
    for d in sorted(set(listed) - stated):
        errors.append("[defect] %s is a suspected defect and no live page states it as the code behaves; the model never fixes it" % d)
    for d in sorted(stated - set(listed)):
        errors.append("[defect] %s is named on a page and not listed under 'Suspected defects' in README" % d)


# --- the map ---------------------------------------------------------------------------------------

def work_of(issue_dir, root="."):
    return os.path.join(places.path("context", root, issue_dir=issue_dir.rstrip("/")), COMMAND)


def map_file(issue_dir, root="."):
    return os.path.join(work_of(issue_dir, root), "map", "map.json")


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def check_map(issue_dir, root=".", product=None):
    """Hold the map to its shape (S22, S28) and, when it holds, draw it in full as <W>/map/map.md."""
    product = product or places.path("product", root)
    data, errors = read_json(os.path.join(root, map_file(issue_dir, root))), []
    if not isinstance(data, dict):
        return {"ok": False, "errors": ["[map] %s is missing or is not JSON" % map_file(issue_dir, root)], "warnings": []}
    repos = {}
    for r in data.get("repositories") or []:
        name, path = str(r.get("name") or ""), str(r.get("path") or "")
        if not name or not path or name in repos:
            errors.append("[map] a repository needs a name of its own and a path")
            continue
        repos[name] = path
        if not has_commit(os.path.join(root, path), str(r.get("commit") or "")):
            errors.append("[map] the repository %s records no commit it holds; write the commit you read" % name)
    if not repos:
        errors.append("[map] it names no repository")
    caps, names = data.get("capabilities") or [], set()
    if not caps:
        errors.append("[map] it names no capability")

    def source(where, said, kinds=KINDS):
        m = SOURCE.fullmatch(str(said or "").strip())
        if not m or m[1] not in kinds:
            errors.append("[map] %s: \"%s\" is no source of the kind %s" % (where, said, " or ".join(kinds)))
            return
        found = locate(m[1], m[2], repos, product, root)
        if "problem" in found:
            errors.append("[map] %s: %s" % (where, found["problem"]))

    for c in caps:
        cid = str(c.get("id") or "")
        if not re.fullmatch(r"C\d+", cid) or cid in {x.get("id") for x in caps if x is not c}:
            errors.append("[map] each capability has an id of its own, C1, C2 ...: %r" % cid)
        name = str(c.get("name") or "").strip().lower()
        if not name or name in names:
            errors.append("[map] %s: one capability is one entry, with a name; it may cite several services" % cid)
        names.add(name)
        if not c.get("reached_by"):
            errors.append("[map] %s says nothing a user or another system reaches it by" % cid)
        for e in c.get("reached_by") or []:
            if e.get("kind") not in REACH:
                errors.append("[map] %s: \"%s\" is no way in from outside (%s); a call between services is evidence, under through"
                              % (cid, e.get("kind"), ", ".join(REACH)))
            source(cid, e.get("source"), ("code",))
        for e in c.get("through") or []:
            source(cid, e.get("source"), ("code",))
        for t in c.get("tests") or []:
            source(cid, t, ("test",))
        for d in c.get("documents") or []:
            source(cid, d, ("document",))
    for d in data.get("documents") or []:
        source("documents", d, ("document",))
    if errors:
        return {"ok": False, "errors": errors, "warnings": []}
    full = os.path.join(root, work_of(issue_dir, root), "map", "map.md")
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(map_in_full(data))
    return {"ok": True, "errors": [], "warnings": [], "map": os.path.relpath(full, root)}


def map_in_full(data):
    out = ["# The map: what a user or another system can reach today", "",
           "Read at: " + ", ".join("%s %s" % (r["name"], r["commit"][:12]) for r in data["repositories"]), ""]
    for c in data["capabilities"]:
        out += ["## %s %s" % (c["id"], c["name"]), "", "For: %s. Tests that reach it: %d." % (c.get("for") or "not said", len(c.get("tests") or [])), ""]
        out += ["- Reached by (%s): %s. %s" % (e["kind"], e.get("what", ""), e["source"]) for e in c["reached_by"]]
        out += ["- Through: %s. %s" % (e.get("what", ""), e["source"]) for e in c.get("through") or []]
        out += ["- Test: %s" % t for t in c.get("tests") or []] + ["- Document: %s" % d for d in c.get("documents") or []] + [""]
    if data.get("left_out"):
        out += ["## Left out", ""] + ["- %s: %s" % (x.get("what"), x.get("why")) for x in data["left_out"]] + [""]
    return "\n".join(out)


def repos_of(data):
    return sorted({m[2].split(":")[0] for c in data["capabilities"] for e in c["reached_by"] + (c.get("through") or [])
                   for m in [SOURCE.fullmatch(e["source"])] if m})


def map_page(run, data, state):
    """The page on which the person approves the map (S22): every capability in their words, with no file name."""
    work = os.path.relpath(os.path.join(run.root, run.work, "map"), run.root)
    caps = data["capabilities"]
    rows = []
    for c in caps:
        places_ = sorted({SOURCE.fullmatch(e["source"])[2].split(":")[0] for e in c["reached_by"] + (c.get("through") or [])})
        rows.append("- **%s %s**, for %s: reached in %d way%s, through %s; %d test%s reach it%s." % (
            c["id"], c["name"], c.get("for") or "not said", len(c["reached_by"]), "" if len(c["reached_by"]) == 1 else "s",
            " and ".join(places_), len(c.get("tests") or []), "" if len(c.get("tests") or []) == 1 else "s",
            ", and a document speaks of it" if c.get("documents") else ""))
    said = state.get("said")
    head = ["# Approve: the map of what the product does today", "", "## What you approve",
            "These %d capabilities are what a user or another system can reach today, read from %s. Each is written up next, "
            "one at a time, with its own short page. To leave one out, type for example \"yes, leave out %s\". When the map is "
            "wrong, say what is wrong." % (len(caps), " and ".join(repos_of(data)), caps[-1]["id"]), ""]
    tail = ["", "## What changed since last time", "You said: \"%s\". The map was drawn again." % said if said else "First time.",
            "", "## Assumptions that matter most", "None: the map says only what the code shows.", "", "## Open questions", "None.", "",
            "## Full files", "- [the whole map, with the file and line of each entry](%s/map.md)" % work]
    left = ["", "Left out: " + "; ".join("%s (%s)" % (x.get("what"), x.get("why")) for x in data.get("left_out") or [])] if data.get("left_out") else []
    shown = list(rows)
    while True:
        more = ["- And %d more, in the whole map." % (len(rows) - len(shown))] if len(shown) < len(rows) else []
        text = "\n".join(head + shown + more + left + tail) + "\n"
        if len(stop_page.LINK.sub(r"\1", text).split()) <= 560 or len(shown) <= 1:
            return text
        shown.pop()


# --- one capability ----------------------------------------------------------------------------------

def index_of(product):
    import yaml
    try:
        with open(os.path.join(product, "_index.yaml"), encoding="utf-8") as fh:
            return yaml.safe_load(fh) or {}
    except (OSError, ValueError):
        return {}


def capability_parts(product, cid):
    """The capability pages and feature pages the index ties to the map's capability `cid` (`map: C1`)."""
    idx = index_of(product)
    caps = [c for c in idx.get("capabilities") or [] if isinstance(c, dict) and str(c.get("map")) == cid]
    ids = {c.get("id") for c in caps}
    feats = [f for f in idx.get("features") or [] if isinstance(f, dict) and f.get("capability") in ids]
    return caps, feats


def open_ids(product):
    return list(stop_page.open_questions(os.path.join(product, "QUESTIONS.md")))


def capability_page(run, state, cid, entry):
    product = places.path("product", run.root)
    caps, feats = capability_parts(os.path.join(run.root, product), cid)
    texts = {}
    for p in caps + feats:
        try:
            with open(os.path.join(run.root, product, p["page"]), encoding="utf-8") as fh:
                texts[p["page"]] = fh.read()
        except (OSError, KeyError, TypeError):
            pass
    crit = [c for t in texts.values() for c, is_crit in claims(t) if is_crit]
    proven = [c for c in crit if re.search(r"(?i)\bproven by \[\d+\]", c)]
    joined = "\n".join(texts.values())
    waits = open_ids(os.path.join(run.root, product))  # this pass's questions first; one left open before is asked again
    asked = [q for q in waits if q not in state["caps"][cid]["before"]] + [q for q in waits if q in state["caps"][cid]["before"]]
    count = lambda n, what: "%d %s%s" % (n, what, "" if n == 1 else "s")  # noqa: E731
    lines = ["# Approve: %s %s, as the product does it today" % (cid, entry["name"]), "", "## What you approve",
             "What %s does today, written as %s and %s. %s of the %s are proven by a test today; the others say they are not, "
             "which is a note and nothing you owe. %s, and %s of the code that looks wrong, written as it behaves." % (
                 entry["name"], count(len(caps), "capability page"), count(len(feats), "feature"), len(proven),
                 count(len(crit), "acceptance criterion").replace("criterions", "criteria"),
                 count(len(set(re.findall(r"\[\d+\]", joined))), "cited line"), count(len(set(re.findall(r"\bD\d+\b", joined))), "suspected defect")),
             "A plain yes settles each question below as proposed. To answer one otherwise, type for example \"%s: ..., the rest yes\"."
             % (asked[0] if asked else "Q1"), "", "## What changed since last time",
             "The map was approved. %s" % ("Done before this one: %s." % ", ".join(state["done"]) if state["done"] else "This is the first capability."),
             "", "## Assumptions that matter most", "None new." if not re.search(r"\(A\d+\)|\bA\d+\b", joined) else
             "The pages lean on %s; each is one line in the assumptions file." % ", ".join(sorted(set(re.findall(r"\bA\d+\b", joined)), key=lambda a: int(a[1:]))),
             "", "## Open questions"]
    blocks = [b for q, b in handoff.written_questions(run) if q in asked]
    tail = ["", "## Full files"] + ["- [%s](%s)" % (p.get("id"), os.path.join(product, p["page"])) for p in caps + feats if p.get("page") in texts] + [
        "- [every question in full](%s/QUESTIONS.md)" % product]
    shown = list(blocks)
    while True:
        also = [q for q in asked if q not in {re.match(r"### (Q\d+)", b)[1] for b in shown}]
        part = "\n\n".join(shown + (["Also open, each with its proposed answer in the file: " + ", ".join(also)] if also else [])) or "None."
        text = "\n".join(lines + [part] + tail) + "\n"
        if len(stop_page.LINK.sub(r"\1", text).split()) <= 600 or not shown:
            return text, asked
        shown.pop()


# --- the state of a run, and what comes next ----------------------------------------------------------

def state_file(run):
    return os.path.join(run.root, run.work, "map", "state.json")


def load(run):
    state = read_json(state_file(run))
    if not state or state.get("started") != run.data.get("started"):  # an earlier run's map says nothing about this one
        for old in [os.path.join(run.root, run.work, "map")] + [os.path.join(run.root, run.work, d) for d in os.listdir(os.path.join(run.root, run.work))
                                                                 if d.startswith("cap-")] if os.path.isdir(os.path.join(run.root, run.work)) else []:
            shutil.rmtree(old, ignore_errors=True)
        state = {"mode": MODE, "started": run.data.get("started"), "stage": "map", "approved": None, "said": None, "left": [],
                 "order": [], "current": None, "caps": {}, "done": []}
        write_json(state_file(run), state)
    return state


def stage(issue_dir, root="."):
    """The stage of a from-code run of this issue, or None when the run is not from code."""
    state = read_json(os.path.join(root, work_of(issue_dir, root), "map", "state.json"))
    return state.get("stage") if isinstance(state, dict) and state.get("mode") == MODE else None


def lead_form(run):
    st = handoff.read(run)
    return st, handoff.last_form(st)


def begin_pass(run, job, say, more=()):
    """A new pass of the product manager: its one round of fixes for the check counts again (S21)."""
    st = handoff.read(run)
    st["tries"] = 0
    handoff.save(run, st)
    return handoff.start(run, job, say, list(more), st)


def map_job(run, said=None, check=None):
    w = run.work
    say = ["Map what the product does today, before any page of the model is written. Read the code, the tests and the documents that "
           "what the person gave (in `%s/input`) names, as the from-code mode of your skill says, and write the map to `%s/map/map.json`. "
           "Find what a user or another system can reach, by the kind of project this is, and follow each through the calls and events "
           "behind it, across every service and every repository named. One capability that spans several services is one entry that "
           "cites each; a call between services is evidence, never a capability. Count the tests that reach each one." % (w, w), "",
           "What you need to know covers at least:", ""] + ["- " + c for c in MAP_COVER] + ["",
           "Write what you leave out (`left_out`) in the person's words, what it is for and why it is left out: no file name there, "
           "since the person's page shows it; the files go in the entries' sources.", "",
           "Write no page of the model. When the check passes, hand in `done` with `says`, `product` (the product, in a few words) and "
           "`approve` (one sentence: the map of what it does today): the person approves the map next."]
    more = []
    if said:
        more.append(("what the person said about the map", handoff.hand_over(run, handoff.read(run), {"said": said}, "the person")))
        say = ["The person did not approve the map: the file named below holds what they said, and it goes before everything else. "
               "Correct the map as they say, and nothing else."] + [""] + say
    if check:
        more.append(("why the map's page could not be shown", handoff.hand_over(run, handoff.read(run), {"page_check": check}, "the page check")))
        say = ["The map's page could not be shown to the person: the page check refused it, for the reason in the file named below. "
               "Correct the map so its page passes, and nothing else."] + [""] + say
    return begin_pass(run, "map", "\n".join(say), more)


def capability_job(run, data, cid):
    entry = next(c for c in data["capabilities"] if c["id"] == cid)
    say = ["Write the product model of one capability of the approved map, and only that one: %s %s. Its entry in the map:" % (cid, entry["name"]), "",
           "```json", json.dumps(entry, ensure_ascii=False), "```", "",
           "Write as the from-code mode of your skill says: its intents, its capability page with its Actions table and `map: %s` in "
           "its entry of the index, its features, what DATA.md needs for it, and its lines of README, ASSUMPTIONS.md and QUESTIONS.md. "
           "Every claim cites its sources by kind; each page records the commit of each repository it cites. Where code and a document "
           "disagree, or a line looks wrong, or nothing makes it clear, do as the skill says, and never guess." % cid, "",
           "What you need to know covers at least:", ""] + ["- " + c for c in PAGE_COVER] + ["",
           "Every point the person must settle about this capability goes in QUESTIONS.md, each with the answer you propose: they are asked "
           "once, on this capability's own page. Hand in `done` with `decisions`, `notes`, and `product`, `approve` and `assumptions` "
           "for the last page, written for the whole model as it stands."]
    return begin_pass(run, "capability", "\n".join(say), [("the approved map", map_file(run.dir, run.root))])


def fix_job(run, cid, answers, said):
    path = handoff.hand_over(run, handoff.read(run), {"capability": cid, "answers": answers, "said": said}, "the person")
    say = ("The person answered the page of %s: `%s` holds what they decided, and it goes before everything else you know. Each answered "
           "question is settled in QUESTIONS.md already. Apply each answer, and what they said, to every page it touches, and change "
           "nothing else. Hand in `done` with only what this round adds." % (cid, path))
    return begin_pass(run, handoff.FIX, say, [("what the person decided", path)])


def ask(run, folder, text, questions=()):
    draft = os.path.join(run.work, folder, "stop-draft.md")
    os.makedirs(os.path.join(run.root, os.path.dirname(draft)), exist_ok=True)
    with open(os.path.join(run.root, draft), "w", encoding="utf-8") as fh:
        fh.write(text)
    kept = stop_page.keep(COMMAND, run.dir, draft, questions=list(questions) or [places.path("product", run.root) + "/QUESTIONS.md"],
                          root=run.root, beside=folder)
    if not kept["ok"]:
        raise Wrong("the page is not right: %s" % "; ".join(kept["errors"]))
    return waiting(run, folder)


def waiting(run, folder):
    path = os.path.join(run.work, folder, "stop.md")
    with open(os.path.join(run.root, path), encoding="utf-8") as fh:
        return {"ok": True, "next": "ask", "page": path, "show": fh.read()}


def next_step(run):
    state = load(run)
    st, form = lead_form(run)
    if form is not None:
        if not form.get("used"):
            out = handoff.next_step(run, form["role"])
            if out.get("next") != "go-on":
                return out
        elif (form.get("next") or {}).get("next") != "go-on":
            return form["next"]
    if state["stage"] == "map":
        if form is None:
            return map_job(run)
        data = read_json(os.path.join(run.root, map_file(run.dir, run.root)))
        if not data:
            raise Wrong("the product manager handed in no map; start it again with the same line")
        if os.path.isfile(os.path.join(run.root, run.work, "map", "stop.md")) and not os.path.isfile(os.path.join(run.root, run.work, "map", "answer.json")):
            if stop_page.standing(os.path.join(run.root, run.work, "map"))[0] is None:
                return waiting(run, "map")
        try:
            return ask(run, "map", map_page(run, data, state), [places.path("product", run.root) + "/QUESTIONS.md"])
        except Wrong as wrong:
            if state.get("map_page_fixed"):
                raise
            state["map_page_fixed"] = True  # once: a map whose page the check refuses goes back to the product manager (S21)
            write_json(state_file(run), state)
            return map_job(run, check=str(wrong))
    data = read_json(os.path.join(run.root, map_file(run.dir, run.root)))
    cur = state["current"]
    if cur:
        c = state["caps"][cur]
        if len(st["forms"]) <= c["forms"]:
            raise Wrong("the product manager of %s handed nothing in yet; start it again with the same line" % cur)
        if c["state"] == "writing":
            text, asked = capability_page(run, state, cur, next(x for x in data["capabilities"] if x["id"] == cur))
            c.update(state="asking", asked=asked)
            write_json(state_file(run), state)
            return ask(run, "cap-" + cur, text)
        if c["state"] == "asking":
            return waiting(run, "cap-" + cur)
        state["done"].append(cur)  # fixing: the correction was handed in and holds its check
        c["state"], state["current"] = "done", None
        write_json(state_file(run), state)
    todo = [x for x in state["order"] if x not in state["done"]]
    if not todo:
        state["stage"] = "written"
        write_json(state_file(run), state)
        return {"ok": True, "next": "go-on", "plain": "Every capability of the map is written: %s." % ", ".join(state["done"])}
    cur = state["current"] = todo[0]
    state["caps"][cur] = {"state": "writing", "forms": len(st["forms"]), "before": open_ids(os.path.join(run.root, places.path("product", run.root)))}
    write_json(state_file(run), state)
    return capability_job(run, data, cur)


def record(run, folder, words):
    problem, text = stop_page.standing(os.path.join(run.root, run.work, folder))
    if problem:
        raise Wrong("no answer was recorded: %s. Show the page and ask again." % problem)
    at = time.time()
    who = approvals.who(run.root)
    entry = {"words": words, "at": at, "on": run_check.stamp(at)[:19] + "Z", "by": who, "page": stop_page.digest(text)}
    write_json(os.path.join(run.root, run.work, folder, "answer.json"), entry)
    approvals.add(os.path.join(run.root, run.dir), {"at": entry["on"], "command": COMMAND, "words": words,
                                                    "by": "%s, for %s" % (who, "the map" if folder == "map" else "capability " + folder[4:])})


def settle(run, ids, changes):
    """Each question asked on the page, settled: as proposed, or as the person answered it. One with no proposal and no answer stays open."""
    import set_stage
    product = os.path.join(run.root, places.path("product", run.root))
    return set_stage.settle(product, datetime.date.today().isoformat(), only=set(ids), answers=changes)


def answer(run, words, changes=None, leave=(), said=None):
    if not run_check.words_of(words) or run_check.words_of(words) in run_check.DECIDES_NOTHING:
        raise Wrong("that reply decides nothing; ask again with what each choice changes")
    state, changes = load(run), changes or {}
    if state["stage"] == "map":
        record(run, "map", words)
        if said or changes:
            state["said"] = said or "; ".join("%s: %s" % kv for kv in changes.items())
            write_json(state_file(run), state)
            for name in ("stop.md", "stop.json", "answer.json"):
                os.path.exists(os.path.join(run.root, run.work, "map", name)) and os.rename(
                    os.path.join(run.root, run.work, "map", name), os.path.join(run.root, run.work, "map", "earlier-" + name))
            return map_job(run, state["said"])
        data = read_json(os.path.join(run.root, map_file(run.dir, run.root)))
        known = [c["id"] for c in data["capabilities"]]
        unknown = [c for c in leave if c not in known]
        if unknown:
            raise Wrong("the map has no %s" % ", ".join(unknown))
        state.update(stage="capabilities", approved=words, left=list(leave), order=[c for c in known if c not in leave])
        write_json(state_file(run), state)
        return next_step(run)
    cur = state.get("current")
    if not cur or state["caps"][cur]["state"] != "asking":
        raise Wrong("no page waits for an answer; run from_code.py next")
    unknown = [q for q in changes if q not in state["caps"][cur]["asked"]]
    if unknown:
        raise Wrong("the page of %s has no %s" % (cur, ", ".join(unknown)))
    record(run, "cap-" + cur, words)
    settled = settle(run, state["caps"][cur]["asked"], changes)
    if changes or said:
        state["caps"][cur].update(state="fixing", forms=len(handoff.read(run)["forms"]))
        write_json(state_file(run), state)
        return dict(fix_job(run, cur, [{"q": q, "answer": a} for q, a in changes.items()], said), settled=settled)
    state["caps"][cur]["state"] = "settled"
    write_json(state_file(run), state)
    return dict(next_step(run), settled=settled)


# --- what the reviewer reads, and what drifted ----------------------------------------------------------

def cited(product, root="."):
    """(page, n, kind, where, located, commit) of every source a page of the model cites by kind."""
    idx = index_of(product)
    repos, _ = repositories(idx, root)
    for dirpath, dirs, files in os.walk(product):
        dirs[:] = sorted(d for d in dirs if not (d == "sources" and dirpath == product))
        for name in sorted(f for f in files if f.endswith(".md")):
            rel = os.path.relpath(os.path.join(dirpath, name), product)
            with open(os.path.join(dirpath, name), encoding="utf-8") as fh:
                marks, commits = page_sources(fh.read())
            for n, (kind, where) in sorted(marks.items(), key=lambda kv: int(kv[0])):
                found = locate(kind, where, repos, product, root)
                yield rel, n, kind, where, found, commits.get(found.get("repo")), repos


def at_commit(repo_path, commit, path):
    text = git(repo_path, "show", "%s:%s" % (commit, path)) if commit else None
    return text.splitlines() if text is not None else None


def write_lines(issue_dir, root="."):
    product = os.path.join(root, places.path("product", root))
    out = ["# The lines the pages of the model cite", "",
           "Each source as it read at the commit its page was checked against, else as it reads now. Check that each claim says what its "
           "lines say. These are quotations, read only.", ""]
    page = None
    for rel, n, kind, where, found, commit, repos in cited(product, root):
        if "file" not in found:
            continue
        if rel != page:
            out += ["## %s" % rel, ""]
            page = rel
        lines = at_commit(os.path.join(root, repos[found["repo"]]), commit, found["path"]) if found.get("repo") else None
        lines = lines or lines_of(found["file"]) or []
        out += ["### [%s] %s: %s%s" % (n, kind, where, " (at %s)" % commit[:12] if commit and found.get("repo") else ""), "", "```"]
        out += ["%d: %s" % (i, lines[i - 1]) for i in range(found["start"], min(found["end"], len(lines)) + 1)] + ["```", ""]
    path = os.path.join(root, work_of(issue_dir, root), "cited-lines.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    return {"ok": True, "lines": os.path.relpath(path, root)}


def drift(product, root="."):
    """The pages whose cited lines changed since the commit each records (S27)."""
    out = []
    for rel, n, kind, where, found, commit, repos in cited(product, root):
        if kind == "person" or not found.get("repo"):
            continue
        if "problem" in found:
            out.append({"page": rel, "source": "[%s] %s: %s" % (n, kind, where), "why": found["problem"]})
            continue
        then = at_commit(os.path.join(root, repos[found["repo"]]), commit, found["path"])
        now = lines_of(found["file"]) or []
        if then is None:
            out.append({"page": rel, "source": "[%s] %s: %s" % (n, kind, where), "why": "the page records no commit that holds the file"})
        elif then[found["start"] - 1:found["end"]] != now[found["start"] - 1:found["end"]]:
            out.append({"page": rel, "source": "[%s] %s: %s" % (n, kind, where), "why": "the lines changed since %s" % commit[:12]})
    return {"ok": not out, "drifted": out, "pages": sorted({d["page"] for d in out})}


def main(argv=None):
    p = argparse.ArgumentParser(description="/specify-product --from-code: what comes next, the pages a person answers, and the cited lines.")
    p.add_argument("do", choices=("next", "answer", "lines", "drift"))
    p.add_argument("--issue-dir")
    p.add_argument("--answer")
    p.add_argument("--change", action="append", default=[], help="Q4=what the person answered instead")
    p.add_argument("--leave", action="append", default=[], help="a capability of the map the person leaves out")
    p.add_argument("--say", help="what the person says is wrong")
    p.add_argument("--product")
    p.add_argument("--manifest")
    a = p.parse_args(argv)
    if a.do == "drift":
        out = drift(a.product or places.path("product"))
        print(json.dumps(out, ensure_ascii=False))
        return 0 if out["ok"] else 1
    if not a.issue_dir:
        p.error("--issue-dir is needed")
    if a.do == "lines":
        print(json.dumps(write_lines(a.issue_dir)))
        return 0
    run = run_check.Run(COMMAND, a.issue_dir, manifest=a.manifest)
    try:
        if a.do == "next":
            out = next_step(run)
        else:
            out = answer(run, a.answer, dict(c.split("=", 1) for c in a.change if "=" in c), a.leave, a.say)
    except (Wrong, handoff.Wrong) as exc:
        out = {"ok": False, "plain": str(exc)}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
