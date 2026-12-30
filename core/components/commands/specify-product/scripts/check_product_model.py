#!/usr/bin/env python3
"""Check the product model that specify-product writes (the IDSD v4 shape).

Usage:
    python3 check_product_model.py [product-folder] [--issue-dir <I>]      (default: <product>)

With --issue-dir the answer is also kept in the run's folder, <I>/context/specify-product/check.json.

It prints one JSON object and exits 0 when the model has no error, 1 when it has one:
    {"ok": true, "errors": [], "warnings": []}
With --issue-dir, a clean model is also read for what is risky in it (depth.py), and `settings` says
what that comes to: {"plain": "Depth: ...", "rounds": 1}.

Each finding starts with the id of the check that raised it, in square brackets, so a person
and a test can tell the checks apart. Errors stop the run; warnings are shown to the author.

The checks:
  [index]            _index.yaml is there and readable; every entry's page exists; every stage
                     is proposed, confirmed, superseded or dropped
  [sources]          what the person gave is kept: with the issue (<issues>/<n>/context/sources/), or in the model's own sources/,
                     where older models hold it; no two issues keep different words under one name
  [files]            README.md and DATA.md are there
  [readme]           README.md opens with a summary under its title (what the product does and for whom) and holds
                     its sections (who uses it, rules for the whole product, decisions, not asked for, open questions)
  [served]           every live intent is served by a live feature
  [serves-replaced]  no live feature or capability serves only intents that were replaced
  [superseded]       a replaced part names what replaced it (replaced_by), says "Superseded" at
                     the top of its page, and its page is a stub: a title and at most five lines
  [old-rule]         words a replaced part lists under old_words appear on no live page
  [stage]            a live intent's or feature's page states the same stage as the index
  [intent-parts]     each intent page holds outcome, why, asked by, proof, must not, stage, source
  [feature-parts]    each live feature page holds Intent, Context, Expectation, Sources,
                     "When it is refused" and "Must never"; no "Done means: all" filler
  [criteria]         each live feature page's acceptance criteria can be read by the shared
                     reader (the rule of shape-work's check_task_plan.py `criteria`): the label
                     is exactly "Acceptance criteria:" on its own line, with the criteria under
                     it; the error names the page and the label it found instead
  [actions]          each live capability page holds an Actions table
  [refusal]          every refusal of an Actions row has exactly one message, quoted there, or says
                     "as in <action>" when another row holds it, or "no message, because <why>" when
                     no person sees it; a feature page names each refusal by
                     its row, "Book a visit > the time is taken". A page that words the refusal
                     differently, or names a row that is not there, is an error; one that only copies
                     the message is a warning
  [size]             an assumption stands on one line and gives its basis there
  [technology]       no page names a technology (framework, vendor, database, endpoint ...)
  [citation]         every "file.ext:line" names a source file that exists and a line it has
  [assumption]       every assumption tag (A7) is named in ASSUMPTIONS.md; in a run also: no assumption is new, and none says something else than before
  [question]         every question tag (Q3) is named in QUESTIONS.md, open or settled
  [unbacked]         a question with a proposed answer says what the proposal rests on
  [question-place]   (warning) an open question stands above "## Settled"; one below it is still asked and settled
  [rule-change]      (warning) an assumption that cites a source line and holds a word that limits
                     or reshapes a rule (expires, after, only if, except, unless, until, within) may
                     be changing a rule the source states: it is a question, not an assumption
  [number]           (warning) a number on a page is neither in a source nor tagged
  [repeated]         (warning) the same sentence on four or more pages belongs once in README

A model written from code (_index.yaml names its `repositories`, from_code.py) has these too, and the file and line of each
source stand in the page's Sources, never in its words, so [technology], [citation] and [number] read the words alone:
  [sources-kind]     each source of a page is a test, the code or a document with a file and a line that are there, a line
                     of history (lines as they read at an earlier commit the repository holds), or the person; each [n] a
                     page uses is named in its Sources
  [claim]            each rule and acceptance criterion of a feature page cites a source [n] or carries a tag
  [built-from-document] a feature page says only what the code does: one that cites no code or test, or a rule or criterion
                     only a document says, fails, unless the page is an approved recommendation (`recommended: R<n>`)
  [recommend]        RECOMMENDATIONS.md holds what a document lists and the code does not do, under Open, Approved and
                     Rejected: each line cites a document, "Built and dropped" also the code, test or history that shows
                     it, "Found only in a document" none; a rejected one says its date and why, and no open one recommends
                     its document line again; a feature page with `recommended: R<n>` exists only for an approved R<n>
                     and says "Recommended: R<n>" under its title
  [defect]           each suspected defect (D1) cites code or a test, is listed under "Suspected defects" in README and stays
                     on a live page as the code behaves: the model never fixes it
  [commit]           each page records, for each repository it cites, the commit it was checked against, and the repository
                     holds that commit
  [proven]           an acceptance criterion "proven by [n]" names a test; one with no note is a warning, never an error
While the map of a run from code waits (--issue-dir), the check is the map's (from_code.check_map).

Python 3 and PyYAML (the same as the rest of Garura's scripts).
"""
import argparse
import json
import os
import re
import sys
from collections import Counter

try:
    import yaml
except ImportError:  # pragma: no cover - reported to the person, not a crash
    print(json.dumps({"ok": False, "errors": ["[index] PyYAML is not installed: pip install pyyaml"],
                      "warnings": []}))
    sys.exit(1)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import actions as actions_table  # noqa: E402
import places  # noqa: E402
import stop_page  # noqa: E402
import depth as depths  # noqa: E402
sys.path.insert(0, HERE)
import from_code  # noqa: E402

STAGES = ("proposed", "confirmed", "superseded", "dropped")
KINDS = ("intents", "domains", "capabilities", "features")
TECHNOLOGY = re.compile(
    r"\b(react|vue|angular|django|rails|postgres\w*|mysql|mongodb|sqlite|redis|kafka|aws|gcp|azure|"
    r"firebase|stripe|twilio|kubernetes|docker|graphql|rest api|next\.js|node\.js|typescript|"
    r"javascript|python|json|html|css|database table|endpoint|microservice|sql)\b", re.I)
INTENT_PARTS = ["**Outcome:**", "**Why:**", "**Asked by:**", "**Proof it is met:**", "**Must not:**",
                "**Stage:**", "**Source:**"]
FEATURE_PARTS = ["## Intent", "## Context", "## Expectation", "## Sources", "When it is refused", "Must never"]
README_SECTIONS = ["Who uses it", "Rules for the whole product", "Decisions", "Not asked for, may be needed",
                   "Open questions"]
NOT_PAGES = {"README.md", "ASSUMPTIONS.md", "QUESTIONS.md"}
NUM = re.compile(r"(?<![\w.:-])(\d+(?:[.,]\d+)?)")
DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
CITE = re.compile(r"([\w][\w.-]*\.[A-Za-z]{1,5}):(\d+)(?:-(\d+))?")
TAG_A = re.compile(r"(?<![\w-])A(\d+)\b")
RULE_CHANGE = re.compile(r"\b(expires?|expiry|after|only if|except|unless|until|within)\b", re.I)
TAG_Q = re.compile(r"(?<![\w-])Q(\d+)\b")
STAGE_ON_PAGE = re.compile(r"Stage:\**\s*([a-z]+)", re.I)
TALKS_OF_CHANGE = re.compile(r"superseded|replaced|no longer|instead of|dropped", re.I)


ACCEPT_LABEL = re.compile(r"^\**Acceptance criteria:?\**:?\s*$", re.I)
ACCEPT_HEADING = re.compile(r"^#{3,}\s+Acceptance criteria", re.I)
ACCEPT_START = re.compile(r"^\**Acceptance criteria", re.I)
MUST_NEVER = re.compile(r"^\**Must never\**:?\**\s*(.*)$", re.I)
BULLET = re.compile(r"^(\s*)[-*]\s+(.*)$")


def expectation_lines(text):
    out, inside = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip().lower().startswith("expectation")
            continue
        if inside:
            out.append(line)
    return out


def read_criteria(text):
    """The acceptance criteria and the labels near them, read by the shared reader's rule.

    Returns (criteria, labels): the criteria it can read, and every bullet or heading that starts
    with "Acceptance criteria" (the words as the page has them). The rule is the one of
    shape-work's check_task_plan.py `page_lines`; a test keeps the two the same.
    """
    criteria, labels = [], []
    in_ac, ac_indent, heading_form = False, 0, False
    for line in expectation_lines(text):
        if ACCEPT_HEADING.match(line):
            in_ac, heading_form = True, True
            labels.append(line.strip().lstrip("#").strip())
            continue
        if heading_form and line.startswith("#"):
            in_ac, heading_form = False, False
        m = BULLET.match(line)
        if not m:
            continue
        indent, body = len(m.group(1)), m.group(2).strip()
        if ACCEPT_START.match(body):
            labels.append(body)
        if ACCEPT_LABEL.match(body):
            in_ac, ac_indent = True, indent
            continue
        if in_ac and not heading_form and indent <= ac_indent:
            in_ac = False
        if MUST_NEVER.match(body):
            continue
        if in_ac:
            criteria.append(body)
    return criteria, labels


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def stage_of(entry):
    """The stage word: an index may write "confirmed - 2026-12-12"; the word is what counts."""
    stage = entry.get("stage")
    return str(stage).split()[0].lower() if stage else None


def live(entry):
    return stage_of(entry) not in ("superseded", "dropped")


def pages(base):
    """Every Markdown file of the model, by its path inside the model, sources left out."""
    out = {}
    for root, dirs, files in os.walk(base):
        dirs[:] = sorted(d for d in dirs if d != "sources" or root != base)
        for name in sorted(files):
            if name.endswith(".md"):
                full = os.path.join(root, name)
                out[os.path.relpath(full, base)] = read(full)
    return out


def source_files(base, errors=None):
    """{name: its text} of what people gave: the files each issue keeps, and those of the model's own sources/, which goes first."""
    out = {}
    for folder in [os.path.join(base, "sources")] + from_code.given_folders():
        for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
            if not os.path.isfile(os.path.join(folder, name)):
                continue
            text = read(os.path.join(folder, name))
            if out.setdefault(name, text) != text and errors is not None:
                errors.append("[sources] %s and an earlier source have the same name and other words: give the new one a name of its own" % os.path.join(folder, name))
    return out


def readme_without_decisions(text):
    """README lines outside its Decisions section: there the old rule is named on purpose."""
    keep, inside = [], False
    for line in text.splitlines():
        if line.startswith("#"):
            inside = "decision" in line.lower()
        if not inside:
            keep.append(line)
    return "\n".join(keep)


def check_refusals(entries, texts, errors, warnings):
    """[refusal]: one message for each refusal, in the Actions table, and every page names its row."""
    table = actions_table.Refusals({c["page"]: texts[c["page"]] for c in entries["capabilities"]
                                    if live(c) and c.get("page") in texts})
    errors += ["[refusal] " + p for p in table.problems]
    for f in entries["features"]:
        page = f.get("page")
        if not live(f) or page not in texts:
            continue
        for item in actions_table.refusal_items(texts[page]):
            key, messages = table.find(item), actions_table.quoted(item)
            if not key and messages:
                key = table.by_message(messages[0])
            if not key:
                errors.append("[refusal] %s: \"%s\" names no refusal of an Actions table; write it there with its "
                              "message, and here as \"<action> > <case>\"" % (page, item[:100]))
                continue
            entry = table.cases[key]
            name = "%s > %s" % (entry["action"], entry["case"])
            if messages and entry["silent"]:
                errors.append("[refusal] %s gives \"%s\" a message, and the Actions table says no person sees one"
                              % (page, name))
            elif messages and actions_table.norm(messages[0]) != actions_table.norm(entry["message"] or ""):
                errors.append("[refusal] %s words \"%s\" differently from the Actions table; a refusal has exactly "
                              "one message" % (page, name))
            elif messages:
                warnings.append("[refusal] %s copies the message of \"%s\"; name the row and leave the words there"
                                % (page, name))


def check_basis(texts, errors, warnings):
    """[size]: each live assumption is one line that says what it rests on."""
    lines = texts.get("ASSUMPTIONS.md", "").splitlines()
    for n, line in enumerate(lines):
        m = re.match(r"\s*[-*]\s+\**(A\d+)", line)
        if not m or "superseded" in line[:60].lower():
            continue
        more = lines[n + 1:n + 2]
        if more and more[0].strip() and not re.match(r"\s*([-*#>|]|$)", more[0]):
            line += " " + more[0].strip()
            warnings.append("[size] ASSUMPTIONS.md: %s runs over more than one line; an assumption is one line and "
                            "its basis" % m.group(1))
        if not re.search(r"\bbasis\b", line, re.I):
            errors.append("[size] ASSUMPTIONS.md: %s gives no basis; one line, ending with 'Basis: <what it rests on>'"
                          % m.group(1))


def check(base):
    errors, warnings = [], []
    index_path = os.path.join(base, "_index.yaml")
    if not os.path.isfile(index_path):
        return {"ok": False, "errors": ["[index] _index.yaml is missing"], "warnings": []}
    try:
        idx = yaml.safe_load(read(index_path)) or {}
    except yaml.YAMLError as exc:
        return {"ok": False, "errors": ["[index] _index.yaml cannot be read: %s" % exc], "warnings": []}

    texts = pages(base)
    sources = source_files(base, errors)
    coded = bool(idx.get("repositories"))
    plain = {rel: from_code.without_sources(text) for rel, text in texts.items()} if coded else texts
    entries = {kind: [e for e in (idx.get(kind) or []) if isinstance(e, dict)] for kind in KINDS}
    by_id = {e.get("id"): e for kind in KINDS for e in entries[kind]}

    # [index] pages exist and stages are known
    for kind in KINDS:
        for e in entries[kind]:
            if not e.get("page") or not os.path.isfile(os.path.join(base, e["page"])):
                errors.append("[index] %s %s: page %r does not exist" % (kind, e.get("id"), e.get("page")))
            if e.get("stage") is not None and stage_of(e) not in STAGES:
                errors.append("[index] %s: stage %r is not one of %s" % (e.get("id"), e.get("stage"), ", ".join(STAGES)))

    # [sources] and [files] and [readme]
    if not sources:
        errors.append("[sources] nothing that the person gave is kept: keep it with the issue, in context/sources/, byte for byte")
    for name in ("README.md", "DATA.md"):
        if not os.path.isfile(os.path.join(base, name)):
            errors.append("[files] %s is missing" % name)
    readme = texts.get("README.md", "")
    if readme:
        if not from_code.summary_of(readme):  # what the last page says the person approves (S18)
            errors.append("[readme] README.md has no summary under its title: one paragraph that says what the product does and for whom")
        for section in README_SECTIONS:
            if not re.search(r"^#+\s+%s" % re.escape(section), readme, re.M | re.I):
                errors.append("[readme] README.md has no '%s' section" % section)

    # [served] and [serves-replaced]
    served = set()
    for f in entries["features"]:
        if live(f):
            served.update(f.get("intents") or [])
    for i in entries["intents"]:
        if live(i) and i.get("id") not in served:
            errors.append("[served] intent %s is served by no live feature" % i.get("id"))
    for kind in ("features", "capabilities"):
        for e in entries[kind]:
            named = e.get("intents") or []
            if live(e) and named and all(i in by_id and not live(by_id[i]) for i in named):
                errors.append("[serves-replaced] %s is live but serves only replaced or dropped intents %s"
                              % (e.get("id"), ", ".join(named)))

    # [superseded] and [old-rule]
    replaced_pages = set()
    for kind in KINDS:
        for e in entries[kind]:
            if stage_of(e) in ("superseded", "dropped"):
                replaced_pages.add(e.get("page"))
            if stage_of(e) != "superseded":
                continue
            if not e.get("replaced_by"):
                errors.append("[superseded] %s is superseded without replaced_by" % e.get("id"))
            body = texts.get(e.get("page"), "")
            if body:
                if "superseded" not in body[:400].lower():
                    errors.append("[superseded] %s: the page does not say Superseded at the top" % e.get("page"))
                if len([l for l in body.splitlines() if l.strip()]) > 6:
                    errors.append("[superseded] %s: a superseded page is a stub, a title and at most five lines"
                                  % e.get("page"))
            for words in e.get("old_words") or []:
                for rel, text in texts.items():
                    if rel in replaced_pages or rel == e.get("page"):
                        continue
                    scan = readme_without_decisions(text) if rel == "README.md" else text
                    for ln, line in enumerate(scan.splitlines(), 1):
                        if words.lower() in line.lower() and not TALKS_OF_CHANGE.search(line):
                            errors.append("[old-rule] %s:%d still states '%s', which %s replaced"
                                          % (rel, ln, words, e.get("id")))
                            break

    # [old-rule] an assumption that was replaced is cited nowhere as if it still stands
    replaced = {}
    for line in texts.get("ASSUMPTIONS.md", "").splitlines():
        m = re.match(r"\W*(A\d+)\b", line)
        if m and "superseded" in line.lower():
            replaced[m.group(1)] = line
    for rel, text in texts.items():
        if not replaced or rel in replaced_pages or rel == "ASSUMPTIONS.md":
            continue
        for ln, line in enumerate(text.splitlines(), 1):
            gone = [a for a in re.findall(r"\bA\d+\b", line) if a in replaced]
            if gone and not TALKS_OF_CHANGE.search(line):
                errors.append("[old-rule] %s:%d cites %s, which was replaced; say so on that line, or take the line out"
                              % (rel, ln, ", ".join(gone)))

    # [stage] page and index agree
    for kind in ("intents", "features"):
        for e in entries[kind]:
            if not live(e):
                continue
            m = STAGE_ON_PAGE.search(texts.get(e.get("page"), ""))
            if m and m.group(1).lower() != stage_of(e):
                errors.append("[stage] %s says Stage: %s, the index says %s" % (e.get("page"), m.group(1), e.get("stage")))

    # [intent-parts], [feature-parts], [actions]
    for i in entries["intents"]:
        t = texts.get(i.get("page"), "")
        if t and live(i):
            for part in INTENT_PARTS:
                if part not in t:
                    errors.append("[intent-parts] %s: missing %s" % (i.get("page"), part))
    for f in entries["features"]:
        t = texts.get(f.get("page"), "")
        if not t or not live(f):
            continue
        for part in FEATURE_PARTS:
            if part not in t:
                errors.append("[feature-parts] %s: missing %s" % (f.get("page"), part))
        crit, labels = read_criteria(t)
        if not crit:
            bad = [l for l in labels if not ACCEPT_LABEL.match(l)]
            if bad:
                errors.append("[criteria] %s: the shared reader cannot read the acceptance criteria; it found "
                              "the label %r, and the label must be exactly 'Acceptance criteria:' on its own "
                              "line (put any note on its own bullet)" % (f.get("page"), bad[0]))
            else:
                errors.append("[criteria] %s: no acceptance criteria under a label 'Acceptance criteria:'"
                              % f.get("page"))
        if re.search(r"done means:\s*all", t, re.I):
            errors.append("[feature-parts] %s: 'Done means: all criteria pass' adds nothing" % f.get("page"))
    for c in entries["capabilities"]:
        t = texts.get(c.get("page"), "")
        if t and live(c) and not re.search(r"^\|\s*Action\s*\|", t, re.M):
            errors.append("[actions] %s: missing the Actions table" % c.get("page"))

    check_refusals(entries, texts, errors, warnings)
    check_basis(texts, errors, warnings)

    # [technology]
    for rel, text in texts.items():
        if os.path.basename(rel) in NOT_PAGES:
            continue
        hit = TECHNOLOGY.search(plain[rel])
        if hit:
            errors.append("[technology] %s names a technology (%s)" % (rel, hit.group(0)))

    # [citation]
    for rel, text in plain.items():
        for ln, line in enumerate(text.splitlines(), 1):
            for name, start, end in CITE.findall(line):
                if name not in sources:
                    errors.append("[citation] %s:%d cites %s, which no issue and no sources/ keeps" % (rel, ln, name))
                    continue
                count = len(sources[name].splitlines())
                last = int(end or start)
                if int(start) < 1 or last > count:
                    errors.append("[citation] %s:%d cites %s:%s, but %s has %d lines"
                                  % (rel, ln, name, last, name, count))

    # [assumption] and [question]
    # A tag counts as defined when its own file names it: a settled question may be listed in prose.
    defined_a = set(TAG_A.findall(texts.get("ASSUMPTIONS.md", "")))
    defined_q = set(TAG_Q.findall(texts.get("QUESTIONS.md", "")))
    for rel, text in texts.items():
        if rel in replaced_pages:
            continue
        if rel != "ASSUMPTIONS.md":
            for n in sorted(set(TAG_A.findall(text)) - defined_a, key=int):
                errors.append("[assumption] %s uses A%s, which ASSUMPTIONS.md does not define" % (rel, n))
        if rel != "QUESTIONS.md":
            for n in sorted(set(TAG_Q.findall(text)) - defined_q, key=int):
                errors.append("[question] %s uses Q%s, which QUESTIONS.md does not define" % (rel, n))

    # [unbacked] a proposed answer names what it rests on
    for block in re.split(r"(?m)^(?=#+\s+Q\d+|[-*]\s+\**Q\d+)", texts.get("QUESTIONS.md", "")):
        head = re.match(r"^(?:#+\s+|[-*]\s+\**)(Q\d+)", block)
        if not head:
            continue
        proposed = re.search(r"Proposed answer:\**\s*(.*)", block, re.I)
        if proposed and proposed.group(1).strip() and not proposed.group(1).strip().lower().startswith("none"):
            basis = re.search(r"Rests on:\**\s*(.*)", block, re.I)
            if not basis or not basis.group(1).strip():
                errors.append("[unbacked] QUESTIONS.md %s proposes an answer but says nothing it rests on" % head.group(1))

    # [question-place] (warning) an open question stands above "## Settled"
    for qid in stop_page.below_settled(os.path.join(base, "QUESTIONS.md")):
        warnings.append("[question-place] QUESTIONS.md: %s is open and stands below '## Settled'; move it above, where open "
                        "questions stand. It is still asked and settled where it is." % qid)

    # [rule-change] (warning) an assumption may fill a gap; it must never narrow, widen, add an
    # exception to, or put a time limit on a rule a source states
    for ln, line in enumerate(texts.get("ASSUMPTIONS.md", "").splitlines(), 1):
        if re.match(r"\s*[-*]\s+\**A\d+", line) and CITE.search(line) and RULE_CHANGE.search(line):
            warnings.append("[rule-change] ASSUMPTIONS.md:%d cites a source line and says '%s': if it changes "
                            "a rule the source states, make it a question with the rule as written as "
                            "the default" % (ln, RULE_CHANGE.search(line).group(0)))

    # [number] (warning)
    source_numbers = set(NUM.findall(DATE.sub(" ", "\n".join(sources.values()))))
    for rel, text in texts.items():
        if os.path.basename(rel) in ("ASSUMPTIONS.md", "QUESTIONS.md") or rel in replaced_pages:
            continue
        for ln, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith(("#", "Serves:")) or TAG_A.search(line) or TAG_Q.search(line) or CITE.search(line) or \
                    coded and (from_code.marks_in(line) or from_code.SOURCE.search(line)):
                continue
            for n in NUM.findall(DATE.sub(" ", line)):
                if n not in source_numbers and n not in ("0", "1", "2"):
                    warnings.append("[number] %s:%d: %s is in no source: cite the line that says it, or ask" % (rel, ln, n))
                    break

    # [repeated] (warning)
    sentences = Counter()
    for rel, text in texts.items():
        if os.path.basename(rel) in NOT_PAGES:
            continue
        for s in set(x.strip().lower() for x in re.split(r"[.\n]", text) if len(x.strip()) > 40):
            sentences[s] += 1
    for s, n in sentences.most_common(5):
        if n >= 4:
            warnings.append("[repeated] the same sentence is on %d pages; say it once in README: '%s'" % (n, s[:80]))

    if coded:
        live_pages = {e.get("page") for kind in KINDS for e in entries[kind] if live(e)}
        from_code.check_model(base, idx, texts, live_pages, errors=errors, warnings=warnings)

    return {"ok": not errors, "errors": errors, "warnings": warnings[:40]}


def with_analysis(result, issue_dir):
    """The answer with what is wrong in the run's analysis of the change ([analysis]), each time: also after the person's yes, since their
    answers about the features change pages. A model written from code has no analysis, and is asked only whether something new was assumed."""
    import features
    run = features.run_check.Run("specify-product", issue_dir)
    if not run.data.get("started"):
        return result
    if from_code.stage(issue_dir) is not None:
        found = ["[assumption] " + p for p in features.assumption_problems(run)]
        return dict(result, ok=result["ok"] and not found, errors=result["errors"] + found)
    found = ["[analysis] " + p for p in features.analysis_problems(run)]
    try:
        bug = features.analysis.is_bug(features.analysis.read(features.analysis_file(run)))
    except features.analysis.Bad:
        bug = False
    if bug:  # nothing of the model may change, so what is wrong with it already is no work of this run (S8)
        return dict(result, ok=not found, errors=found, warnings=(result["errors"] + result["warnings"])[:40])
    return dict(result, ok=result["ok"] and not found, errors=result["errors"] + found)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("product", nargs="?")
    p.add_argument("--issue-dir")
    a = p.parse_args(argv[1:])
    mapping = a.issue_dir and from_code.stage(a.issue_dir) == "map"
    result = from_code.check_map(a.issue_dir) if mapping else check(a.product or places.path("product"))
    if a.issue_dir and not mapping:
        result = with_analysis(result, a.issue_dir.rstrip("/"))
    if a.issue_dir and result["ok"] and not mapping:
        try:
            decided = depths.write("specify-product", a.issue_dir.rstrip("/"))
            result["settings"] = {"plain": decided["plain"], "rounds": decided["does"]["rounds"]}
        except depths.BadDepth as exc:
            result = {"ok": False, "errors": ["[settings] %s" % exc], "warnings": result["warnings"]}
    if a.issue_dir:  # the run's own copy, which the run check reads
        kept = os.path.join(places.path("context", issue_dir=a.issue_dir.rstrip("/")), "specify-product", "check.json")
        os.makedirs(os.path.dirname(kept), exist_ok=True)
        with open(kept, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=1)
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
