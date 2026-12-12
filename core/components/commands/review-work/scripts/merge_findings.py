#!/usr/bin/env python3
"""Merge the reviewers' findings, decide the verdict by rule, write and post the comment.

Usage:
    python3 merge_findings.py models --reviewer sonnet --builder opus
    python3 merge_findings.py merge --code code.json --security security.json \
        --coverage coverage.json --floor floor.json --floor-exit 0 --quality quality.json \
        --criteria fn-a/criterion-1,fn-a/never-1 --head <sha> --reviewer-model sonnet \
        --builder-model opus --out review.json --comment-out comment.md
    python3 merge_findings.py post --comment comment.md --head <sha> --pr 12 \
        --status <issue>/status/review-work.json [--config .garura/core/config.yaml]

models  The reviewers run on models.reviewer, never on the builder's model (S8). Exit 1 when
        the two are the same.

merge   Reads every report; each one must be there and readable, or there is no verdict (S7):
          code-reviewer     {"findings": [{"severity": "Critical|Required|Optional|Nit",
                             "axis", "file", "line", "what", "fix"}], ...}
          security-auditor  {"lens": "security", "findings": [{"severity":
                             "Critical|High|Medium|Low", "where": "file:line", "what",
                             "exploit", "evidence", "fix"}], "not_checked", ...}
                            Critical stays Critical, High becomes Required, Medium Optional,
                            Low Nit (Addy's /ship promotes Critical and High to blockers).
          coverage-reviewer {"criteria": [{"id", "covered": true|false, "tests": [...]}],
                             "findings": [same shape as the code reviewer's]}
          floor guard       the JSON floor_guard.py printed, with its exit code; exit 2 means
                            it could not run and is never read as clean
          mechanical scan   check-pr-quality's findings JSON: P1 becomes Required, P2 Optional,
                            P3 Nit, and P4 is left out (the PR severity taxonomy, pr.md)
        Two findings are one problem (S9) when they name the same file, lines at most 3 apart
        (or neither names a line), and, unless one is the mechanical scan's, their words
        overlap. The merged finding keeps the worst label, the words of its worst member and
        every reviewer's name. Findings are sorted worst first, then by file and line.
        The verdict rule (S4): changes requested when any Critical or Required finding, any
        floor-guard hit or any uncovered criterion stands; else approve. A criterion is
        covered only when the coverage reviewer says so; one it does not name is uncovered.
        Writes review.json and the comment, in plain words, worst first.

post    Posts the comment once on the pull request through the platform adapter's verb
        comment-pr (gh pr comment on GitHub, glab mr note on GitLab) (S5, S6). The status file
        remembers each commit it posted for, so a rerun on the same commit posts nothing.
        It never merges.

Each answer is one line of JSON. Exit 0 done, 1 refused (same models, a post that failed),
2 a report is missing or unreadable, so there is no verdict.

Python 3, standard library only.
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys

ORDER = {"Critical": 0, "Required": 1, "Optional": 2, "Nit": 3}
SECURITY = {"critical": "Critical", "high": "Required", "medium": "Optional", "low": "Nit"}
QUALITY = {"P1": "Required", "P2": "Optional", "P3": "Nit"}
WHO = {"code-reviewer": "code reviewer", "security-auditor": "security auditor",
       "coverage-reviewer": "coverage reviewer", "floor-guard": "floor guard",
       "mechanical-scan": "mechanical scan"}
SOURCE_ORDER = list(WHO)
FLOOR_MOVES = {1: "a threshold of the quality bar was lowered", 2: "a test was made easier",
               3: "a checker was silenced", 4: "unfinished work was left in",
               5: "an exception was added to CONSTRAINTS.md"}
STOP = {"this", "that", "with", "from", "when", "have", "does", "into", "there", "which", "should",
        "would", "could", "their", "line", "file", "code", "make", "must", "never", "only"}
MARK = "<!-- review-work:verdict %s -->"


class Missing(Exception):
    """A report is missing or unreadable: there is no verdict (S7)."""


# --- reading the reports ------------------------------------------------------------------------

def load(path, what):
    if not path or not os.path.isfile(path):
        raise Missing("the %s's report is missing (%s)" % (what, path))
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


def finding(source, severity, item, what=None):
    return {"severity": severity, "sources": [source], "file": item.get("file") or "",
            "line": as_line(item.get("line")), "axis": item.get("axis") or item.get("kind") or "",
            "what": (what or item.get("what") or "").strip(), "fix": (item.get("fix") or "").strip()}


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
        out.append(finding(source, sev, item))
    return out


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
        what = item.get("what") or ""
        if item.get("exploit"):
            what = "%s An attacker could %s" % (what.rstrip(". ") + ".", item["exploit"].strip())
        out.append(finding("security-auditor", sev, item, what))
    return out


def from_quality(report):
    if report.get("errors"):
        raise Missing("the mechanical scan could not read the PR severity taxonomy: %s" % report["errors"])
    out = []
    for item in findings_of(report, WHO["mechanical-scan"]):
        sev = QUALITY.get(item.get("severity"))
        if not sev:
            continue
        what = ("The mechanical scan's rule %s (%s in the PR severity taxonomy) matched `%s`; check "
                "that it is safe." % (item.get("standard_id"), item.get("severity"), item.get("evidence", "")))
        out.append(finding("mechanical-scan", sev, item, what))
    return out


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
    return {w for w in re.findall(r"[a-z]{4,}", text.lower()) if w not in STOP}


def same_problem(a, b):
    if a["file"] != b["file"] or "floor-guard" in a["sources"] + b["sources"]:
        return False
    if (a["line"] is None) != (b["line"] is None):
        return False
    if a["line"] is not None and abs(a["line"] - b["line"]) > 3:
        return False
    if "mechanical-scan" in a["sources"] + b["sources"]:
        return True
    wa, wb = words(a["what"]), words(b["what"])
    return bool(wa and wb) and len(wa & wb) / float(len(wa | wb)) >= 0.25


def rank(f):
    return (ORDER[f["severity"]], min(SOURCE_ORDER.index(s) for s in f["sources"]))


def merge(found):
    groups = []
    for f in found:
        for g in groups:
            if any(same_problem(f, m) for m in g):
                g.append(f)
                break
        else:
            groups.append([f])
    out = []
    for g in groups:
        best = dict(min(g, key=rank))
        best["sources"] = [s for s in SOURCE_ORDER if any(s in m["sources"] for m in g)]
        if not best["fix"]:
            best["fix"] = next((m["fix"] for m in sorted(g, key=rank) if m["fix"]), "")
        out.append(best)
    return sorted(out, key=lambda f: (ORDER[f["severity"]], f["file"], f["line"] or 0))


def is_floor(f):
    return "floor-guard" in f["sources"]


def decide(findings, uncovered):
    reasons = []
    must = [f for f in findings if ORDER[f["severity"]] <= 1 and not is_floor(f)]
    floor = [f for f in findings if is_floor(f)]
    if must:
        reasons.append("%d finding(s) labelled Critical or Required" % len(must))
    if floor:
        reasons.append("%d floor-guard hit(s)" % len(floor))
    if uncovered:
        reasons.append("%d criterion(s) with no test" % len(uncovered))
    return ("changes-requested" if reasons else "approve"), reasons


# --- the comment --------------------------------------------------------------------------------

def place(f):
    if not f["file"]:
        return "the change as a whole"
    return "`%s:%s`" % (f["file"], f["line"]) if f["line"] is not None else "`%s`" % f["file"]


def item_line(n, f):
    line = "%d. **%s**: %s: %s" % (n, f["severity"], place(f), f["what"].rstrip("."))
    if f["fix"]:
        line += ". Fix: %s" % f["fix"].rstrip(".")
    return line + ". *(found by the %s)*" % " and the ".join(WHO[s] for s in f["sources"])


def count_words(n, one, many):
    return "%d %s" % (n, one if n == 1 else many)


def comment(head, verdict, findings, uncovered, model):
    must = [f for f in findings if ORDER[f["severity"]] <= 1 and not is_floor(f)]
    floor = [f for f in findings if is_floor(f)]
    optional = [f for f in findings if f["severity"] == "Optional"]
    nits = [f for f in findings if f["severity"] == "Nit"]
    out = [MARK % head, ""]
    if verdict == "approve":
        out += ["## Review: approved", "",
                "This change can merge. No reviewer found a problem that must be fixed first, the "
                "quality bar holds, and every behaviour the change promises has a test."]
    else:
        parts = []
        if must:
            parts.append(count_words(len(must), "problem must be fixed", "problems must be fixed"))
        if floor:
            parts.append("the quality bar was weakened in %s" % count_words(len(floor), "place", "places"))
        if uncovered:
            parts.append(count_words(len(uncovered), "promised behaviour has no test",
                                     "promised behaviours have no test"))
        out += ["## Review: changes requested", "",
                "This change should not merge yet: %s." % "; ".join(parts)]
    n = 0
    if must:
        out += ["", "### Must fix before merge", ""]
        for f in must:
            n += 1
            out.append(item_line(n, f))
    if floor:
        out += ["", "### The quality bar was weakened", ""]
        for f in floor:
            n += 1
            out.append(item_line(n, f))
    if uncovered:
        out += ["", "### Promised, but no test checks it", ""]
        out += ["- `%s`" % c for c in uncovered]
    for title, group in (("Worth doing (Optional)", optional), ("Small points (Nit)", nits)):
        if group:
            out += ["", "### %s" % title, ""]
            for f in group:
                n += 1
                out.append(item_line(n, f))
    out += ["", "---", "Reviewed at commit `%s` by a code reviewer, a security auditor and a coverage "
            "reviewer on %s, none of which wrote the change. This review never merges the change; a "
            "person merges it." % (head[:12], model), ""]
    return "\n".join(out)


# --- posting ------------------------------------------------------------------------------------

def default_run(argv):
    done = subprocess.run(argv, capture_output=True, text=True)
    return done.returncode, done.stdout, done.stderr


def platform_of(config):
    try:
        with open(config, encoding="utf-8") as fh:
            for line in fh:
                m = re.match(r"^platform:\s*(\S+)", line)
                if m:
                    return m.group(1).strip("\"'")
    except OSError:
        pass
    return "github"


def comment_argv(platform, pr, body):
    """The platform adapter's verb comment-pr, for GitHub or GitLab (S6)."""
    if platform == "github":
        return ["gh", "pr", "comment", str(pr), "--body", body]
    if platform == "gitlab":
        return ["glab", "mr", "note", str(pr), "--message", body]
    raise ValueError("platform %s has no comment-pr verb" % platform)


def post(comment_text, head, pr, status_path, platform, run=default_run):
    status = {}
    if os.path.isfile(status_path):
        with open(status_path, encoding="utf-8") as fh:
            status = json.load(fh)
    posted = status.setdefault("posted", {})
    if head in posted:
        return {"ok": True, "posted": False, "reason": "the verdict for commit %s is already on the "
                "pull request" % head[:12], "pr": posted[head].get("pr")}
    code, out, err = run(comment_argv(platform, pr, comment_text))
    if code != 0:
        return {"ok": False, "posted": False, "error": (err or out).strip()}
    posted[head] = {"pr": pr, "at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    os.makedirs(os.path.dirname(os.path.abspath(status_path)), exist_ok=True)
    with open(status_path, "w", encoding="utf-8") as fh:
        json.dump(status, fh, indent=2)
    return {"ok": True, "posted": True, "pr": pr, "platform": platform}


# --- the commands -------------------------------------------------------------------------------

def run_merge(ns):
    if ns.reviewer_model and ns.reviewer_model == ns.builder_model:
        raise Missing("the reviewers ran on %s, the builder's own model" % ns.reviewer_model)
    found = from_reviewer(load(ns.code, "code reviewer"), "code-reviewer")
    found += from_security(load(ns.security, "security auditor"))
    cov = load(ns.coverage, "coverage reviewer")
    found += from_reviewer(cov, "coverage-reviewer")
    found += from_floor(load(ns.floor, "floor guard"), ns.floor_exit)
    found += from_quality(load(ns.quality, "mechanical scan"))
    claimed = [c.strip() for c in (ns.criteria or "").split(",") if c.strip()]
    uncovered = coverage(cov, claimed)
    findings = merge(found)
    verdict, reasons = decide(findings, uncovered)
    counts = {k: sum(1 for f in findings if f["severity"] == k) for k in ORDER}
    result = {"ok": True, "verdict": verdict, "reasons": reasons, "head": ns.head,
              "reviewer_model": ns.reviewer_model, "counts": counts, "uncovered": uncovered,
              "findings": findings}
    with open(ns.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    with open(ns.comment_out, "w", encoding="utf-8") as fh:
        fh.write(comment(ns.head, verdict, findings, uncovered, ns.reviewer_model or "the reviewer model"))
    return {"ok": True, "verdict": verdict, "reasons": reasons, "counts": counts,
            "uncovered": uncovered, "review": ns.out, "comment": ns.comment_out}


def main(argv=None, run=default_run):
    ap = argparse.ArgumentParser(description="Merge the findings, decide, write and post the review.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("models")
    m.add_argument("--reviewer", required=True)
    m.add_argument("--builder", required=True)
    g = sub.add_parser("merge")
    for name in ("code", "security", "coverage", "floor", "quality", "out", "comment-out", "head"):
        g.add_argument("--" + name, required=True)
    g.add_argument("--floor-exit", type=int, default=0)
    g.add_argument("--criteria", default="")
    g.add_argument("--reviewer-model", default="")
    g.add_argument("--builder-model", default="")
    p = sub.add_parser("post")
    for name in ("comment", "head", "pr", "status"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--config", default=".garura/core/config.yaml")
    ns = ap.parse_args(argv)

    if ns.cmd == "models":
        same = ns.reviewer.strip().lower() == ns.builder.strip().lower()
        print(json.dumps({"ok": not same, "reviewer": ns.reviewer, "builder": ns.builder,
                          "problem": "the reviewers would run on the builder's own model" if same else None}))
        return 1 if same else 0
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
    result = post(text, ns.head, ns.pr, ns.status, platform_of(ns.config), run)
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
