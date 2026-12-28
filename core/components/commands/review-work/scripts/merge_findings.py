#!/usr/bin/env python3
"""Merge the reviewers' findings, decide the verdict by rule, write and post the comment.

Usage:
    python3 merge_findings.py models --reviewer sonnet --builder opus [--second fable]
    python3 merge_findings.py merge --code code.json --security security.json \
        --coverage coverage.json --floor floor.json --floor-exit 0 --quality quality.json \
        --criteria fn-a/criterion-1,fn-a/never-1 --head <sha> --reviewer-model sonnet \
        --builder-model opus --out review.json --comment-out comment.md \
        [--inputs <W>/inputs/inputs.json] [--issue 12] \
        [--depth-file <W>/depth.json] [--second second.json --second-model fable]
    python3 merge_findings.py post --comment comment.md --head <sha> --pr 12 \
        --status <checkpoint>/review-work.json [--config .garura/core/config.yaml]

models  The reviewers run on models.reviewer, never on the builder's model (S8). Exit 1 when
        the two are the same. With --second (the deep review), that model must be a third one.

merge   Reads every report; each one must be there, readable and, with --inputs, not older than what the
        reviewers received, or there is no verdict (S7).
        --depth-file says which ones the review has (S12): at light, the code reviewer, the floor
        guard and the scan, and the comment says that no one compared the promised criteria with the
        tests; at standard, all of them; at deep, also the report of a second code reviewer on
        another model, whose findings count like any other and whose own verdict is named.
          code-reviewer     {"findings": [{"severity": "Critical|Required|Optional|Nit",
                             "axis", "file", "line", "what", "fix", "criterion"}], ...}
          security-auditor  {"lens": "security", "findings": [{"severity":
                             "Critical|High|Medium|Low", "where": "file:line", "what",
                             "exploit", "evidence", "fix"}], "not_checked", ...}
                            Critical stays Critical, High becomes Required, Medium Optional,
                            Low Nit.
          coverage-reviewer {"criteria": [{"id", "covered": true|false, "tests": [...]}],
                             "findings": [the code reviewer's shape, with "kind" for "axis"]}
                            and from each of them "scan": [{"id": "S1", "real": true|false, "why"}]
                            and, in a second review, "earlier": [{"id": "F1", "fixed": true|false, "why"}]
          floor guard       the JSON floor_guard.py printed, with its exit code; exit 2 means
                            it could not run and is never read as clean
          mechanical scan   the findings JSON of scan_taxonomy.py
        Two findings are one problem (S9) when they name the same file (a finding may name
        several places, and the places its words give, like "clinic.py line 97", count too),
        lines at most 10 apart (or one names no line), and their words overlap once common
        words are dropped. A floor-guard hit joins a reviewer's finding about the same lowered bar,
        or about deleted tests. Two problems that one reviewer lists apart are never joined. Joined findings are one group: it keeps the worst label, the
        words of its worst member, the other places and every reviewer's name. Totals and the
        verdict count groups, not rows. Groups are sorted worst first, then by file and line.

        The scan is a hint, never a verdict (S14). A match counts only through the reviewer who
        reports the same problem, with that reviewer's label. One that no reviewer reported is listed
        under "Worth a look", and one a reviewer dismissed is only counted.
        A test that is missing or weak is Required only when its finding names the criterion that no
        test would catch breaking: one of --criteria, and not one the coverage reviewer calls covered
        (S15). Any other finding about a test becomes Optional, and the comment says why.
        A second review (--inputs, whose `review` reviewer_inputs.py wrote, S16) takes the last
        verdict's findings: each is fixed or not, by the reviewers' answer, the floor guard or the
        criterion's test; with no answer it is not fixed. A new finding away from the lines changed
        since becomes Optional, "missed last time", unless it is Critical. When the last verdict was
        at a shallower depth, the whole change was read, so every finding keeps its label. A finding a person
        accepted is not raised again; it is listed as owed (S17).

        The verdict rule (S4): changes requested when any Critical or Required finding, any
        floor-guard hit or any uncovered criterion stands that no person accepted; else approve. A
        criterion is covered only when the coverage reviewer says so; one it does not name is
        uncovered. Writes review.json and the comment, in plain words, worst first. Each finding has
        an id, F1, F2, ..., that means the same finding in every later review of the pull request; the
        comment ends with a hidden block that holds them (_shared/review_record.py).

post    Posts the comment once on the pull request through the shared tracker client's verb
        comment-pr (gh pr comment on GitHub, glab mr note on GitLab) (S5, S6). The status file
        remembers each commit it posted for, so a rerun on the same commit posts nothing unless it
        went deeper than the one posted, and keeps the findings as `last`. It never merges.

Each answer is one line of JSON. Exit 0 done, 1 refused (same models, a post that failed),
2 a report is missing or unreadable, so there is no verdict.

Python 3, standard library only.
"""

import argparse
import datetime
import functools
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
sys.path.insert(0, HERE)
import depth as depths  # noqa: E402
import floor_guard  # noqa: E402
import issue_name  # noqa: E402
import review_record as rr  # noqa: E402
import reviewer_inputs  # noqa: E402
import tracker  # noqa: E402
import where  # noqa: E402

ORDER = {"Critical": 0, "Required": 1, "Optional": 2, "Nit": 3}
SECURITY = {"critical": "Critical", "high": "Required", "medium": "Optional", "low": "Nit"}
WHO = {"code-reviewer": "code reviewer", "second-reviewer": "second code reviewer", "security-auditor": "security auditor",
       "coverage-reviewer": "coverage reviewer", "floor-guard": "floor guard",
       "mechanical-scan": "mechanical scan"}
SOURCE_ORDER = list(WHO)
FLOOR_MOVES = {1: "a threshold of the quality bar was lowered", 2: "a test was made easier",
               3: "a checker was silenced", 4: "unfinished work was left in",
               5: "an exception was added to the quality bar, CONSTRAINTS.md"}
STOP = {"this", "that", "with", "from", "when", "have", "does", "into", "there", "which", "should",
        "would", "could", "their", "line", "file", "code", "make", "must", "never", "only", "also",
        "because", "every", "change", "changed", "changes", "were", "than", "then", "them", "these",
        "those", "been", "being", "other", "about", "after", "before", "same", "what", "while",
        "where", "package", "method", "test", "tests", "added", "adds", "does", "doing", "still",
        "more", "most", "some", "such", "each", "both", "like", "just", "not", "its", "and", "the",
        "for", "any", "all", "are", "can", "ran", "now", "one", "new", "has", "was", "but", "who",
        "how", "you", "too", "out", "off", "had", "get", "got", "see", "say", "says"}
NEAR = 10
NEAR_CHANGE = 3    # a reviewer's line this close to a changed one is about the change
NEAR_MATCH = 3     # a scan match this close to a reviewer's finding is the same place
# A finding that asks for a test and for nothing else: its words say no test catches a break, and its
# fix adds or changes a test. Reviewers say so themselves (axis "tests"); this reads one that did not.
STAYS_GREEN = re.compile(r"\b(stay|stays|stayed|leave|leaves|left|still|remain\w*)\b[^.]{0,40}\bgreen\b", re.I)
NO_TEST = re.compile(r"\b(no|nothing|never|not) (?:\w+ ){0,2}tests?(?:ed)?\b|\btested only\b", re.I)
ADDS_TEST = re.compile(r"^\W*(add|write|extend|give|put|make|change|use|strengthen|cover|split|parametri[sz]e|test)\b"
                       r"[^.]*\b(tests?|cases?)\b", re.I)
LISTED = 10        # scan matches named in the comment
SHORT = 400        # where an older Garura cut a finding in the comment's hidden block
DELETED = re.compile(r"delet|remov|dropp|lost|lose", re.I)
REF = re.compile(r"([\w./-]+\.(?:py|md|js|ts|tsx|jsx|yaml|yml|json|sh|toml))(?::|\s+line\s+|\s+lines\s+)(\d+)")
MARK = "<!-- review-work:verdict %s -->"


class Missing(Exception):
    """A report is missing or unreadable: there is no verdict (S7)."""


# --- reading the reports ------------------------------------------------------------------------

def age_of(path):
    return os.path.getmtime(path)


def load(path, what, since=None):
    """A report. One written before the reviewers got this review's inputs answers an earlier review."""
    if not path or not os.path.isfile(path):
        raise Missing("the %s's report is missing (%s)" % (what, path))
    if since is not None and age_of(path) + 1 < since:
        raise Missing("the %s's report is of an earlier review (%s)" % (what, path))
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError) as exc:
        raise Missing("the %s's report cannot be read: %s" % (what, exc))


def as_line(value):
    try:
        return int(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


def base(path):
    return os.path.basename(str(path or "").strip())


def finding(source, severity, item, what=None):
    out = {"severity": severity, "sources": [source], "file": item.get("file") or "",
           "line": as_line(item.get("line")), "axis": item.get("axis") or item.get("kind") or "",
           "what": (what or item.get("what") or "").strip(), "fix": (item.get("fix") or "").strip()}
    out["places"] = [list(p) for p in item.get("places", [])]
    for key in ("criterion", "scan"):
        if item.get(key):
            out[key] = str(item[key])
    if "move" in item:
        out["move"] = as_line(item.get("move"))
    return out


def findings_of(report, what):
    items = report.get("findings")
    if not isinstance(items, list):
        raise Missing("the %s's report has no findings list" % what)
    return items


def from_reviewer(report, source):
    out = []
    for item in findings_of(report, WHO[source]):
        sev = str(item.get("severity", "")).strip().capitalize()
        if sev not in ORDER:
            raise Missing("the %s gave an unknown label %r" % (WHO[source], item.get("severity")))
        found = finding(source, sev, item)
        found["test"] = about_a_test(source, sev, item)
        out.append(found)
    return out


def about_a_test(source, severity, item):
    """Is the finding only that a test is missing or weak, the code being right today?"""
    if str(item.get("axis") or "").lower() == "tests" or source == "coverage-reviewer":
        return item.get("kind") != "suite"  # a suite that fails or cannot run is no weak test
    what = str(item.get("what") or "")
    in_test = bool(floor_guard.TEST_PATH.search(str(item.get("file") or "")))
    return severity == "Required" and bool(ADDS_TEST.match(str(item.get("fix") or ""))) and \
        bool(STAYS_GREEN.search(what) or (in_test and NO_TEST.search(what)))


def settle_tests(found, claimed, covered):
    """S15: a finding about a test is must-fix only for a promised criterion that no test guards.
    `covered` are the criteria the coverage reviewer calls covered; empty when there is no report."""
    for f in found:
        if not f.get("test") or ORDER[f["severity"]] > 1:
            continue
        c = f.get("criterion")
        if not c:
            why = "it names no acceptance criterion or \"Must never\" line that is left without a test"
        elif c not in claimed:
            why = "%s is not a criterion this change promises" % c
        elif c in covered:
            why = "the coverage reviewer found a test that checks %s" % c
        else:
            continue
        f["severity"], f["note"] = "Optional", "Not a must-fix: " + why
    return found


def split_where(where):
    """'src/a.py:12' -> ('src/a.py', 12); an address or a bare path keeps no line."""
    where = str(where or "").strip()
    m = re.match(r"^(.*?):(\d+)(?:[-:]\d+)?$", where)
    if m and "://" not in where:
        return m.group(1), int(m.group(2))
    return where, None


def from_security(report):
    out = []
    for item in findings_of(report, WHO["security-auditor"]):
        sev = SECURITY.get(str(item.get("severity", "")).strip().lower())
        if not sev:
            raise Missing("the security auditor gave an unknown label %r" % item.get("severity"))
        if "where" in item and not item.get("file"):
            item = dict(item)
            item["file"], item["line"] = split_where(item["where"])
            item["places"] = [[m.group(1), int(m.group(2))] for m in REF.finditer(str(item["where"]))]
            if item["places"]:
                item["file"], item["line"] = item["places"][0]
        what = item.get("what") or ""
        if item.get("exploit"):
            what = "%s An attacker could %s" % (what.rstrip(". ") + ".", item["exploit"].strip())
        found = finding("security-auditor", sev, item, what)
        found["gist"] = (item.get("what") or "").strip()  # the exploit text is left out of matching
        out.append(found)
    return out


def scan_matches(report):
    if report.get("errors"):
        raise Missing("the mechanical scan could not read the PR severity taxonomy: %s" % report["errors"])
    return reviewer_inputs.hints_of(findings_of(report, WHO["mechanical-scan"]))


def place_hints(findings, hints, reports):
    """S14: a match goes with the finding a reviewer reported at its place, and changes no label. Gives
    (the matches no one reported, how many a reviewer dismissed)."""
    answers = {}
    for report in reports:
        for a in report.get("scan") or []:
            if isinstance(a, dict) and a.get("id"):
                answers.setdefault(a["id"], []).append(a.get("real"))
    left, dismissed = [], 0
    for h in hints:
        places = [p for p in h["places"] if not h["path_only"]]
        mine = [f for f in findings if f.get("scan") == h["id"] or any(
            base(path) == name and None not in (line, at) and abs(line - at) <= NEAR_MATCH
            for path, line in places for name, at in spots(f)[:1])]
        for f in mine:
            f["sources"] = [s for s in SOURCE_ORDER if s in f["sources"] + ["mechanical-scan"]]
        said = answers.get(h["id"], [])
        if not mine and said and not any(said):
            dismissed += 1
        elif not mine:
            left.append(dict(h, real=any(said)))
    return left, dismissed


def from_floor(report, exit_code):
    if exit_code == 2 or not isinstance(report.get("findings", []), list) or report.get("error"):
        raise Missing("the floor guard could not run: %s" % report.get("error", "exit 2"))
    out = []
    for item in report.get("findings", []):
        move = as_line(item.get("move"))
        what = "%s: `%s`" % (FLOOR_MOVES.get(move, "the quality bar was weakened"), item.get("text", "").strip())
        out.append(finding("floor-guard", "Required", item, what))
    return out


def coverage(report, claimed):
    rows = report.get("criteria")
    if not isinstance(rows, list):
        raise Missing("the coverage reviewer's report has no criteria list")
    covered = {str(r.get("id")) for r in rows if r.get("covered") is True}
    named = [str(r.get("id")) for r in rows]
    wanted = claimed or named
    return [c for c in wanted if c not in covered]


# --- merging ------------------------------------------------------------------------------------

def words(text):
    out = set()
    text = re.sub(r"time[ _-]off", "timeoff", text, flags=re.I)
    for w in re.findall(r"[a-z]{3,}", text.lower()):
        w = w[:-1] if w.endswith("s") and len(w) > 4 else w
        if w not in STOP:
            out.add(w)
    return out


def spots(f):
    """Every (file name, line) a finding names: its own place, its other places and the places
    its words give ("clinic.py line 97")."""
    found = [(base(f["file"]), f["line"])] if f["file"] else []
    found += [(base(p[0]), as_line(p[1])) for p in f.get("places", [])]
    found += [(base(m.group(1)), int(m.group(2))) for m in REF.finditer(f["what"])]
    return found


def closeness(a, b, gap):
    """'line' when they name the same file with lines within gap, 'file' when one names no line,
    else None."""
    kind = None
    for fa, la in spots(a):
        for fb, lb in spots(b):
            if fa != fb:
                continue
            if la is not None and lb is not None:
                if abs(la - lb) <= gap:
                    return "line"
            else:
                kind = "file"
    return kind


def near(a, b, gap):
    return closeness(a, b, gap) is not None


COMMON = set()  # words most findings of this run share (the change's own subject); set by merge()


def key_words(f):
    return words(f.get("gist", f["what"])) - COMMON


def alike(a, b, kind="line"):
    """The words the two findings share, once common words and the words nearly every finding of
    this run uses are dropped. Findings on exactly the same line need only two; findings that
    name a file but no line need more."""
    wa, wb = key_words(a), key_words(b)
    both = wa & wb
    if not wa or not wb:
        return False
    same_spot = any(fa == fb and la is not None and la == lb
                    for fa, la in spots(a) for fb, lb in spots(b))
    ratio = len(both) / float(min(len(wa), len(wb)))
    if same_spot and len(both) >= 2 and ratio >= 0.15:
        return True
    if kind == "file":
        return len(both) >= 3 and ratio >= 0.4
    return len(both) >= 3 and (ratio >= 0.3 or len(both) / float(len(wa | wb)) >= 0.2)


def floor_pair(a, b):
    """A floor-guard hit and a reviewer's finding about the same lowered bar or the same
    deleted tests."""
    fl, other = (a, b) if "floor-guard" in a["sources"] else (b, a)
    if "floor-guard" in other["sources"]:
        return False
    if fl.get("move") == 2:
        lead = other["what"].split(". ")[0][:100]
        if not DELETED.search(lead) or not re.search(r"\btests?\b", lead, re.I):
            return False
        stem = os.path.splitext(base(fl["file"]))[0]
        return base(other["file"]) == base(fl["file"]) or stem in other["what"]
    return near(fl, other, NEAR) and (alike(fl, other) or
                                      (fl.get("move") == 1 and bool(key_words(fl) & key_words(other))))


def same_problem(a, b):
    both = a["sources"] + b["sources"]
    if "floor-guard" in both:
        return floor_pair(a, b)
    kind = closeness(a, b, NEAR)
    return kind is not None and alike(a, b, kind)


def told_apart(a, b):
    """One reviewer who lists two problems means two problems, however alike their words and whatever their
    label: a problem that is folded into another has no id and loses its words, so nobody is told of it."""
    mine = [s for s in a["sources"] if s in b["sources"] and s != "floor-guard"]
    return bool(mine) and not any(re.search(r"(^|/)tests?/", f["file"] or "") for f in (a, b))


def rank(f):
    return (ORDER[f["severity"]], min(SOURCE_ORDER.index(s) for s in f["sources"]))


def merge(found):
    """Group the findings about one problem (S9): union of every pair that is the same problem."""
    global COMMON
    sets = [words(f["what"]) for f in found]
    COMMON = set()
    if len(found) >= 8:
        for w in set().union(*sets):
            if sum(1 for ws in sets if w in ws) > 0.3 * len(found):
                COMMON.add(w)
    groups = []
    for f in sorted(found, key=rank):
        best_n, best_g = 0, None
        for g in groups:
            if any(told_apart(f, m) for m in g):
                continue
            n = sum(1 for m in g if same_problem(f, m))
            if n > best_n:
                best_n, best_g = n, g
        if best_g is None:
            groups.append([f])
        else:
            best_g.append(f)
    # Two groups that two separate pairs of findings tie together are one problem; one loose pair
    # never chains two problems into one.
    merged = True
    while merged:
        merged = False
        for i in range(len(groups)):
            for j in range(i + 1, len(groups)):
                links = sum(1 for a in groups[i] for b in groups[j] if same_problem(a, b))
                if links >= 2 and not any(told_apart(a, b) for a in groups[i] for b in groups[j]):
                    groups[i] += groups.pop(j)
                    merged = True
                    break
            if merged:
                break
    COMMON = set()
    out = []
    for g in groups:
        ranked = sorted(g, key=rank)
        best = dict(ranked[0])
        best["sources"] = [s for s in SOURCE_ORDER if any(s in m["sources"] for m in g)]
        if not best["fix"]:
            best["fix"] = next((m["fix"] for m in ranked if m["fix"]), "")
        if "floor-guard" in best["sources"] and "floor-guard" not in ranked[0]["sources"]:
            best["floor"] = True
        best["also"] = []
        for m in ranked[1:]:
            if m["file"] and place(m) != place(best) and place(m) not in best["also"]:
                best["also"].append(place(m))
        for key in ("criterion", "scan", "move"):  # the move tells the next review and fix-work which bar it was
            if not best.get(key):
                best[key] = next((m[key] for m in ranked if m.get(key)), None)
        best["spots"] = [list(s) for m in g for s in spots(m)]
        best.pop("places", None)
        out.append(best)
    return sorted(out, key=lambda f: (ORDER[f["severity"]], f["file"], f["line"] or 0))


def is_floor(f):
    return "floor-guard" in f["sources"]


def bare_criterion(c):
    """The finding of a criterion no test checks, when no reviewer wrote one about it."""
    return {"severity": "Required", "sources": ["coverage-reviewer"], "file": "", "line": None, "axis": "tests", "what":
            "no test would fail if this stopped being true", "fix": "", "criterion": c, "also": [], "bare": True}


def decide(findings):
    """The verdict rule (S4) over what stands: not accepted, not fixed."""
    must = [f for f in findings if ORDER[f["severity"]] <= 1]
    floor = [f for f in must if is_floor(f)]
    bare = [f for f in must if f.get("bare")]
    reasons = []
    if len(must) > len(floor) + len(bare):
        reasons.append("%d distinct problem(s) labelled Critical or Required" % (len(must) - len(floor) - len(bare)))
    if floor:
        reasons.append("%d place(s) where the quality bar was weakened" % len(floor))
    if bare:
        reasons.append("%d criterion(s) with no test" % len(bare))
    return ("changes-requested" if reasons else "approve"), reasons


# --- a second review of the same pull request (S16, S17) ----------------------------------------

def is_same(f, old):
    """Is this the finding an earlier review reported?"""
    if is_floor(f) != is_floor(old):
        return False
    if is_floor(f):
        return f["file"] == old.get("file") and f.get("move") == old.get("move") and \
            (f.get("move") == 2 or old["what"] in (f["what"], f["what"][:SHORT]))
    if f.get("criterion") and f["criterion"] == old.get("criterion"):
        return bool(f.get("bare") or old.get("bare") or f.get("test") and old.get("test"))
    return bool(f["file"] and old["file"]) and same_problem(f, old)


def on_changed_line(f, changed):
    """Does the finding name a line changed since the last verdict? One with a file and no line counts
    by its file; one that names no place cannot be told, so it counts as new."""
    if changed is None or not f["file"]:
        return True
    names = {}
    for path, ranges in changed.items():
        names.setdefault(base(path), []).extend(ranges)
    places = f.get("spots") or spots(f)
    return any(name in names and (at is None or any(a - NEAR_CHANGE <= at <= b + NEAR_CHANGE for a, b in names[name]))
               for name, at in places)


def settle(findings, review, reports, covered):
    """Lay this review's findings beside the last verdict's: (what stands now, what was fixed, what a
    person accepted)."""
    whole = {"file": "", "line": None, "fix": "", "also": []}
    earlier, settled = ([dict(whole, **o) for o in review.get(k) or []] for k in ("earlier", "settled"))
    said = {}
    for report in reports:
        for a in report.get("earlier") or []:
            if isinstance(a, dict) and a.get("id"):
                said.setdefault(str(a["id"]), []).append(a)
    new, seen_again, known = [], {}, {}
    for f in findings:
        old = next((o for o in earlier if is_same(f, o)), None)
        if old and (is_floor(f) or not any(a.get("fixed") for a in said.get(old["id"], []))):
            seen_again[old["id"]] = f
            continue
        old = next((o for o in settled if o["id"] not in known and is_same(f, o)), None)
        if old and old.get("accepted"):
            known[old["id"]] = f
            continue
        if old:
            known[old["id"]] = f
            f["id"] = old["id"]
        if not is_floor(f) and not on_changed_line(f, review.get("changed")):
            f["missed"] = not old
            if f["severity"] == "Required":
                f["severity"] = "Optional"
        f["new"] = not old or ORDER[f["severity"]] <= 1
        new.append(f)
    fixed, still = [], []
    for old in earlier:
        answers = said.get(old["id"], [])
        why = next((a.get("why") for a in answers if a.get("why")), "")
        if is_floor(old):
            done = old["id"] not in seen_again
        elif old.get("bare") and old["criterion"] in covered:
            done = True
        else:
            done = old["id"] not in seen_again and bool(answers) and all(a.get("fixed") is True for a in answers)
            if not answers and old["id"] not in seen_again:
                why = "no reviewer said whether it is fixed"
        (fixed if done else still).append(dict(old, why=why, earlier=True))
    return still + new, fixed, [o for o in settled if o.get("accepted")]


def number(findings, last_id):
    """Give each finding that has none the next id; an id is never used twice on a pull request."""
    for f in findings:
        if not f.get("id"):
            last_id += 1
            f["id"] = "F%d" % last_id
    return last_id


def block(head, level, findings, accepted, criteria, last_id):
    """What the next command must know of this review: the comment's hidden block.

    Each finding stands in it whole, since the next review's page and the merge page show it from here.
    """
    keep = ("id", "severity", "file", "line", "what", "fix", "sources", "criterion", "move", "bare", "test")
    rows = []
    for f in findings + accepted:
        row = {k: f[k] for k in keep if f.get(k) not in (None, "", False)}
        rows.append(row)
    return {"commit": head, "depth": level, "findings": rows, "criteria": criteria, "last_id": last_id}


# --- the comment --------------------------------------------------------------------------------

place = rr.place


def item_line(f):
    line = "- **%s, %s**: %s: %s" % (f["id"], f["severity"], place(f), f["what"].rstrip("."))
    if f.get("fix"):
        line += ". Fix: %s" % f["fix"].rstrip(".")
    if f.get("also"):
        line += ". Also at %s" % ", ".join(f["also"][:6])
        line += " and %d more" % (len(f["also"]) - 6) if len(f["also"]) > 6 else ""
    names = [WHO[s] for s in f["sources"]]
    line += ". *(found by the %s)*" % (" and the ".join(names) if len(names) < 3 else
                                       ", the ".join(names[:-1]) + " and the " + names[-1])
    if f.get("earlier"):
        line += " *Not fixed since the last review%s.*" % (": " + f["why"].rstrip(".") if f.get("why") else "")
    if f.get("missed"):
        line += " *Missed last time: these lines have not changed since.*"
    if f.get("note"):
        line += " *%s.*" % f["note"]
    return line


def count_words(n, one, many):
    return "%d %s" % (n, one if n == 1 else many)


def who_reviewed(level, model, second, guard=True, apart=None):
    """The last line of the comment: who read the change, and what nobody looked at."""
    if level == "light":
        text = "by one code reviewer on %s, who did not write the change%s (the light depth). " % (
            model, ", with the floor guard" if guard else "")
        if apart:
            return text + ("A security auditor and a coverage reviewer read only what is risky in it: %s" % " and ".join(
                "task %s" % t for t in apart))
        return text + "No one audited its security apart or compared each promised behaviour with a test"
    text = "by a code reviewer, a security auditor and a coverage reviewer on %s, none of which wrote the change" % model
    if second:
        text += ". A second code reviewer, on %s, %s" % (
            second["model"], "would approve it" if second["verdict"] == "approve" else "asks for changes too"
            if second["agrees"] else "asks for changes")
    return text


def since_last(review, fixed, still, findings):
    """The part of a second review that says what became of the last one (S16)."""
    new = [f["id"] for f in findings if f.get("new") and not f.get("earlier")]
    whole, deeper = review.get("changed") is None, review.get("deeper")
    out = ["", "### Since the last review, at commit `%s`" % review["last_commit"][:12], ""]
    out += ["- Fixed: %s" % ("; ".join("%s (%s)" % (f["id"], place(f)) for f in fixed) or "none")]
    out += ["- Not fixed: %s" % ("; ".join("%s (%s)" % (f["id"], place(f)) for f in still) or "none")]
    out += ["- New: %s" % (", ".join(new) or "nothing")]
    out += ["", "The last review was at the %s depth and this one is at %s, so the whole change was read, not only what "
            "changed since." % (deeper["from"], deeper["to"]) if deeper else
            "The branch's history was rewritten, so the whole change was read again." if whole else
            "This review read the lines changed since then and checked each must-fix finding of the last one."]
    return out


def comment(head, verdict, findings, model, level="standard", second=None, review=None, fixed=(), accepted=(),
            hints=(), dismissed=0, issue=None, data=None, not_reviewed=None, guard=True, apart=None):
    must = [f for f in findings if ORDER[f["severity"]] <= 1 and not is_floor(f) and not f.get("bare")]
    floor = [f for f in findings if is_floor(f)]
    bare = [f for f in findings if f.get("bare")]
    optional = [f for f in findings if f["severity"] == "Optional"]
    nits = [f for f in findings if f["severity"] == "Nit"]
    out = [MARK % head, ""]
    if verdict == "approve":
        if accepted:
            good = "No reviewer found anything else that must be fixed first, and a person accepted what is owed below"
        else:
            good = "No reviewer found a problem that must be fixed first%s%s" % (
                ", the quality bar holds" if guard else "", "" if level == "light" else ", and every behaviour the change promises has a test")
        out += ["## Review: approved", "", "This change can merge. %s." % good]
    else:
        parts = []
        if must:
            parts.append(count_words(len(must), "problem must be fixed", "problems must be fixed"))
        if floor:
            parts.append("the quality bar was weakened in %s" % count_words(len(floor), "place", "places"))
        if bare:
            parts.append(count_words(len(bare), "promised behaviour has no test",
                                     "promised behaviours have no test"))
        out += ["## Review: changes requested", "",
                "This change should not merge yet: %s." % "; ".join(parts)]
    if review and review.get("round") == "again":
        out += since_last(review, fixed, [f for f in findings if f.get("earlier")], findings)
    for title, group in (("Must fix before merge", must), ("The quality bar was weakened", floor),
                         ("Promised, but no test checks it", bare)):
        if group:
            out += ["", "### %s" % title, ""] + [item_line(f) for f in group]
    if verdict != "approve":
        ids = [f["id"] for f in must + floor + bare]
        out += ["", "### What you can do", "",
                "- **Fix** them: `/fix-work%s --finding %s`, which works on this pull request, then `/review-work` again. "
                "That review checks these findings and what changed since, not the whole change." % (
                    " %s" % issue if issue else "", ",".join(ids)),
                "- **Accept** it as it is, with your reason: `/review-work --accept %s --reason \"<why>\"`. It no longer "
                "blocks the merge, it is not raised again, and it stays on the list of what is owed.%s" % (
                    ",".join(ids), " A weakened quality bar (%s) is accepted only until a day you name: add `--until "
                    "<YYYY-MM-DD>`." % ", ".join(f["id"] for f in floor) if floor else "")]
    if accepted:
        out += ["", "### Accepted by a person, and still owed", ""]
        out += ["- %s (%s): %s. Accepted because %s." % (f["id"], place(f), f["what"].rstrip("."), f["accepted"].rstrip("."))
                for f in accepted]
    if not guard:
        out += ["", "### Not checked, and owed", "", "- %s" % rr.GUARD_OFF]
    for title, group in (("Worth doing (Optional)", optional), ("Small points (Nit)", nits)):
        if group:
            out += ["", "### %s" % title, ""] + [item_line(f) for f in group]
    if hints or dismissed:
        out += ["", "### Worth a look (matches of the mechanical scan)", "",
                "A pattern matched here. It is a hint to look, not a problem someone found, and it blocks nothing.", ""]
        for h in hints[:LISTED]:
            named = ", ".join("`%s:%s`" % (p, n) for p, n in h["places"][:4])
            more = " and %d more" % (len(h["places"]) - 4) if len(h["places"]) > 4 else ""
            out.append("- %s (%s) matched `%s` at %s%s%s" % (h["rule"], h["severity"], h["text"].replace("`", "'")[:80],
                                                            named, more, ". A reviewer says it is real" if h["real"] else ""))
        if len(hints) > LISTED:
            out.append("- and %s" % count_words(len(hints) - LISTED, "more rule", "more rules"))
        if dismissed:
            out.append("- The reviewers looked at %s and dismissed %s." % (
                count_words(dismissed, "other rule's matches", "other rules' matches"), "it" if dismissed == 1 else "them"))
    out += ["", "---", "Reviewed at commit `%s` %s. This review never merges the change; a person merges "
            "it.%s" % (head[:12], who_reviewed(level, model, second, guard, apart), " %s." % not_reviewed if not_reviewed else ""), ""]
    if data:
        out += [rr.pack("findings", data), ""]
    return "\n".join(out)


# --- posting ------------------------------------------------------------------------------------

def comment_pr(platform, pr, body, run):
    """Post through the shared tracker client: `gh pr comment`, `glab mr note`, or the
    local pull request's own file (S6, S10)."""
    if platform not in ("github", "gitlab", "local"):
        raise ValueError("platform %s has no comment-pr verb" % platform)
    try:
        tracker.Tracker({"platform": platform}, run=run).comment_pr(pr, body)
    except tracker.HostError as exc:
        return 1, "", str(exc)
    return 0, "", ""


def post(comment_text, head, pr, status_path, platform, run=tracker.default_run):
    status = {}
    if os.path.isfile(status_path):
        with open(status_path, encoding="utf-8") as fh:
            status = json.load(fh)
    posted = status.setdefault("posted", {})
    kept = rr.unpack("findings", comment_text)
    level = kept[-1].get("depth") if kept else None
    if head in posted and not depths.deeper(level, posted[head].get("depth")):
        return {"ok": True, "posted": False, "reason": "the verdict for commit %s is already on the "
                "pull request" % head[:12], "pr": posted[head].get("pr")}
    code, out, err = comment_pr(platform, pr, comment_text, run)
    if code != 0:
        return {"ok": False, "posted": False, "error": (err or out).strip()}
    if kept:
        status["last"] = dict(kept[-1], pr=pr)
    posted[head] = {"pr": pr, "depth": level, "at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    os.makedirs(os.path.dirname(os.path.abspath(status_path)), exist_ok=True)
    with open(status_path, "w", encoding="utf-8") as fh:
        json.dump(status, fh, indent=2)
    return {"ok": True, "posted": True, "pr": pr, "platform": platform}


# --- the commands -------------------------------------------------------------------------------

def run_merge(ns):
    try:
        place = where.of(argparse.Namespace(home=ns.home, code=None, issue=ns.issue))
    except (where.Stop, where.settings.BadSetting) as exc:
        raise Missing(str(exc)) from exc
    if ns.reviewer_model and ns.reviewer_model == ns.builder_model:
        raise Missing("the reviewers ran on %s, the builder's own model" % ns.reviewer_model)
    try:
        decided = depths.load(ns.depth_file) or {"depth": "standard", "parts": {}}
        level, count = depths.reviewed_at(decided), depths.now(decided, "checks.code-reviewers")
        guard, apart = depths.now(decided, "checks.quality-guard") == "on", depths.risky_parts(decided)
    except depths.BadDepth as exc:
        raise Missing(str(exc))
    since = age_of(ns.inputs) if ns.inputs and os.path.isfile(ns.inputs) else None
    code = load(ns.code, "code reviewer", since)
    found, reports = from_reviewer(code, "code-reviewer"), [code]
    first, second = list(found), None
    if count == "4":
        if not ns.second_model or ns.second_model in (ns.reviewer_model, ns.builder_model):
            raise Missing("the second code reviewer needs a model of its own, and it ran on %s"
                          % (ns.second_model or "no model that was named"))
        reports.append(load(ns.second, "second code reviewer", since))
        more = from_reviewer(reports[-1], "second-reviewer")
        second = {"model": ns.second_model, "more": more}
        found += more
    inputs = load(ns.inputs, "list of what the reviewers received") if ns.inputs else {}
    review = inputs.get("review") or {"round": "first"}
    claimed = [c.strip() for c in (ns.criteria or "").split(",") if c.strip()]
    to_check = inputs.get("criteria", claimed) if review["round"] == "again" else claimed
    uncovered, covered = [], set()
    if apart:  # two reviewers read the risky tasks alone, so only their criteria were compared with a test
        only = load(os.path.join(os.path.dirname(ns.inputs), "risky", "inputs.json") if ns.inputs else "", "list of what is risky")
        to_check = only["criteria"]
    if count != "1":
        security, cov = load(ns.security, "security auditor", since), load(ns.coverage, "coverage reviewer", since)
        reports += [security, cov]
        found += from_security(security) + from_reviewer(cov, "coverage-reviewer")
        uncovered = coverage(cov, to_check) if to_check or review["round"] == "first" else []
        covered = {str(r.get("id")) for r in cov["criteria"] if r.get("covered") is True}
    settle_tests(found, set(claimed) | set(uncovered), covered)
    if second:
        mine = [decide(group)[0] for group in (first, second.pop("more"))]
        second.update(verdict=mine[1], agrees=mine[0] == mine[1])
    found += from_floor(load(ns.floor, "floor guard", since), ns.floor_exit) if guard else []
    hints = scan_matches(load(ns.quality, "mechanical scan", since))
    findings = merge(found)
    held = {f["criterion"] for f in findings if f.get("criterion") and ORDER[f["severity"]] <= 1}
    findings += [bare_criterion(c) for c in uncovered if c not in held]
    fixed, accepted = [], []
    if review["round"] == "again":
        findings, fixed, accepted = settle(findings, review, reports, covered)
    findings.sort(key=lambda f: (ORDER[f["severity"]], is_floor(f), bool(f.get("bare")), f["file"], f["line"] or 0))
    last_id = number(findings, review.get("last_id", 0))
    hints, dismissed = place_hints(findings, hints, reports)
    verdict, reasons = decide(findings)
    counts = {k: sum(1 for f in findings if f["severity"] == k) for k in ORDER}
    for f in findings:
        f.pop("spots", None)
    must = [f["id"] for f in findings if ORDER[f["severity"]] <= 1]
    result = {"ok": True, "verdict": verdict, "reasons": reasons, "head": ns.head, "depth": level, "second": second,
              "quality_guard": "on" if guard else "off", "reviewer_model": ns.reviewer_model, "counts": counts, "uncovered": uncovered, "must_fix": must,
              "round": review["round"], "fixed": [f["id"] for f in fixed], "accepted": [f["id"] for f in accepted],
              "worth_a_look": hints, "dismissed": dismissed, "apart": list(apart or []), "findings": findings}
    with open(ns.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    data = block(ns.head, level, findings, accepted, claimed, last_id)
    data.update({} if guard else {"guard": "off"})
    with open(ns.comment_out, "w", encoding="utf-8") as fh:
        fh.write(comment(ns.head, verdict, findings, ns.reviewer_model or "the reviewer model", level, second, review,
                         fixed, accepted, hints, dismissed, issue_name.said(ns.issue, place.home, place), data, inputs.get("not_reviewed"), guard, apart))
    return {"ok": True, "verdict": verdict, "reasons": reasons, "counts": counts, "must_fix": must,
            "fixed": result["fixed"], "uncovered": uncovered, "review": ns.out, "comment": ns.comment_out}


def main(argv=None, run=tracker.default_run):
    ap = argparse.ArgumentParser(description="Merge the findings, decide, write and post the review.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("models")
    m.add_argument("--reviewer", required=True)
    m.add_argument("--builder", required=True)
    m.add_argument("--second", default="")
    g = sub.add_parser("merge")
    for name in ("code", "quality", "out", "comment-out", "head"):
        g.add_argument("--" + name, required=True)
    for name in ("floor", "security", "coverage", "second", "second-model", "depth-file", "inputs", "issue"):
        g.add_argument("--" + name, default="")
    g.add_argument("--floor-exit", type=int, default=0)
    g.add_argument("--criteria", default="")
    g.add_argument("--home")  # --code is the code reviewer's report here, so the repository is the issue's
    g.add_argument("--reviewer-model", default="")
    g.add_argument("--builder-model", default="")
    p = sub.add_parser("post")
    for name in ("comment", "head", "pr", "status"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--config", default=".garura/core/config.yaml")
    where.arguments(p)
    ns = ap.parse_args(argv)

    if ns.cmd == "models":
        reviewer, builder, second = (m.strip().lower() for m in (ns.reviewer, ns.builder, ns.second))
        problem = "the reviewers would run on the builder's own model" if reviewer == builder else None
        if not problem and second in (reviewer, builder):
            problem = "the second reviewer would run on the %s's model" % ("reviewer" if second == reviewer else "builder")
        print(json.dumps({"ok": not problem, "reviewer": ns.reviewer, "builder": ns.builder, "second": ns.second or None,
                          "problem": problem}))
        return 1 if problem else 0
    if ns.cmd == "merge":
        try:
            result = run_merge(ns)
        except Missing as exc:
            print(json.dumps({"ok": False, "verdict": None, "error": str(exc)}))
            return 2
        print(json.dumps(result))
        return 0
    with open(ns.comment, encoding="utf-8") as fh:
        text = fh.read()
    try:
        place = where.of(ns)
        config = where.tracker_config(place) if place.apart else tracker.read_config(ns.config)
        if place.apart and run is tracker.default_run:
            run = functools.partial(run, cwd=place.code)
    except (where.Stop, where.settings.BadSetting) as exc:
        print(json.dumps({"ok": False, "posted": False, "error": str(exc)}))
        return 1
    result = post(text, ns.head, ns.pr, where.mine(ns.status, ns.home or ".") if ns.status else ns.status, config["platform"], run)
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
