#!/usr/bin/env python3
"""Merge the reviewers' findings, decide the verdict by rule, write and post the comment.

Usage:
    python3 merge_findings.py models --reviewer sonnet --builder opus [--second fable]
    python3 merge_findings.py merge --code code.json --security security.json \
        --coverage coverage.json --floor floor.json --floor-exit 0 --quality quality.json \
        --criteria fn-a/criterion-1,fn-a/never-1 --head <sha> --reviewer-model sonnet \
        --builder-model opus --out review.json --comment-out comment.md \
        [--depth-file <W>/depth.json] [--second second.json --second-model fable]
    python3 merge_findings.py post --comment comment.md --head <sha> --pr 12 \
        --status <issue>/status/review-work.json [--config .garura/core/config.yaml]

models  The reviewers run on models.reviewer, never on the builder's model (S8). Exit 1 when
        the two are the same. With --second (the deep review), that model must be a third one.

merge   Reads every report; each one must be there and readable, or there is no verdict (S7).
        --depth-file says which ones the review has (S12): at light, the code reviewer, the floor
        guard and the scan, and the comment says that no one compared the promised criteria with the
        tests; at standard, all of them; at deep, also the report of a second code reviewer on
        another model, whose findings count like any other and whose own verdict is named.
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
        Two findings are one problem (S9) when they name the same file (a finding may name
        several places, and the places its words give, like "clinic.py line 97", count too),
        lines at most 10 apart (or one names no line), and their words overlap once common
        words are dropped. The mechanical scan's finding joins one at the same file within 3
        lines. A floor-guard hit joins a reviewer's finding about the same lowered bar, or
        about deleted tests. Joined findings are one group: it keeps the worst label, the
        words of its worst member, the other places and every reviewer's name. Totals and the
        verdict count groups, not rows. Groups are sorted worst first, then by file and line.
        The verdict rule (S4): changes requested when any Critical or Required finding, any
        floor-guard hit or any uncovered criterion stands; else approve. A criterion is
        covered only when the coverage reviewer says so; one it does not name is uncovered.
        Writes review.json and the comment, in plain words, worst first.

post    Posts the comment once on the pull request through the shared tracker client's verb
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
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import depth as depths  # noqa: E402
import tracker  # noqa: E402

ORDER = {"Critical": 0, "Required": 1, "Optional": 2, "Nit": 3}
SECURITY = {"critical": "Critical", "high": "Required", "medium": "Optional", "low": "Nit"}
QUALITY = {"P1": "Required", "P2": "Optional", "P3": "Nit"}
WHO = {"code-reviewer": "code reviewer", "second-reviewer": "second code reviewer", "security-auditor": "security auditor",
       "coverage-reviewer": "coverage reviewer", "floor-guard": "floor guard",
       "mechanical-scan": "mechanical scan"}
SOURCE_ORDER = list(WHO)
FLOOR_MOVES = {1: "a threshold of the quality bar was lowered", 2: "a test was made easier",
               3: "a checker was silenced", 4: "unfinished work was left in",
               5: "an exception was added to CONSTRAINTS.md"}
STOP = {"this", "that", "with", "from", "when", "have", "does", "into", "there", "which", "should",
        "would", "could", "their", "line", "file", "code", "make", "must", "never", "only", "also",
        "because", "every", "change", "changed", "changes", "were", "than", "then", "them", "these",
        "those", "been", "being", "other", "about", "after", "before", "same", "what", "while",
        "where", "package", "method", "test", "tests", "added", "adds", "does", "doing", "still",
        "more", "most", "some", "such", "each", "both", "like", "just", "not", "its", "and", "the",
        "for", "any", "all", "are", "can", "ran", "now", "one", "new", "has", "was", "but", "who",
        "how", "you", "too", "out", "off", "had", "get", "got", "see", "say", "says"}
NEAR = 10
DELETED = re.compile(r"delet|remov|dropp|lost|lose", re.I)
REF = re.compile(r"([\w./-]+\.(?:py|md|js|ts|tsx|jsx|yaml|yml|json|sh|toml))(?::|\s+line\s+|\s+lines\s+)(\d+)")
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


def base(path):
    return os.path.basename(str(path or "").strip())


def finding(source, severity, item, what=None):
    out = {"severity": severity, "sources": [source], "file": item.get("file") or "",
           "line": as_line(item.get("line")), "axis": item.get("axis") or item.get("kind") or "",
           "what": (what or item.get("what") or "").strip(), "fix": (item.get("fix") or "").strip()}
    out["places"] = [list(p) for p in item.get("places", [])]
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
    if "floor-guard" in other["sources"] or "mechanical-scan" in other["sources"]:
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
    if "mechanical-scan" in both:
        return a["file"] == b["file"] and (a["line"] is None) == (b["line"] is None) and \
            (a["line"] is None or abs(a["line"] - b["line"]) <= 3)
    kind = closeness(a, b, NEAR)
    return kind is not None and alike(a, b, kind)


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
                if links >= 2:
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
        best.pop("places", None)
        out.append(best)
    return sorted(out, key=lambda f: (ORDER[f["severity"]], f["file"], f["line"] or 0))


def is_floor(f):
    return "floor-guard" in f["sources"]


def decide(findings, uncovered):
    reasons = []
    must = [f for f in findings if ORDER[f["severity"]] <= 1 and not is_floor(f)]
    floor = [f for f in findings if is_floor(f)]
    if must:
        reasons.append("%d distinct problem(s) labelled Critical or Required" % len(must))
    if floor:
        reasons.append("%d place(s) where the quality bar was weakened" % len(floor))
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
    if f.get("also"):
        line += ". Also at %s" % ", ".join(f["also"][:6])
        line += " and %d more" % (len(f["also"]) - 6) if len(f["also"]) > 6 else ""
    names = [WHO[s] for s in f["sources"]]
    return line + ". *(found by the %s)*" % (" and the ".join(names) if len(names) < 3 else
                                              ", the ".join(names[:-1]) + " and the " + names[-1])


def count_words(n, one, many):
    return "%d %s" % (n, one if n == 1 else many)


def who_reviewed(level, model, second):
    """The last line of the comment: who read the change, and what nobody looked at."""
    if level == "light":
        return ("by one code reviewer on %s, who did not write the change, with the floor guard (the light "
                "depth). No one audited its security apart or compared each promised behaviour with a test" % model)
    text = "by a code reviewer, a security auditor and a coverage reviewer on %s, none of which wrote the change" % model
    if second:
        text += ". A second code reviewer, on %s, %s" % (
            second["model"], "would approve it" if second["verdict"] == "approve" else "asks for changes too"
            if second["agrees"] else "asks for changes")
    return text


def comment(head, verdict, findings, uncovered, model, level="standard", second=None):
    must = [f for f in findings if ORDER[f["severity"]] <= 1 and not is_floor(f)]
    floor = [f for f in findings if is_floor(f)]
    optional = [f for f in findings if f["severity"] == "Optional"]
    nits = [f for f in findings if f["severity"] == "Nit"]
    out = [MARK % head, ""]
    if verdict == "approve":
        out += ["## Review: approved", "",
                "This change can merge. No reviewer found a problem that must be fixed first, the "
                "quality bar holds%s." % ("" if level == "light" else
                                          ", and every behaviour the change promises has a test")]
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
    out += ["", "---", "Reviewed at commit `%s` %s. This review never merges the change; a person merges "
            "it." % (head[:12], who_reviewed(level, model, second)), ""]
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
    if head in posted:
        return {"ok": True, "posted": False, "reason": "the verdict for commit %s is already on the "
                "pull request" % head[:12], "pr": posted[head].get("pr")}
    code, out, err = comment_pr(platform, pr, comment_text, run)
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
    try:
        level = depths.of(depths.load(ns.depth_file))
    except depths.BadDepth as exc:
        raise Missing(str(exc))
    found = from_reviewer(load(ns.code, "code reviewer"), "code-reviewer")
    first, second = list(found), None
    if level == "deep":
        if not ns.second_model or ns.second_model in (ns.reviewer_model, ns.builder_model):
            raise Missing("the second code reviewer needs a model of its own, and it ran on %s"
                          % (ns.second_model or "no model that was named"))
        more = from_reviewer(load(ns.second, "second code reviewer"), "second-reviewer")
        second = {"model": ns.second_model, "verdict": decide(more, [])[0],
                  "agrees": decide(more, [])[0] == decide(first, [])[0]}
        found += more
    cov = None
    if level != "light":
        found += from_security(load(ns.security, "security auditor"))
        cov = load(ns.coverage, "coverage reviewer")
        found += from_reviewer(cov, "coverage-reviewer")
    found += from_floor(load(ns.floor, "floor guard"), ns.floor_exit)
    found += from_quality(load(ns.quality, "mechanical scan"))
    claimed = [c.strip() for c in (ns.criteria or "").split(",") if c.strip()]
    uncovered = coverage(cov, claimed) if cov is not None else []
    findings = merge(found)
    verdict, reasons = decide(findings, uncovered)
    counts = {k: sum(1 for f in findings if f["severity"] == k) for k in ORDER}
    result = {"ok": True, "verdict": verdict, "reasons": reasons, "head": ns.head, "depth": level, "second": second,
              "reviewer_model": ns.reviewer_model, "counts": counts, "uncovered": uncovered,
              "findings": findings}
    with open(ns.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    with open(ns.comment_out, "w", encoding="utf-8") as fh:
        fh.write(comment(ns.head, verdict, findings, uncovered, ns.reviewer_model or "the reviewer model",
                         level, second))
    return {"ok": True, "verdict": verdict, "reasons": reasons, "counts": counts,
            "uncovered": uncovered, "review": ns.out, "comment": ns.comment_out}


def main(argv=None, run=tracker.default_run):
    ap = argparse.ArgumentParser(description="Merge the findings, decide, write and post the review.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("models")
    m.add_argument("--reviewer", required=True)
    m.add_argument("--builder", required=True)
    m.add_argument("--second", default="")
    g = sub.add_parser("merge")
    for name in ("code", "floor", "quality", "out", "comment-out", "head"):
        g.add_argument("--" + name, required=True)
    for name in ("security", "coverage", "second", "second-model", "depth-file"):
        g.add_argument("--" + name, default="")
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
    result = post(text, ns.head, ns.pr, ns.status, tracker.read_config(ns.config)["platform"], run)
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
