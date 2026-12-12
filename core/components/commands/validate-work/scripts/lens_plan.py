#!/usr/bin/env python3
"""Decide which lenses of validate-work run, and what each auditor is given (S4, S5, S6, S7, S11).

Usage:
    lens_plan.py --issue-dir .garura/project/issues/42 [--lens functional,performance]
                 [--constraints CONSTRAINTS.md] [--ux design/ux] [--address http://localhost:3000]
                 [--out lens-plan.json]

The lenses are functional, performance, accessibility and security. With no --lens, the plan
holds functional plus every lens that CONSTRAINTS.md's "## Enforced" table has a row for; with
--lens, only the lenses named (S4). For each lens it says whether it runs, and why not:

  functional     runs when the issue's eval folder holds a .feature file; else skipped.
  performance    each Enforced row about speed or size is sorted into a kind of work: web page,
                 API response, start-up or setup, batch job (else "other"). A row runs only when
                 its rule holds a number and its "Checked by" names a command in backticks; a row
                 without either is listed under not_usable with the reason. With no usable row the
                 lens is skipped, never invented (S5, S11).
  accessibility  skipped when design/ux/NO-SURFACE.md says the product has no screen (S6). Else it
                 runs against WCAG 2.2 AA: deep mode with a tool row or a running address, quick
                 mode (reading the source) without.
  security       runs on the running product or the code; the tool rows go to the auditor.

Each lens also gets `gives`, what the command passes its worker, and `never`, what it must never
pass. No auditor is given the eval folder, another lens's findings or the run's notes (S7).

Prints one JSON object; exit 0, or 2 for a lens name it does not know. Standard library only.
"""
import argparse
import json
import os
import re
import sys

LENSES = ("functional", "performance", "accessibility", "security")
AUDITOR = {"performance": "performance-auditor", "accessibility": "accessibility-auditor",
           "security": "security-auditor"}
WORDS = {
    "performance": r"perform|speed|latenc|response time|p9\d|p50|lcp|inp\b|cls\b|web vitals|page load|"
                   r"lighthouse|start-?up|start up|setup time|install time|cold start|batch|throughput|"
                   r"bundle|size-limit|k6\b|records per second|response size|payload",
    "accessibility": r"accessib|a11y|wcag|axe|pa11y",
    "security": r"secur|vulnerab|secret|\bcve|semgrep|gitleaks|osv-scanner|npm audit|pip-audit|bandit|"
                r"trivy|snyk|\bzap\b|sast|dast",
}
KINDS = (
    ("web page", r"lcp|inp\b|cls\b|web vitals|page|lighthouse|bundle|size-limit|first load"),
    ("API response", r"\bapi\b|endpoint|response|latenc|p9\d|p50|request|k6\b|\bwrk\b|\bhey\b"),
    ("start-up or setup", r"start-?up|start up|setup|install|launch|cold start|ready|--help"),
    ("batch job", r"batch|job|records per second|throughput|import|export|memory"),
)
COMMAND = re.compile(r"`([^`]+)`")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def enforced_rows(constraints):
    """The rows of the '## Enforced' table, each as a dict keyed by the lower-case header."""
    if not constraints or not os.path.isfile(constraints):
        return None
    rows, header, inside = [], None, False
    for line in read(constraints).splitlines():
        if line.startswith("## "):
            inside = line[3:].strip().lower().startswith("enforced")
            header = None
            continue
        if not inside or not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
        elif not all(re.match(r"^:?-+:?$", c) for c in cells if c):
            rows.append(dict(zip(header, cells)))
    return rows


def lens_of(row):
    text = " ".join(row.values()).lower()
    return [lens for lens, pat in WORDS.items() if re.search(pat, text)]


def kind_of(row):
    text = " ".join(row.values()).lower()
    for kind, pat in KINDS:
        if re.search(pat, text):
            return kind
    return "other"


def budget(row):
    rule = row.get("rule", "")
    cmd = COMMAND.findall(row.get("checked by", ""))
    out = {"dimension": row.get("dimension", ""), "rule": rule, "why": row.get("why this number", ""),
           "command": cmd[0] if cmd else "", "runs_at": row.get("runs at", "")}
    missing = [w for w, ok in (("number", re.search(r"\d", rule)), ("tool", cmd)) if not ok]
    return out, missing


def plan(issue_dir, lenses=None, constraints="CONSTRAINTS.md", ux="design/ux", address=None):
    rows = enforced_rows(constraints)
    by_lens = {lens: [] for lens in LENSES}
    for row in rows or []:
        for lens in lens_of(row):
            by_lens[lens].append(row)
    eval_dir = os.path.join(issue_dir, "eval")
    wanted = list(lenses) if lenses else ["functional"] + [l for l in LENSES[1:] if by_lens[l]]
    never = [eval_dir, os.path.join(issue_dir, "runs"), os.path.join(issue_dir, "context"),
             os.path.join(issue_dir, "status"), "the other lenses' findings", "the builder's reasoning"]
    out = []
    for lens in LENSES:
        if lens not in wanted:
            continue
        entry = {"lens": lens, "run": True, "reason": "", "agent": AUDITOR.get(lens)}
        if lens == "functional":
            files = [f for f in os.listdir(eval_dir) if f.endswith(".feature")] if os.path.isdir(eval_dir) else []
            if not files:
                entry.update(run=False, reason="this issue has no hidden eval; /shape-work writes it")
            entry.update(mode="script, no agent", gives=[eval_dir, "the project at the branch head"],
                         never=["the builder's reasoning", "the review findings"])
            out.append(entry)
            continue
        entry["never"] = never
        tools = [budget(r)[0] for r in by_lens[lens]]
        if rows is None and lens == "performance":
            entry.update(run=False, reason="there is no CONSTRAINTS.md, so no performance number; /design-tech writes it")
        elif lens == "performance":
            usable, not_usable = [], []
            for r in by_lens[lens]:
                b, missing = budget(r)
                b["kind"] = kind_of(r)
                if missing:
                    not_usable.append(dict(b, why_not="the row has no %s" % " and no ".join(missing)))
                else:
                    usable.append(b)
            entry.update(budgets=usable, not_usable=not_usable, address=address,
                         mode="deep" if usable else "none")
            if not by_lens[lens]:
                entry.update(run=False, reason="CONSTRAINTS.md sets no performance number; /design-tech adds one")
            elif not usable:
                entry.update(run=False, reason="no performance row of CONSTRAINTS.md has both a number and a tool: %s"
                             % "; ".join("%s (%s)" % (n["dimension"], n["why_not"]) for n in not_usable))
        elif lens == "accessibility":
            if os.path.isfile(os.path.join(ux, "NO-SURFACE.md")):
                entry.update(run=False, reason="the product has no screen (design/ux/NO-SURFACE.md)")
            entry.update(bar="WCAG 2.2 AA", tools=[t for t in tools if t["command"]], address=address,
                         mode="deep" if (address or any(t["command"] for t in tools)) else "quick")
        else:
            entry.update(tools=[t for t in tools if t["command"]], address=address,
                         mode="running product" if address else "code")
        gives = ["the code at the branch head", "CONSTRAINTS.md", "design/DESIGN.md"]
        gives += {"accessibility": [ux], "security": ["product/ (the Must never lines)"]}.get(lens, [])
        entry["gives"] = gives + ([address] if address else [])
        out.append(entry)
    return {"ok": True, "lenses": out, "constraints": constraints if rows is not None else None}


def main(argv):
    p = argparse.ArgumentParser(description="Decide which lenses of validate-work run.")
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--lens", default="")
    p.add_argument("--constraints", default="CONSTRAINTS.md")
    p.add_argument("--ux", default="design/ux")
    p.add_argument("--address")
    p.add_argument("--out")
    args = p.parse_args(argv)
    lenses = [l.strip() for l in args.lens.split(",") if l.strip()]
    unknown = [l for l in lenses if l not in LENSES]
    if unknown:
        print(json.dumps({"ok": False, "error": "unknown lens %s; the lenses are %s"
                          % (", ".join(unknown), ", ".join(LENSES))}))
        return 2
    result = plan(args.issue_dir, lenses, args.constraints, args.ux, args.address)
    text = json.dumps(result, indent=1)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
