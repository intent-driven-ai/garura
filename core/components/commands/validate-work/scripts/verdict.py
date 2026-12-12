#!/usr/bin/env python3
"""Give one verdict per lens and overall, write the comment, post it, and record the run (S8, S9, S10, S12).

Usage:
    verdict.py collect --plan lens-plan.json [--functional eval-result.json]
                       [--audit performance=audit-performance.json ...] --issue 42
                       --out verdict.json --comment comment.md
    verdict.py post    --comment comment.md --issue 42 --branch feature/42-x --stop on|off
                       [--reply "<the person's words>"] [--pr N] [--config .garura/core/config.yaml]
    verdict.py record  --verdict verdict.json --issue-dir .garura/project/issues/42 --time 20261212-1030
                       [--read "what the run read"] [--posted posted.json]

A lens's verdict is pass, fail, incomplete or skipped, each with its reason (S9):
  functional     the eval runner's own verdict (pass only when every scenario passed and none was
                 untestable).
  performance    fail when a measured check is over its budget (or a measured Critical or High
                 finding); pass when at least one check was measured and none failed; skipped when
                 nothing was measured. A finding marked "potential impact" never fails it.
  accessibility  fail on a Critical or High finding that is not marked manual or potential impact.
  security       the same rule.
A lens whose auditor answer cannot be read is incomplete. Overall: fail when any lens fails; else
incomplete when any lens is incomplete or the planned functional lens was skipped; else pass when
any lens passed; else skipped.

The comment names each failing scenario by its criterion id and the page line, and the failed
step in plain words (what the step does and what was seen, never the expected value), and points
to /fix-work (S8). `post` refuses to post while the person's stop is on and their reply is not a
plain yes (S10); it posts one comment on the open pull request of the branch, else on the issue,
through the platform adapter's verbs (comment-pr, comment-issue; view-pr to find the request).
Tests pass their own client and never reach a tracker. Standard library only.
"""
import argparse
import json
import os
import re
import subprocess
import sys

BLOCKING = ("critical", "high")
NOT_PROVEN = ("manual", "potential impact")
YES = {"yes", "y", "approved", "approve", "go", "go ahead", "post", "post it", "yes post it", "ok post it"}
TITLES = {"functional": "Functional (hidden eval)", "performance": "Performance",
          "accessibility": "Accessibility", "security": "Security"}


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def write(path, text):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


# --- the verdict of each lens ------------------------------------------------------------------

def blocking(findings):
    return [f for f in findings or [] if str(f.get("severity", "")).lower() in BLOCKING
            and str(f.get("evidence", "")).lower() not in NOT_PROVEN]


def lens_verdict(lens, planned, result):
    if not planned.get("run", True):
        return "skipped", planned.get("reason") or "not planned"
    if result is None:
        return "incomplete", "the %s gave no answer that could be read" % (
            "eval runner" if lens == "functional" else planned.get("agent") or "auditor")
    if lens == "functional":
        return result.get("verdict", "incomplete"), result.get("reason", "")
    if result.get("skipped"):
        return "skipped", str(result["skipped"])
    stop = blocking(result.get("findings"))
    if lens == "performance":
        checks = result.get("checks") or []
        over = [c for c in checks if str(c.get("status", "")).lower() == "fail"]
        measured = [c for c in checks if str(c.get("status", "")).lower() in ("pass", "fail")]
        if over or stop:
            return "fail", "; ".join("%s is %s against a budget of %s" % (c.get("what"), c.get("value"), c.get("budget"))
                                     for c in over) or "%d measured finding(s) at Critical or High" % len(stop)
        if not measured:
            why = "; ".join("%s: %s" % (n.get("what"), n.get("why")) for n in result.get("not_checked") or [])
            return "skipped", "nothing was measured" + (" (%s)" % why if why else "")
        return "pass", "%d check(s) measured, all within budget" % len(measured)
    if stop:
        return "fail", "%d finding(s) at Critical or High" % len(stop)
    return "pass", "no Critical or High finding (%s mode)" % result.get("mode", "unstated")


def overall(lenses, functional_planned):
    status = [l["verdict"] for l in lenses]
    if "fail" in status:
        return "fail"
    func = [l for l in lenses if l["lens"] == "functional"]
    if "incomplete" in status or (functional_planned and func and func[0]["verdict"] == "skipped"):
        return "incomplete"
    return "pass" if "pass" in status else "skipped"


# --- the comment -------------------------------------------------------------------------------

def scenario_line(s):
    ids = ", ".join("`%s`" % c for c in s.get("criteria") or []) or "(no criterion tag)"
    line = next((l for l in s.get("lines") or [] if l), "")
    page = ' "%s"' % line if line else ""
    st = s.get("failed_step") or {}
    if st.get("kind") in ("not-in-library", "no-runner"):
        return "- %s%s: the eval needs a person, because step %s of %s was not run: %s." % (
            ids, page, st.get("n"), st.get("of"), st.get("plain"))
    return "- %s%s: step %s of %s (%s) failed: %s." % (
        ids, page, st.get("n"), st.get("of"), st.get("plain"), st.get("seen"))


def finding_line(f):
    where = f.get("where") or "no single place"
    ev = f.get("evidence") or "not stated"
    return "- %s at %s: %s Fix: %s (%s)" % (f.get("severity", "?"), where, (f.get("what") or "").rstrip(".") + ".",
                                           f.get("fix") or "none given", ev)


def comment(issue, verdict):
    out = ["## QA verdict for #%s: %s" % (issue, verdict["overall"]), "",
           "| Lens | Verdict | Why |", "|---|---|---|"]
    for l in verdict["lenses"]:
        out.append("| %s | %s | %s |" % (TITLES[l["lens"]], l["verdict"], l["reason"].replace("|", "/")))
    func = verdict.get("functional") or {}
    failed = [s for s in func.get("scenarios") or [] if s.get("status") == "failed"]
    fixable = [s for s in failed if (s.get("failed_step") or {}).get("kind") == "failed"]
    if failed:
        out += ["", "### Scenarios of the hidden eval that failed", ""] + [scenario_line(s) for s in failed]
    untestable = func.get("untestable") or []
    if untestable:
        out += ["", "### Not checked: these criteria could not be run", ""]
        out += ["- `%s`: %s" % (u["id"], u["reason"]) for u in untestable]
    for l in verdict["lenses"]:
        found = sorted(l.get("findings") or [], key=lambda f: ["critical", "high", "medium", "low", "info"].index(
            str(f.get("severity", "info")).lower()) if str(f.get("severity", "info")).lower() in
            ("critical", "high", "medium", "low", "info") else 5)
        if found:
            out += ["", "### %s findings, worst first" % TITLES[l["lens"]], ""] + [finding_line(f) for f in found]
    audits_failed = [l for l in verdict["lenses"] if l["lens"] != "functional" and l["verdict"] == "fail"]
    if fixable or audits_failed:
        out += ["", "Next: run `/fix-work #%s` for each failed criterion and each Critical or High finding above, "
                "then `/validate-work` again." % issue]
    return "\n".join(out) + "\n"


def collect(args):
    plan = read_json(args.plan) or {"lenses": []}
    audits = {}
    for item in args.audit or []:
        lens, _, path = item.partition("=")
        audits[lens] = read_json(path)
    functional = read_json(args.functional) if args.functional else None
    lenses = []
    for planned in plan.get("lenses") or []:
        lens = planned["lens"]
        result = functional if lens == "functional" else audits.get(lens)
        v, why = lens_verdict(lens, planned, result)
        entry = {"lens": lens, "verdict": v, "reason": why}
        if lens != "functional" and result and planned.get("run", True):
            entry.update(findings=result.get("findings") or [], checks=result.get("checks") or [],
                         mode=result.get("mode"), tools_run=result.get("tools_run") or [])
        lenses.append(entry)
    func_planned = any(p["lens"] == "functional" for p in plan.get("lenses") or [])
    verdict = {"issue": args.issue, "overall": overall(lenses, func_planned), "lenses": lenses,
               "functional": functional or {}}
    verdict["comment"] = comment(args.issue, verdict)
    write(args.out, json.dumps(verdict, indent=1) + "\n")
    write(args.comment, verdict["comment"])
    print(json.dumps({"ok": True, "overall": verdict["overall"],
                      "lenses": {l["lens"]: l["verdict"] for l in lenses}}))
    return 0


# --- posting through the platform adapter's verbs ----------------------------------------------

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


class AdapterClient:
    """The tracker, through the adapter's verbs. `run` is injected so tests mock it."""

    def __init__(self, platform, run=default_run):
        self.platform, self.run = platform, run

    def view_pr(self, branch):              # verb: view-pr
        argv = (["gh", "pr", "view", branch, "--json", "number,state,url"] if self.platform == "github"
                else ["glab", "mr", "view", branch, "--output", "json"])
        code, out, _err = self.run(argv)
        if code != 0 or not out.strip():
            return None
        pr = json.loads(out)
        state = str(pr.get("state", "")).lower()
        return {"number": pr.get("number", pr.get("iid")), "open": state in ("open", "opened")}

    def comment_pr(self, number, body):     # verb: comment-pr
        argv = (["gh", "pr", "comment", str(number), "--body", body] if self.platform == "github"
                else ["glab", "mr", "note", str(number), "--message", body])
        return self.run(argv)

    def comment_issue(self, number, body):  # verb: comment-issue
        argv = (["gh", "issue", "comment", str(number), "--body", body] if self.platform == "github"
                else ["glab", "issue", "note", str(number), "--message", body])
        return self.run(argv)


def plain_yes(reply):
    return " ".join(re.sub(r"[^a-z ]+", " ", (reply or "").lower()).split()) in YES


def post(client, body, issue, branch, stop, reply=None, pr=None):
    if stop == "on" and not plain_yes(reply):
        return {"ok": False, "posted": False, "stop": "asked",
                "reason": "the person's stop is on and the reply is not a plain yes; nothing was posted"}
    target = None
    if pr:
        target = ("pr", int(pr))
    elif branch:
        found = client.view_pr(branch)
        if found and found["open"]:
            target = ("pr", found["number"])
    if target is None and str(issue).isdigit():
        target = ("issue", int(issue))
    if target is None:
        return {"ok": False, "posted": False, "stop": "asked" if stop == "on" else "skipped",
                "reason": "no open pull request and no filed issue to post on"}
    code, out, err = (client.comment_pr if target[0] == "pr" else client.comment_issue)(target[1], body)
    if code != 0:
        return {"ok": False, "posted": False, "on": target[0], "number": target[1],
                "reason": "the adapter's verb failed: %s" % (err or out).strip()}
    return {"ok": True, "posted": True, "on": target[0], "number": target[1],
            "stop": "asked" if stop == "on" else "skipped"}


# --- the run record ----------------------------------------------------------------------------

def record(args):
    verdict = read_json(args.verdict) or {}
    posted = read_json(args.posted) if args.posted else None
    lines = ["# validate-work run, %s" % args.time, "",
             "Issue: #%s. Overall verdict: %s." % (verdict.get("issue", "?"), verdict.get("overall", "?")), "",
             "## What it read", "", args.read or "(not stated)", "", "## Verdict of each lens", ""]
    for l in verdict.get("lenses") or []:
        lines.append("- %s: %s. %s" % (TITLES.get(l["lens"], l["lens"]), l["verdict"], l["reason"]))
    lines += ["", "## Where the verdict went", ""]
    if posted and posted.get("posted"):
        lines.append("Posted as one comment on %s #%s. The person's stop was %s." % (
            "the pull request" if posted["on"] == "pr" else "the issue", posted["number"], posted.get("stop")))
    else:
        lines.append("Not posted: %s" % ((posted or {}).get("reason") or "no post was made"))
    left = [l for l in verdict.get("lenses") or [] if l["verdict"] in ("skipped", "incomplete")]
    lines += ["", "## Left open", ""]
    lines += ["- %s: %s" % (TITLES.get(l["lens"], l["lens"]), l["reason"]) for l in left] or ["Nothing."]
    lines += ["", "## The comment", "", verdict.get("comment", "")]
    path = os.path.join(args.issue_dir, "runs", "validate-work-%s.md" % args.time)
    write(path, "\n".join(lines).rstrip() + "\n")
    write(os.path.join(args.issue_dir, "status", "validate-work.json"),
          json.dumps({"step": "done", "run_record": path, "overall": verdict.get("overall")}) + "\n")
    print(json.dumps({"ok": True, "run_record": path}))
    return 0


def main(argv, run=default_run):
    p = argparse.ArgumentParser(description="The verdict of validate-work.")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect")
    c.add_argument("--plan", required=True)
    c.add_argument("--functional")
    c.add_argument("--audit", action="append")
    c.add_argument("--issue", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--comment", required=True)
    s = sub.add_parser("post")
    s.add_argument("--comment", required=True)
    s.add_argument("--issue", required=True)
    s.add_argument("--branch")
    s.add_argument("--stop", choices=("on", "off"), required=True)
    s.add_argument("--reply")
    s.add_argument("--pr")
    s.add_argument("--config", default=".garura/core/config.yaml")
    r = sub.add_parser("record")
    r.add_argument("--verdict", required=True)
    r.add_argument("--issue-dir", required=True)
    r.add_argument("--time", required=True)
    r.add_argument("--read")
    r.add_argument("--posted")
    args = p.parse_args(argv)
    if args.cmd == "collect":
        return collect(args)
    if args.cmd == "record":
        return record(args)
    with open(args.comment, encoding="utf-8") as fh:
        body = fh.read()
    result = post(AdapterClient(platform_of(args.config), run), body, args.issue, args.branch,
                  args.stop, args.reply, args.pr)
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
