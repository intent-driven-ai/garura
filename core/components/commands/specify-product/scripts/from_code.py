#!/usr/bin/env python3
"""/specify-product --from-code: the product model of a product that exists, built from its code, its tests and its documents
(#1129). The command holds the workflow; this script says what comes next, makes the pages a person answers, and records
the answers. The product manager does the work, one job at a time: first the map, then one job for each capability.

Usage (from the project's root; <I> is the issue's folder, <W> its working folder <I>/context/specify-product):
    python3 from_code.py next   --issue-dir <I>
    python3 from_code.py answer --issue-dir <I> --answer "<their words>" [--change Q4="<their answer>" ...]
                                [--recommend R1=approve --recommend R2="reject, <why>" ...] [--leave C3 ...] [--say "<what is wrong>"]
                                [--feature F1=yes --feature F3="no, <why>" --feature F2="<their answer>" ...] [--rest yes]
    python3 from_code.py lines  --issue-dir <I>
    python3 from_code.py drift  [--product <product>]

next    what comes after handoff.py said go-on. It runs handoff.py next itself when the last agent's work was not looked
        at yet. In order:
          - no map yet: start the product manager on the map (job `map`);
          - a map that passes its check and waits for the person: `ask`, with its page <W>/map/stop.md (S22);
          - each capability of the approved map in turn: start a new product manager on it (job `capability`), then
            `ask`, with the capability's page <W>/cap-<id>/stop.md (S23), which asks the capability's own questions. After
            a correction, a new one puts it right and the page is asked again; the brief carries what the person answered
            on the map and on each earlier page (kept in state.json), as decisions for the whole model. A question of the
            page whose 'Rests on' cites only an earlier answer is refused before the page is shown and goes back to a new
            product manager once; a second time, the run stops;
          - once the person answered the page of every capability, the features, capability by capability in the map's
            order, each by name, on pages of their own (features.py, <W>/features-<id>-<n>/stop.md), each question about
            a feature under its label (S32). A capability answered before, whose features were never put to the person,
            gets its pages here too; a page of features shown in an earlier run in the middle of the capabilities is put
            again here, on a new page;
          - every capability written and every feature put to the person: `go-on`.
        An agent that handed in `done` is never woken: each pass starts a new one (ADR 079). The check's one round of
        fixes counts again for each pass.
answer  the person's words at the page that waits. On the map a plain yes approves it; --leave leaves a capability out.
        On a capability's page a yes confirms that capability's page and none of its features (S32), with each business
        intent whose live capabilities are then all confirmed (S5), settles its questions as
        proposed and leaves each recommendation undecided, never approved. --change answers a question otherwise; --say
        says what is wrong, and then nothing is confirmed, no question is settled but those --change answers, and the
        page is asked again once put right. --recommend
        approves or rejects a recommendation of the capability: a rejected one is kept in RECOMMENDATIONS.md with its date
        and why, so it is not recommended again, and gets no page. --change, --say and an approved recommendation start a
        new product manager to put it right (an approved one becomes a feature with stage proposed, put to the person on
        the feature page); the map is shown again after --say. On a page of features, --feature F1=yes, --feature
        F3="no, <why>", --feature F2="<their answer>" and --rest yes, as features.py says. Every answer goes into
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
the repository (else a path from the project's root, or a file that <product>/sources/ or an issue's context/sources/ keeps), or as `<repository>:<commit>:<path>:<line>`
for a document since taken out, `history: <repository>:<commit>:<path>:<line>` for lines as they read at an earlier commit (a
feature that was built and dropped), and `person: Q<n>`.

<product>/RECOMMENDATIONS.md holds what a document lists and the code does not do today: never a page of the model until
the person approves it on its capability's page (S25). One line each, under `## Open`, `## Approved` or `## Rejected`:

    - R1 (C1): a shopper can ask for a refund within 14 days. Found only in a document: document: shop:docs/ordering.md:5
    - R2 (C1): an order can be paid with a gift card. Built and dropped: document: shop:docs/ordering.md:6; history: shop:<commit>:orders/gift_cards.py:1-4

An answer adds "Approved <date>." or "Rejected <date>: <why>." and moves the line. An approved one becomes a feature with stage
proposed, `recommended: R1` in its entry of the index and "Recommended: R1, from a document" on its page.

Python 3 with PyYAML.
"""
import argparse
import datetime
import glob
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
import where  # noqa: E402
import depth as depths  # noqa: E402
import features  # noqa: E402  (it imports this module too; each uses the other only inside its functions)

COMMAND = "specify-product"
MODE = "from-code"
REACH = ("screen", "route", "interface", "event", "job", "command", "function", "pipeline")
KINDS = ("code", "test", "document", "history", "person")
SOURCE = re.compile(r"\b(code|test|document|history|person):\s*((?:[^\s:,;()\[\]]+:)+\d+(?:-\d+)?|Q\d+)(?![\w-])")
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


literal = stop_page.literal  # an agent's or a person's words, as a page shows them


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


def given_folders(root="."):
    """The folders in which the issues of this project keep what people gave, word for word."""
    return sorted(glob.glob(os.path.join(root, places.path("issues", root), "*", places.in_issue("given", root))))


def locate(kind, where, repos, product, root="."):
    """{"repo", "path", "file", "start", "end"} of one source, or {"problem"}. `repos` is {name: path}."""
    if kind == "person":
        return {"person": where} if re.fullmatch(r"Q\d+|[\w.-]+\.[A-Za-z]{1,5}:\d+(?:-\d+)?", where) else {
            "problem": "person: %s is neither a question (Q3) nor a line of what the person gave" % where}
    if kind == "history" or (kind == "document" and re.fullmatch(r"[\w.-]+:[0-9a-f]{7,40}:.+:\d+(?:-\d+)?", where)
                             and where.partition(":")[0] in repos):
        return located_then(where, repos, root, kind)  # a document taken out is cited as it read at a commit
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
            full = next((f for f in [os.path.join(d, path) for d in [os.path.join(product, "sources")] + given_folders(root)] if os.path.isfile(f)), full)
    lines = lines_of(full)
    if lines is None:
        return {"problem": "%s: %s is not there" % (kind, where)}
    if start < 1 or end < start or end > len(lines):
        return {"problem": "%s: %s cites line %d, and the file has %d lines" % (kind, where, end, len(lines))}
    return {"repo": repo, "path": path, "file": full, "start": start, "end": end}


def located_then(where, repos, root=".", kind="history"):
    """A `history:` source, or a document taken out: lines as they read at an earlier commit of a repository of the index."""
    m = re.fullmatch(r"([\w.-]+):([0-9a-f]{7,40}):(.+?):(\d+)(?:-(\d+))?", where)
    if not m or m[1] not in repos:
        return {"problem": "%s: %s is not <repository>:<commit>:<path>:<line> of a repository of the index" % (kind, where)}
    repo, sha, path, start, end = m[1], m[2], m[3], int(m[4]), int(m[5] or m[4])
    text = git(os.path.join(root, repos[repo]), "show", "%s:%s" % (sha, path))
    if text is None:
        return {"problem": "%s: %s: the commit %s of %s holds no %s" % (kind, where, sha, repo, path)}
    lines = text.splitlines()
    if start < 1 or end < start or end > len(lines):
        return {"problem": "%s: %s cites line %d, and the file had %d lines then" % (kind, where, end, len(lines))}
    return {"repo": repo, "path": path, "file": None, "start": start, "end": end, "commit": sha, "lines": lines}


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
        m = re.match(r"\s*[-*]\s+\[(\d+)\]\s+(code|test|document|history|person):\s*(\S+)", line)
        if m:
            marks[m[1]] = (m[2], m[3].rstrip(".,;"))
        c = re.match(r"\s*[-*]\s+\**Checked against:?\**:?\s*(.*)$", line, re.I)
        if c:
            for name, sha in re.findall(r"([\w.-]+)\s*(?:@|\s)\s*([0-9a-f]{7,40})\b", c[1]):
                commits[name] = sha
    return marks, commits


def without_sources(text):
    """The text with its source lines and every `<kind>: <where>` taken out: what a person reads as the product's words."""
    keep = [ln for ln in text.splitlines() if not re.match(r"\s*[-*]\s+(\[\d+\]\s+(code|test|document|history|person):|\**Checked against)", ln, re.I)]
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
    if not re.search(r"(?mi)^#+\s+Suspected defects", readme):
        errors.append("[readme] README.md has no 'Suspected defects' section; write None. when there is nothing")
    recommended = {str(f.get("page")): str(f.get("recommended") or "") for f in idx.get("features") or []
                   if isinstance(f, dict) and live_entry(f)}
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
        rec = recommended.get(rel)
        if rel in recommended and not rec and not {k for k, _ in marks.values()} & {"code", "test"}:
            errors.append("[built-from-document] %s cites no line of code or test, so nothing of it is built: what only a document "
                          "lists is a recommendation in RECOMMENDATIONS.md, never a page, until the person approves it" % rel)
        for line, criterion in claims(text):
            said = re.sub(r"(?i)\(?\bproven by \[\d+\]\)?", "", line)  # the note on a test is no source of the claim
            used = [marks[n] for n in marks_in(said) if n in marks]
            if not marks_in(said) and not TAGGED.search(said):
                errors.append("[claim] %s: \"%s\" cites no source; add the [n] of its line in Sources, or a tag" % (rel, line[:90]))
            kinds = {k for k, _ in used}
            if not rec and kinds and kinds <= {"document"} and not TAGGED.search(line):
                errors.append("[built-from-document] %s: \"%s\" rests on a document only, so it is not built: it is a "
                              "recommendation in RECOMMENDATIONS.md, never stated as built" % (rel, line[:90]))
            if re.search(r"(?i)suspected defect|\bD\d+\b", line) and not kinds & {"code", "test"}:
                errors.append("[defect] %s: \"%s\" names a suspected defect with no line of code or test: write it as the code behaves" % (rel, line[:90]))
            if criterion:
                proven = re.search(r"(?i)\bproven by \[(\d+)\]", line)
                if proven and marks.get(proven[1], ("",))[0] != "test":
                    errors.append("[proven] %s: \"%s\" says it is proven by [%s], which is no test" % (rel, line[:90], proven[1]))
                elif not proven and not re.search(r"(?i)not proven by a test", line):
                    warnings.append("[proven] %s: \"%s\" says neither 'proven by [n]' nor 'not proven by a test'; a note only" % (rel, line[:90]))
    check_readme(readme, texts, live_pages, errors)
    check_recommendations(texts, recommended, errors)
    return errors, warnings


def live_entry(entry):
    return str(entry.get("stage") or "").split()[:1] not in (["superseded"], ["dropped"])


REC = re.compile(r"[-*]\s+\**(R\d+)\**\s+\((C\d+)\):\s*(.+?)\.\s+(Found only in a document|Built and dropped):\s*(.+)$", re.I)
REC_PARTS = ("Open", "Approved", "Rejected")


def recommendations(text):
    """{"open"|"approved"|"rejected": [{"id", "cap", "what", "found", "line", "sources", "rejected"}]} of RECOMMENDATIONS.md,
    and the lines that are not in its shape."""
    out, wrong, part = {k.lower(): [] for k in REC_PARTS}, [], None
    for line in text.splitlines():
        if line.startswith("## "):
            part = line[3:].strip().lower()
            continue
        if part not in out or not re.match(r"\s*[-*]\s+", line):
            continue
        m = REC.match(line.strip())
        if not m:
            wrong.append(line.strip())
            continue
        no = re.search(r"Rejected (\d{4}-\d{2}-\d{2}):\s*(\S.*)$", m[5])
        out[part].append({"id": m[1], "cap": m[2], "what": m[3], "found": m[4].lower(), "line": line.strip(),
                          "sources": SOURCE.findall(m[5]), "rejected": no and (no[1], no[2])})
    return out, wrong


def check_recommendations(texts, recommended, errors):
    """What only a document lists is a recommendation the person approves or rejects, never a page until approved (S25)."""
    if "RECOMMENDATIONS.md" not in texts:
        errors.append("[recommend] RECOMMENDATIONS.md is missing: what a document lists and the code does not do goes there, "
                      "under Open, Approved and Rejected; None. when there is nothing")
        return
    text = texts["RECOMMENDATIONS.md"]
    for part in REC_PARTS:
        if not re.search(r"(?m)^##\s+%s\s*$" % part, text):
            errors.append("[recommend] RECOMMENDATIONS.md has no '## %s' part; write None. when there is nothing" % part)
    recs, wrong = recommendations(text)
    for line in wrong:
        errors.append("[recommend] RECOMMENDATIONS.md: \"%s\" is not '- R<n> (C<n>): <what>. Found only in a document: <sources>' "
                      "or '... Built and dropped: <sources>'" % line[:90])
    every = [r for rs in recs.values() for r in rs]
    for rid in sorted({r["id"] for r in every if [x["id"] for x in every].count(r["id"]) > 1}):
        errors.append("[recommend] %s is in RECOMMENDATIONS.md more than once" % rid)
    for r in every:
        kinds = {k for k, _ in r["sources"]}
        if "document" not in kinds:
            errors.append("[recommend] %s cites no line of a document: a recommendation rests on what a document lists" % r["id"])
        if r["found"].startswith("found only") and kinds & {"code", "test", "history"}:
            errors.append("[recommend] %s says it is found only in a document and cites code: when the code shows it was built "
                          "and dropped, say 'Built and dropped'; when it is built today, it is a feature of the code" % r["id"])
        if r["found"].startswith("built") and not kinds & {"code", "test", "history"}:
            errors.append("[recommend] %s says it was built and dropped and cites no code, test or history line that shows it" % r["id"])
    for r in recs["rejected"]:
        if not r["rejected"]:
            errors.append("[recommend] %s is rejected and does not say 'Rejected <date>: <why>'" % r["id"])
    gone = {w for r in recs["rejected"] for k, w in r["sources"] if k == "document"}
    for r in recs["open"]:
        again = [w for k, w in r["sources"] if k == "document" and w in gone]
        if again:
            errors.append("[recommend] %s recommends again what the person rejected (document: %s)" % (r["id"], again[0]))
    approved = {r["id"] for r in recs["approved"]}
    for page, rid in sorted(recommended.items()):
        if not rid:
            continue
        if rid not in approved:
            errors.append("[recommend] %s is the page of %s, which the person has not approved: a recommendation gets a page only "
                          "on their yes" % (page, rid))
        if not re.search(r"(?mi)^.*\bRecommended:\s*%s\b" % re.escape(rid), texts.get(page, "")):
            errors.append("[recommend] %s does not say 'Recommended: %s, from a document' under its title" % (page, rid))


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


def check_readme(readme, texts, live_pages, errors):
    """A suspected defect stays as the code behaves (S25)."""
    marks = page_sources(readme)[0]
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
    repos, clones = {}, where.clones(root)
    for r in data.get("repositories") or []:
        name, path = str(r.get("name") or ""), str(r.get("path") or "")
        if clones and os.path.normpath(clones.get(name) or "-") != os.path.normpath(path):
            errors.append("[map] %s at %s is no repository of the home's settings: they are %s" % (name, path, ", ".join("%s at %s" % c for c in clones.items())))
            continue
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
        rows.append(literal("- **%s %s**, for %s: %s. Through %s; %d test%s reach it%s." % (
            c["id"], c["name"], c.get("for") or "not said", "; ".join(e.get("what") or e["kind"] for e in c["reached_by"]),
            " and ".join(places_), len(c.get("tests") or []), "" if len(c.get("tests") or []) == 1 else "s",
            ", and a document speaks of it" if c.get("documents") else "")))
    said = state.get("said")
    head = ["# Approve: the map of what the product does today", "", "## What you approve",
            "What a user or another system can reach in %s today, one capability on each line below, each with what it does and "
            "how it is reached. Each is written up next, one at a time, with its own short page. To leave one out, type for "
            "example \"yes, leave out %s\". When the map is wrong, say what is wrong." % (" and ".join(repos_of(data)), caps[-1]["id"]), ""]
    tail = ["", "## What changed since last time", "You said: \"%s\". The map was drawn again." % literal(said) if said else "First time.",
            "", "## Assumptions that matter most", "None: the map says only what the code shows.", "", "## Open questions", "None.", "",
            "## Full files", "- [the whole map, with the file and line of each entry](%s/map.md)" % work]
    left = ["", literal("Left out: " + "; ".join("%s (%s)" % (x.get("what"), x.get("why")) for x in data.get("left_out") or []))] if data.get("left_out") else []
    return "\n".join(head + rows + left + tail) + "\n"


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


def plain(text):
    """`text` without the sources it cites in brackets, and without each sentence whose own words name a file: a file name is no
    word for a person, and the files are linked under Full files."""
    text = re.sub(r"\s*\([^()]*\)", lambda m: "" if stop_page.FILE_NAME.search(m[0]) else m[0], text)
    keep = [s for s in re.split(r"(?<=\.)\s+", text) if not stop_page.FILE_NAME.search(stop_page.A_TECHNOLOGY.sub("", s))]
    return " ".join(keep).strip()


META = re.compile(r"\**(?:Serves\b|(?:Stage|For|Out|Never|Recommended)\**:)")  # lines under a title that say no summary


def summary_of(text):
    """The page's own summary: the first paragraph of prose under its title, without the lines that say what it serves, its
    stage, who it is for, what is out, what it never does or what is recommended, without [n] marks and each sentence that
    names a file; "" when there is none. The page a person approves never names a business intent (S30)."""
    out = []
    for line in without_sources(text).splitlines()[1:]:
        if line.startswith(("#", "|")) or (out and not line.strip()):
            break
        if line.strip() and not META.match(line.strip()):
            out.append(line.strip())
    said = re.sub(r"\s*\[\d+\](?!\()", "", " ".join(out))
    return plain(re.sub(r"\s*\**Serves:?\**\s+[^.]*\.?", "", said).strip())


def name_of(texts, caps, entry):
    """The capability's name from its own page's title ("# Capability: <name>"), so a name the person corrected shows;
    the map's name only when no page of it is there."""
    names = []
    for c in caps:
        m = re.search(r"(?m)^#\s+(?:Capability\s*:\s*)?(.+)$", texts.get(c.get("page")) or "")
        if m and m[1].strip() not in names:
            names.append(m[1].strip())
    return "; ".join(names) or entry["name"]


def recommendations_of(product, cid):
    """The open recommendations of the map's capability `cid`."""
    text = lines_of(os.path.join(product, "RECOMMENDATIONS.md"))
    return [r for r in recommendations("\n".join(text or []))[0]["open"] if r["cap"] == cid]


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
    import features
    later = features.questions_of_features(os.path.join(run.root, product), [c.get("id") for c in caps])  # asked beside their feature
    waits = [q for q in open_ids(os.path.join(run.root, product)) if q not in later]  # this pass's questions first; one left open before is asked again
    asked = [q for q in waits if q not in state["caps"][cid]["before"]] + [q for q in waits if q in state["caps"][cid]["before"]]
    recs = recommendations_of(os.path.join(run.root, product), cid)
    summary = " ".join(s for s in (summary_of(texts[c["page"]]) for c in caps if c.get("page") in texts) if s) or plain(
        entry.get("does") or "") or "its page does not say yet what it does"
    reached = "; ".join(plain(e.get("what") or "") or e["kind"] for e in entry.get("reached_by") or [])
    defects = sorted(set(re.findall(r"\bD\d+\b", joined)), key=lambda d: int(d[1:]))
    example = (asked[0] if asked else "Q1") + ": ..."
    name = name_of(texts, caps, entry)
    said = handoff.changed_lines(handoff.read(run), cid)  # what the person said of this page with --say, in their words (S18)
    corrected = ["You corrected this page, in your words:"] + said if said else []
    lines = ["# Approve: %s %s, as the product does it today" % (cid, literal(name)), "", "## What you approve",
             literal("%s, for %s: %s%s Reached by: %s. Each feature page says how it behaves today, from its code and tests; what "
                     "looks wrong is written as it behaves%s." % (
                         name, entry.get("for") or "not said", summary, "" if summary.endswith(".") else ".",
                         reached, " and named a suspected defect (%s)" % ", ".join(defects) if defects else "")),
             "A plain yes confirms this capability's page as it stands, settles each question below as proposed and leaves each "
             "recommendation undecided. It confirms none of its features: once every capability is answered, each comes by name, on a page of its own. To "
             "answer a question otherwise, type for example \"%s, the rest yes\"%s." % (
                 example, "; to decide a recommendation, \"R1: approve\" or \"R1: reject, <why>\"" if recs else ""),
             "Note: %d of the %d acceptance criteria are proven by a test today; the others say they are not, which is a note "
             "and nothing you owe." % (len(proven), len(crit)) if crit else "Note: no acceptance criterion is proven by a test today.",
             "", "## What changed since last time",
             "The map was approved. %s" % ("Done before this one: %s." % ", ".join(state["done"]) if state["done"] else "This is the first capability."),
             ] + corrected + [
             "", "## Assumptions that matter most", "None new." if not re.search(r"\(A\d+\)|\bA\d+\b", joined) else
             "The pages lean on %s; each is one line in the assumptions file." % ", ".join(sorted(set(re.findall(r"\bA\d+\b", joined)), key=lambda a: int(a[1:]))),
             "", "## Recommendations, to approve or reject",
             ("What a document lists and the code does not do today. Approved, it becomes a feature, proposed; rejected, it is "
              "kept with your reason and not recommended again.\n" + "\n".join(
                  literal("- **%s**: %s. %s (%s)." % (r["id"], r["what"], r["found"].capitalize(), "; ".join("%s: %s" % kw for kw in r["sources"])))
                  for r in recs)) if recs else "None.",
             "", "## Open questions"]
    blocks = [b for q, b in handoff.written_questions(run) if q in asked]  # a feature's question is asked on its page (S32)
    tail = ["", "## Full files"] + ["- [%s](%s)" % (p.get("id"), os.path.join(product, p["page"])) for p in caps if p.get("page") in texts] + [
        "- [every question in full](%s/QUESTIONS.md)" % product] + (["- [every recommendation](%s/RECOMMENDATIONS.md)" % product] if recs else [])
    return "\n".join(lines + ["\n\n".join(blocks) or "None."] + tail) + "\n", asked, [r["id"] for r in recs]


# --- the state of a run, and what comes next ----------------------------------------------------------

def state_file(run):
    return os.path.join(run.root, run.work, "map", "state.json")


def load(run):
    state = read_json(state_file(run))
    if not state or state.get("started") != run.data.get("started"):  # an earlier run's map says nothing about this one
        for old in [os.path.join(run.root, run.work, "map")] + [os.path.join(run.root, run.work, d) for d in os.listdir(os.path.join(run.root, run.work))
                                                                 if d.startswith(("cap-", "features"))] if os.path.isdir(os.path.join(run.root, run.work)) else []:
            shutil.rmtree(old, ignore_errors=True)
        state = {"mode": MODE, "started": run.data.get("started"), "stage": "map", "approved": None, "said": None, "left": [],
                 "order": [], "current": None, "caps": {}, "done": [], "decisions": []}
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


THE_WAY = ("This is a job from code, and this brief says all of it. Do this one job, and hand in `done`. What the code does is written as it behaves, with its file "
           "and line. What only a document lists, or what was built and dropped, is a recommendation the person approves or rejects, never a page before their yes. "
           "Where code and a document disagree, that is a question, with today's code as its proposed answer. A question about a single feature "
           "names it on a line `- Feature: <its id>`, so that the person is asked it beside that feature. The command asks the person between the jobs, and a new "
           "product manager does the next one, from files. No `analysis.json` is written.")


def map_job(run, said=None, check=None):
    w = run.work
    say = [THE_WAY, "", "Map what the product does today, before any page of the model is written. Read the code, the tests and the documents that "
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


def capability_job(run, data, cid, state=None):
    entry = next(c for c in data["capabilities"] if c["id"] == cid)
    earlier = decisions_file(run, state)
    say = [THE_WAY, "", "Write the product model of one capability of the approved map, and only that one: %s %s. Its entry in the map:" % (cid, entry["name"]), "",
           "```json", json.dumps(entry, ensure_ascii=False), "```", "",
           "Write as the from-code mode of your skill says: its intents, its capability page with its Actions table and `map: %s` in "
           "its entry of the index, its features, what DATA.md needs for it, and its lines of README, ASSUMPTIONS.md and QUESTIONS.md. "
           "Every claim cites its sources by kind; each page records the commit of each repository it cites (`git rev-parse HEAD` in it). Where code and a document "
           "disagree, or a line looks wrong, or nothing makes it clear, do as the skill says, and never guess." % cid, "",
           "What you need to know covers at least:", ""] + ["- " + c for c in PAGE_COVER] + ["",
           "The pages say only what the code does today. What a document lists for this capability and the code does not do is "
           "no page: write it as a recommendation `R<n> (%s)` under Open in RECOMMENDATIONS.md, one line with what it is and the "
           "document line it rests on, marked \"Found only in a document\", or \"Built and dropped\" with the code, test or "
           "history line that shows it was built and taken out. Never recommend again what is under Rejected there." % cid,
           history_line(run), "",
           "Every point the person must settle about this capability goes in QUESTIONS.md, each with the answer you propose: they are asked "
           "once, on this capability's own page, with its recommendations. Hand in `done` with `decisions`, `notes`, and `product`, "
           "`approve` and `assumptions` for the last page, written for the whole model as it stands."]
    more = [("the approved map", map_file(run.dir, run.root))]
    if earlier:
        say[3:3] = ["", EARLIER]
        more.append(("what the person answered on earlier pages", earlier))
    return begin_pass(run, "capability", "\n".join(say), more)


EARLIER = ("The person's answers on the earlier pages (the map and each capability before this one) are in the file named below, "
           "under \"what the person answered on earlier pages\". Each is a decision for the whole model, not only for the page it "
           "was given on: apply each one to this capability wherever it touches it, cite it as `person: Q<n>`, and never ask a "
           "question that an earlier answer settles. A question whose only ground is an earlier answer is refused before its page "
           "is shown.")


def decisions_file(run, state):
    """The file a later brief carries: what the person answered on the map and on each capability's page so far, each a decision
    for the whole model (S23). state.json keeps them; None when nothing was answered yet."""
    if not state or not state.get("decisions"):
        return None
    return handoff.hand_over(run, handoff.read(run), {
        "earlier answers": [d["line"] for d in state["decisions"]],
        "how to use them": "Each is a decision for the whole model. Apply it wherever it touches the work, and never ask again what it settles."},
        "the person")


def settled_lines(product, ids):
    """{Q<n>: its one line under Settled in QUESTIONS.md} of the questions named."""
    text = "\n".join(lines_of(os.path.join(product, "QUESTIONS.md")) or [])
    out = {}
    for line in text.partition("\n## Settled")[2].splitlines():
        m = re.match(r"\s*[-*]\s+\**(Q\d+)\**\s*[\u2014\u2013:-]\s*(.+)$", line)
        if m and m[1] in ids:
            out[m[1]] = m[2].strip()
    return out


def keep_decisions(run, state, on, words, ids=(), leave=()):
    """Keep what the person answered on a page as decisions for every later capability (S23)."""
    product = os.path.join(run.root, places.path("product", run.root))
    found = settled_lines(product, set(ids))
    state.setdefault("decisions", [])
    if on == "map":
        state["decisions"].append({"on": "map", "q": None, "line": "On the map: \"%s\"%s." % (
            words, "; left out %s" % ", ".join(leave) if leave else "")})
    for q in ids:
        if q in found:
            state["decisions"].append({"on": on, "q": q, "line": "%s, on the page of %s: %s" % (q, on, found[q])})


def repeated(product, asked, earlier):
    """{Q<n>: [the earlier questions]} of each question asked on a capability's page whose 'Rests on' cites only answers the
    person already gave on an earlier page (S23): that answer settles it, so it is never asked again."""
    out = {}
    for qid, block in stop_page.question_blocks(os.path.join(product, "QUESTIONS.md")).items():
        if qid not in asked:
            continue
        rests = stop_page.part(block, r"rests on") or ""
        named = [q for q in dict.fromkeys(re.findall(r"\bQ\d+\b", rests)) if q != qid]
        if not named or not set(named) <= set(earlier):
            continue
        rest = re.sub(r"(?i)\b(?:person:\s*)?Q\d+\b", "", rests)
        if SOURCE.search(rest) or re.search(r"\bA\d+\b|[\w.-]+\.[A-Za-z]{1,5}:\d+", rest):
            continue  # it rests on a line of its own besides the earlier answer
        out[qid] = named
    return out


def repeat_job(run, cid, again, state):
    """The page of a capability whose questions an earlier answer settles goes back to a new product manager, once (S23)."""
    told = {d["q"]: d["line"] for d in state["decisions"] if d.get("q")}
    why = ["%s rests only on the person's earlier answer to %s, which settles it: %s" % (q, ", ".join(qs), "; ".join(told[x] for x in qs))
           for q, qs in sorted(again.items())]
    path = handoff.hand_over(run, handoff.read(run), {"capability": cid, "page_check": why}, "the page check")
    say = ("The page of %s could not be shown to the person: the page check refused it, for the reason in `%s`. Each question it names "
           "rests only on what the person already answered on an earlier page, and an earlier answer is a decision for the whole model. "
           "Apply that answer to this capability's pages, citing it as `person: Q<n>`, take each such question out of QUESTIONS.md "
           "and out of every page that names it, and change nothing else. Hand in `done` with only what this round adds." % (cid, path))
    return begin_pass(run, handoff.FIX, say, [("why the page could not be shown", path),
                                              ("what the person answered on earlier pages", decisions_file(run, state))])


def page_job(run, cid, check):
    """The page of a capability that the page check refused goes back to a new product manager, once, with the check's
    reason: the check speaks, never the person (S23)."""
    path = handoff.hand_over(run, handoff.read(run), {"capability": cid, "page_check": check}, "the page check")
    say = ("The page of %s could not be shown to the person: the page check refused it, for the reason in `%s`. Correct the "
           "pages of %s so its page passes, and change nothing else. Hand in `done` with only what this round adds." % (cid, path, cid))
    return begin_pass(run, handoff.FIX, say, [("why the page could not be shown", path)])


def history_line(run):
    """How far back the search for what was built and dropped goes: the whole commit history only at the deep depth."""
    if depths.decide(COMMAND, run.dir, run.data.get("depth"), run.root)["depth"] == "deep":
        return ("The depth is deep: also search the whole commit history of each repository for what the documents list and "
                "the code no longer has (files and lines taken out, commands removed), and cite each as `history: "
                "<repository>:<commit>:<path>:<line>`, the lines as they read before they were taken out. Search the history only with "
                "`git log --format=%H -S '<words>' -- <path>` and `git show <commit>:<path>`: other git commands show the authors' messages.")
    return ("Read only the code as it is now and its own notes (a stub, a removed command, a \"retired\" or \"dropped\" "
            "note) for what was built and dropped; do not search the commit history: that is done only at the deep depth.")


def fix_job(run, cid, answers, said, approved=()):
    path = handoff.hand_over(run, handoff.read(run), {"capability": cid, "answers": answers, "said": said,
                                                      "approved recommendations": list(approved)}, "the person")
    say = ("The person answered the page of %s: `%s` holds what they decided, and it goes before everything else you know. Each answered "
           "question is settled in QUESTIONS.md already. Apply each answer, and what they said, to every page it touches, and change "
           "nothing else. Hand in `done` with only what this round adds." % (cid, path))
    if approved:
        say += (" Write each approved recommendation (%s, under Approved in RECOMMENDATIONS.md) as a feature with stage proposed: "
                "`recommended: R<n>` in its entry of the index and \"Recommended: R<n>, from a document\" on its page under the "
                "title; it is not built, so its lines cite the document and the evidence the recommendation names." % ", ".join(approved))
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
    if state["stage"] == "features":
        return features_round(run, state, data)
    cur = state["current"]
    if cur:
        c = state["caps"][cur]
        if c["state"] in ("writing", "fixing", "refixing") and len(st["forms"]) <= c["forms"]:
            raise Wrong("the product manager of %s handed nothing in yet; start it again with the same line" % cur)
        if c["state"] == "asking" and not os.path.isfile(os.path.join(run.root, run.work, "cap-" + cur, "stop.md")):
            c["state"] = "writing"  # a page that was never kept waits for no answer: it is drawn again (S23)
        if c["state"] == "refixing":  # the person said the page was wrong: it is drawn again, and asked again
            c["state"] = "writing"
        if c["state"] == "writing":
            product = os.path.join(run.root, places.path("product", run.root))
            again = repeated(product, open_ids(product), [d["q"] for d in state.get("decisions") or [] if d.get("q")])
            if again:
                if c.get("repeat_fixed"):
                    raise Wrong("the page of %s still asks what the person already answered: %s. Say so, and stop." % (
                        cur, "; ".join("%s rests only on %s" % (q, ", ".join(qs)) for q, qs in sorted(again.items()))))
                c.update(repeat_fixed=True, forms=len(st["forms"]))  # once: like the map's page, it goes back to a product manager
                write_json(state_file(run), state)
                return repeat_job(run, cur, again, state)
            text, asked, recs = capability_page(run, state, cur, next(x for x in data["capabilities"] if x["id"] == cur))
            try:
                shown = ask(run, "cap-" + cur, text, [features.page_questions(run, "cap-" + cur, asked)])
            except Wrong as wrong:
                if c.get("page_fixed"):
                    raise Wrong("the page of %s still cannot be shown after its one round: %s. Say so, and stop." % (cur, wrong))
                c.update(page_fixed=True, forms=len(st["forms"]))  # once: like the map's page, it goes back to a product manager (S23)
                write_json(state_file(run), state)
                return page_job(run, cur, str(wrong))
            c.update(state="asking", asked=asked, recommended=recs)  # it waits for an answer only once its page is kept (S23)
            write_json(state_file(run), state)
            return shown
        if c["state"] == "asking":
            return waiting(run, "cap-" + cur)
        if c["state"] == "features":  # a run begun when its features came straight after its page: they wait for the second round (S32)
            features.park(run, features.load(run), cur)
        state["done"].append(cur)  # its page is answered; its features come once every capability's page is (S32)
        c["state"], state["current"] = "done", None
        write_json(state_file(run), state)
    todo = [x for x in state["order"] if x not in state["done"]]
    if todo:
        cur = state["current"] = todo[0]
        state["caps"][cur] = {"state": "writing", "forms": len(st["forms"]), "before": open_ids(os.path.join(run.root, places.path("product", run.root)))}
        write_json(state_file(run), state)
        return capability_job(run, data, cur, state)
    state["stage"] = "features"
    write_json(state_file(run), state)
    return features_round(run, state, data)


def features_round(run, state, data):
    """Once the person answered every capability's page: the features of each, in the map's order, each by name (S32)."""
    fst = features.load(run)
    for cid in state["order"]:
        g = fst["groups"].get(cid)
        if g is None or g["state"] == "parked":
            open_features(run, cid, data)
            fst = features.load(run)
        out = features.step(run, fst, cid)
        if out is not None:
            return out
    state["stage"] = "written"
    write_json(state_file(run), state)
    return {"ok": True, "next": "go-on", "plain": "Every capability of the map is written, and its features were put to the person: %s." % ", ".join(state["done"])}


def open_features(run, cid, data):
    """Once every capability's page is answered, the features of one are put to the person, each by name, on pages of their own (S32)."""
    entry = next(x for x in data["capabilities"] if x["id"] == cid)
    product = os.path.join(run.root, places.path("product", run.root))
    caps, _ = capability_parts(product, cid)
    name = "%s %s" % (cid, name_of({c.get("page"): "\n".join(lines_of(os.path.join(product, str(c.get("page")))) or []) for c in caps}, caps, entry))
    features.open_group(run, features.load(run), cid, name, [c.get("id") for c in caps],
                        "You answered the page of every capability. The features of %s come now, each by name." % name)


def confirm_capability(run, cid):
    """The person's yes on a capability's page confirms that capability's page and none of its features (S32), and each business
    intent whose live capabilities are now all confirmed, recorded with their approvals (S5)."""
    import set_stage
    product = os.path.join(run.root, places.path("product", run.root))
    caps, _ = capability_parts(product, cid)
    ids = [c.get("id") for c in caps if features.live(c) and features.proposed(c, "capabilities")]
    today = datetime.date.today().isoformat()
    try:
        done = set_stage.apply(product, "confirmed", today, ids) if ids else []
        return done + set_stage.confirm_served(product, today, run.dir, run.root)
    except set_stage.Refused as exc:
        raise Wrong("the capability could not be confirmed: %s" % exc) from exc


def record(run, folder, words):
    problem, text = stop_page.standing(os.path.join(run.root, run.work, folder))
    if problem:
        raise Wrong("no answer was recorded: %s. Show the page and ask again." % problem)
    at = time.time()
    who = approvals.who(run.root, run.dir, COMMAND)
    entry = {"words": words, "at": at, "on": run_check.stamp(at)[:19] + "Z", "by": who, "page": stop_page.digest(text)}
    write_json(os.path.join(run.root, run.work, folder, "answer.json"), entry)
    approvals.add(os.path.join(run.root, run.dir), {"at": entry["on"], "command": COMMAND, "words": words,
                                                    "by": "%s, for %s" % (who, "the map" if folder == "map" else "capability " + folder[4:])})


def settle(run, ids, changes):
    """Each question asked on the page, settled: as proposed, or as the person answered it. One with no proposal and no answer stays open."""
    import set_stage
    product = os.path.join(run.root, places.path("product", run.root))
    return set_stage.settle(product, datetime.date.today().isoformat(), only=set(ids), answers=changes)


def decide_recommendations(run, cid, decided):
    """Move each recommendation the person decided to Approved or Rejected, with the date and, for a rejected one, why."""
    path = os.path.join(run.root, places.path("product", run.root), "RECOMMENDATIONS.md")
    text, today = "\n".join(lines_of(path) or []), datetime.date.today().isoformat()
    moved = {"approved": [], "rejected": []}
    keep = []
    for line in text.splitlines():
        m = REC.match(line.strip())
        if m and m[1] in decided and m[2] == cid:
            verdict, why = decided[m[1]]
            moved[verdict].append(line.rstrip() + (" Approved %s." % today if verdict == "approved" else " Rejected %s: %s." % (today, why.rstrip("."))))
            continue
        keep.append(line)
    out, part = [], None
    for line in keep:
        if line.startswith("## "):
            part = line[3:].strip().lower()
        elif part in moved and moved[part] and line.strip().lower() == "none.":
            continue
        out.append(line)
        if line.startswith("## ") and part in moved and moved[part]:
            out += moved[part]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out).rstrip("\n") + "\n")
    return [i for i in decided if decided[i][0] == "approved"]


def verdicts(recommend):
    """{R1: ("approved", ""), R2: ("rejected", "<why>")} from the person's words, each `R1=approve` or `R2=reject, <why>`."""
    out = {}
    for rid, said in (recommend or {}).items():
        m = re.match(r"\s*(approve|yes|reject|no)\w*\W*(.*)$", said, re.I | re.S)
        if not m:
            raise Wrong("%s: say approve, or reject and why" % rid)
        if m[1].lower() in ("reject", "no"):
            if not m[2].strip():
                raise Wrong("%s is rejected: say why, so it is not recommended again" % rid)
            out[rid] = ("rejected", m[2].strip())
        else:
            out[rid] = ("approved", "")
    return out


def answer(run, words, changes=None, leave=(), said=None, recommend=None, named=None, rest=False):
    if not run_check.words_of(words) or run_check.words_of(words) in run_check.DECIDES_NOTHING:
        raise Wrong("that reply decides nothing; ask again with what each choice changes")
    state, changes = load(run), changes or {}
    cur = state.get("current")
    if state["stage"] == "features":  # a page of features waits: each is answered by its label (S32)
        fst = features.load(run)
        key = features.current(fst)
        started = features.answer(run, fst, words, named, rest)
        keep_decisions(run, state, key, words, (fst["groups"].get(key) or {}).get("settled") or [])
        write_json(state_file(run), state)
        return started or next_step(run)
    if named or rest:
        raise Wrong("no page of features waits; the page that waits is answered as its own words say")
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
        keep_decisions(run, state, "map", words, leave=leave)
        write_json(state_file(run), state)
        return next_step(run)
    if not cur or state["caps"][cur]["state"] != "asking":
        raise Wrong("no page waits for an answer; run from_code.py next")
    decided = verdicts(recommend)
    unknown = [q for q in changes if q not in state["caps"][cur]["asked"]] + [
        r for r in decided if r not in state["caps"][cur].get("recommended", [])]
    if unknown:
        raise Wrong("the page of %s has no %s" % (cur, ", ".join(unknown)))
    record(run, "cap-" + cur, words)
    # a reply that says the page is wrong settles only the questions it answers by name; only a yes settles the rest as proposed
    settled = settle(run, list(changes) if said else state["caps"][cur]["asked"], changes)
    approved = decide_recommendations(run, cur, decided) if decided else []  # a plain yes leaves each recommendation undecided
    keep_decisions(run, state, cur, words, settled)  # each answer holds for every later capability (S23)
    if said:  # the page is wrong: nothing is confirmed, and it is asked again once put right
        held = handoff.note_correction(run, said, on=cur)  # kept in their words, for this page when it is shown again (S18)
        for name in ("stop.md", "stop.json", "answer.json"):
            here = os.path.join(run.root, run.work, "cap-" + cur, name)
            os.path.exists(here) and os.replace(here, os.path.join(os.path.dirname(here), "earlier-" + name))
        state["caps"][cur].update(state="refixing", forms=len(handoff.read(run)["forms"]))
        write_json(state_file(run), state)
        return dict(fix_job(run, cur, [{"q": q, "answer": a} for q, a in changes.items()], said, approved), settled=settled,
                    **({"notice": "Tell the person: " + held} if held else {}))
    confirmed = confirm_capability(run, cur)  # the yes confirms the capability's page, and none of its features (S32)
    if changes or approved:
        state["caps"][cur].update(state="fixing", forms=len(handoff.read(run)["forms"]))
        write_json(state_file(run), state)
        return dict(fix_job(run, cur, [{"q": q, "answer": a} for q, a in changes.items()], said, approved), settled=settled, confirmed=confirmed)
    state["caps"][cur]["state"] = "answered"
    write_json(state_file(run), state)
    return dict(next_step(run), settled=settled, confirmed=confirmed)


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
        if found.get("lines") is not None:  # history: the lines as they read before they were taken out
            lines, commit = found["lines"], found["commit"]
        else:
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
        if kind in ("person", "history") or found.get("lines") is not None or not found.get("repo"):  # a line of history never changes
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
    p.add_argument("--recommend", action="append", default=[], help="R1=approve, or R2=reject, <why>")
    p.add_argument("--say", help="what the person says is wrong")
    p.add_argument("--feature", action="append", default=[], help="on a page of features: F1=yes, F3=no, <why>, F2=<their answer>")
    p.add_argument("--rest", choices=("yes",), help="on a page of features: yes to every feature not named")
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
            out = answer(run, a.answer, dict(c.split("=", 1) for c in a.change if "=" in c), a.leave, a.say,
                         dict(r.split("=", 1) for r in a.recommend if "=" in r), dict(f.split("=", 1) for f in a.feature if "=" in f), bool(a.rest))
    except (Wrong, features.Wrong, handoff.Wrong) as exc:
        out = {"ok": False, "plain": str(exc)}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
