#!/usr/bin/env python3
"""Give one verdict per lens and overall, write the comment, post it, and record the run (S8, S9, S10, S12).

Usage:
    verdict.py collect --plan lens-plan.json [--functional eval-result.json] [--own-tests own-tests.json]
                       [--audit performance=audit-performance.json ...] --issue 42
                       --out verdict.json --comment comment.md
    verdict.py post    --comment comment.md --issue 42 --branch feature/42-x --stop on|off
                       [--reply "<the person's words>"] [--pr N] [--issue-dir <I>] [--config .garura/core/config.yaml]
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
  own-tests      what own_tests.py says: the project's own test suite, run once when nothing else was checked (S18).
A lens whose auditor answer cannot be read is incomplete. Overall: fail when any lens fails; else
incomplete when any lens is incomplete or the planned functional lens was skipped (one a person
turned off is not waited for); else pass when
any lens passed; else skipped.

A pass is a pass for what was checked and nothing more: under the table the comment says in plain words what
was checked and what was not, a lens that is not in the plan included, and its heading says "for what was
checked" when something was left out (S16).

The comment names each failing scenario by its criterion id and the page line, and the failed
step in plain words (what the step does and what was seen, never the expected value), and points
to /fix-work (S8). `post` with --issue-dir also keeps the whole verdict in the status file. It refuses to post while the person's stop is on and their reply is not a
plain yes (S10); it posts one comment on the open pull request of the branch, else on the issue,
through the shared tracker client (`_shared/tracker.py`: comment-pr, comment-issue; view-pr to find
the request). Tests pass their own runner and never reach a tracker. Standard library only.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import issue_id  # noqa: E402
import places  # noqa: E402
import tracker  # noqa: E402
import issue_name  # noqa: E402
import where  # noqa: E402

BLOCKING = ("critical", "high")
NOT_PROVEN = ("manual", "potential impact")
YES = {"yes", "y", "approved", "approve", "go", "go ahead", "post", "post it", "yes post it", "ok post it"}
TITLES = {"functional": "Functional (hidden eval)", "performance": "Performance",
          "accessibility": "Accessibility", "security": "Security", "own-tests": "The project's own tests"}
SAYS = {"functional": "what each feature does, by hidden tests the builder never saw", "performance": "speed and size",
        "accessibility": "accessibility", "security": "security",
        "own-tests": "the project's own tests, the ones written with the code, run once"}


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
            "eval runner" if lens == "functional" else "project's own test suite" if lens == "own-tests" else planned.get("agent") or "auditor")
    if lens in ("functional", "own-tests"):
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


def said(verdict):
    """(what was checked, what was not), each in plain words, or None."""
    done = [SAYS[l["lens"]] for l in verdict["lenses"] if l["verdict"] in ("pass", "fail")]
    short = ", and of these only the \"Must never\" lines" if (verdict.get("functional") or {}).get("left_out") else ""
    left = ["%s (%s)" % (SAYS[l["lens"]], l["reason"].rstrip(".")) for l in verdict["lenses"] if l["verdict"] in ("skipped", "incomplete")]
    left += ["%s (%s)" % (SAYS[n["lens"]], n["why"]) for n in verdict.get("not_planned") or []]
    done = [d + short if d == SAYS["functional"] else d for d in done]
    n = (verdict.get("own_tests") or {}).get("passed")
    if n is not None and (verdict["own_tests"].get("verdict") == "pass"):
        done = ["the project's own tests, %d passed (the ones written with the code, run once)" % n if d == SAYS["own-tests"] else d for d in done]
    return "; ".join(done) or None, "; ".join(left) or None


def comment(issue, verdict, named=None):
    """`named` is what the verdict is of where the code is in a repository of its own, since the comment may stand on that team's request."""
    done, left = said(verdict)
    short = ", for what was checked" if verdict["overall"] == "pass" and left else ""
    out = ["## QA verdict for %s: %s%s" % (named or issue_id.shown(issue), verdict["overall"], short), "",
           "| Lens | Verdict | Why |", "|---|---|---|"]
    for l in verdict["lenses"]:
        out.append("| %s | %s | %s |" % (TITLES[l["lens"]], l["verdict"], l["reason"].replace("|", "/")))
    out += ["", "**Checked:** %s." % (done or "nothing")] + (["**Not checked:** %s." % left] if left else [])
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
    own = verdict.get("own_tests") or {}
    if own.get("verdict") == "fail":
        out += ["", "### The project's own tests fail", "", "`%s` says:" % own.get("command"), "", "```", own.get("tail") or "(nothing)", "```"]
    audits_failed = [l for l in verdict["lenses"] if l["lens"] != "functional" and l["verdict"] == "fail"]
    if fixable or audits_failed:
        out += ["", "Next: run `/fix-work%s` for each failed criterion, each failed test and each Critical or High finding above, "
                "then `/validate-work` again." % ("" if named else " " + issue_id.shown(issue))]
    return "\n".join(out) + "\n"


def result_of(path, plan):
    """A lens's result, or None when there is none of this run: one older than the plan is of an earlier run."""
    try:
        return read_json(path) if path and os.path.getmtime(path) + 1 >= os.path.getmtime(plan) else None
    except OSError:
        return None


def named_for(issue):
    """The id where it means something to who reads the team's request, else the repository; None in one folder."""
    known = issue_id.of_folder(str(issue).lstrip("#"))
    if known is None or not where.setting("."):
        return None
    place = where.of_run(".", places.issue_dir(known), command="validate-work")
    return issue_name.said(known, ".", place) or place.repository


def collect(args):
    plan = read_json(args.plan) or {"lenses": []}
    audits = {}
    for item in args.audit or []:
        lens, _, path = item.partition("=")
        audits[lens] = result_of(path, args.plan)
    functional = result_of(args.functional, args.plan)
    own = result_of(args.own_tests, args.plan)
    lenses = []
    for planned in plan.get("lenses") or []:
        lens = planned["lens"]
        result = {"functional": functional, "own-tests": own}.get(lens, audits.get(lens))
        v, why = lens_verdict(lens, planned, result)
        entry = {"lens": lens, "verdict": v, "reason": why}
        if lens not in ("functional", "own-tests") and result and planned.get("run", True):
            entry.update(findings=result.get("findings") or [], checks=result.get("checks") or [],
                         mode=result.get("mode"), tools_run=result.get("tools_run") or [])
        lenses.append(entry)
    func_planned = any(p["lens"] == "functional" and not p.get("turned_off") for p in plan.get("lenses") or [])
    verdict = {"issue": args.issue, "overall": overall(lenses, func_planned), "lenses": lenses,
               "functional": functional or {}, "own_tests": own or {}, "not_planned": plan.get("not_planned") or []}
    verdict["checked"], verdict["not_checked"] = said(verdict)
    verdict["comment"] = comment(args.issue, verdict, named_for(args.issue))
    write(args.out, json.dumps(verdict, indent=1) + "\n")
    write(args.comment, verdict["comment"])
    print(json.dumps({"ok": True, "overall": verdict["overall"], "checked": verdict["checked"], "not_checked": verdict["not_checked"],
                      "lenses": {l["lens"]: l["verdict"] for l in lenses}}))
    return 0


# --- posting through the shared tracker client -------------------------------------------------

class AdapterClient:
    """The tracker, through the shared tracker client. Takes a platform name or a read config."""

    def __init__(self, config, run=tracker.default_run):
        config = {"platform": config} if isinstance(config, str) else config
        self.tracker = tracker.Tracker(config, run=run)

    def view_pr(self, branch):
        pr = self.tracker.view_pr(branch)
        return {"number": pr["number"], "open": pr["state"] == "open"} if pr else None

    def _post(self, verb, number, body):
        self.waits = None
        try:
            verb(number, body)
        except tracker.Waiting as exc:
            self.waits = exc.waits()
            return 1, "", str(exc)
        except tracker.HostError as exc:
            return 1, "", str(exc)
        return 0, "", ""

    def comment_pr(self, number, body):
        return self._post(self.tracker.comment_pr, number, body)

    def comment_issue(self, number, body):
        return self._post(self.tracker.comment_issue, number, body)


def plain_yes(reply):
    return " ".join(re.sub(r"[^a-z ]+", " ", (reply or "").lower()).split()) in YES


def keep_overall(issue_dir, body):
    """Keep the whole verdict, and what it did not check, in the local status file, so the sign-off finds
    them with no run record."""
    m = re.search(r"(?m)^## QA verdict for \S+: (\w+)", body)
    left = re.search(r"(?m)^\*\*Not checked:\*\* (.+)$", body)
    path = where.mine(os.path.join(places.path("checkpoint", issue_dir=issue_dir), "validate-work.json"))
    write(path, json.dumps(dict(read_json(path) or {}, overall=m.group(1) if m else None,
                                     not_checked=left.group(1) if left else None)) + "\n")


def post(client, body, issue, branch, stop, reply=None, pr=None):
    if stop == "on" and not plain_yes(reply):
        return {"ok": False, "posted": False, "stop": "asked",
                "reason": "the person's stop is on and the reply is not a plain yes; nothing was posted"}
    target = None
    if pr:
        target = ("pr", int(pr))
    elif branch:
        try:
            found = client.view_pr(branch)
        except tracker.HostError as exc:
            return {"ok": False, "posted": False, "stop": "asked" if stop == "on" else "skipped",
                    "reason": "the host did not say whether a pull request is open: %s" % exc}
        if found and found["open"]:
            target = ("pr", found["number"])
    if target is None and issue_id.of_folder(issue):
        target = ("issue", issue_id.of_folder(issue))
    if target is None:
        return {"ok": False, "posted": False, "stop": "asked" if stop == "on" else "skipped",
                "reason": "no open pull request and no filed issue to post on"}
    code, out, err = (client.comment_pr if target[0] == "pr" else client.comment_issue)(target[1], body)
    if code != 0 and getattr(client, "waits", None):
        return {"ok": False, "posted": False, "on": target[0], "number": target[1], "reason": err, "waits": client.waits}
    if code != 0:
        return {"ok": False, "posted": False, "on": target[0], "number": target[1],
                "reason": "the tracker refused the comment: %s" % (err or out).strip()}
    return {"ok": True, "posted": True, "on": target[0], "number": target[1],
            "stop": "asked" if stop == "on" else "skipped"}


# --- the run record ----------------------------------------------------------------------------

def record(args):
    verdict = read_json(args.verdict) or {}
    posted = read_json(args.posted) if args.posted else None
    lines = ["# validate-work run, %s" % args.time, "",
             "Issue: %s. Overall verdict: %s." % (issue_id.shown(verdict.get("issue", "?")), verdict.get("overall", "?")), "",
             "## What it read", "", args.read or "(not stated)", "", "## Verdict of each lens", ""]
    for l in verdict.get("lenses") or []:
        lines.append("- %s: %s. %s" % (TITLES.get(l["lens"], l["lens"]), l["verdict"], l["reason"]))
    lines += ["", "## Where the verdict went", ""]
    if posted and posted.get("posted"):
        lines.append("Posted as one comment on %s %s. The person's stop was %s." % (
            "the pull request" if posted["on"] == "pr" else "the issue", issue_id.shown(posted["number"]), posted.get("stop")))
    else:
        lines.append("Not posted: %s" % ((posted or {}).get("reason") or "no post was made"))
    left = [l for l in verdict.get("lenses") or [] if l["verdict"] in ("skipped", "incomplete")]
    lines += ["", "## Left open", ""]
    lines += ["- %s: %s" % (TITLES.get(l["lens"], l["lens"]), l["reason"]) for l in left] or ["Nothing."]
    lines += ["", "## The comment", "", verdict.get("comment", "")]
    path = os.path.join(places.path("evidence", issue_dir=args.issue_dir), "validate-work-%s.md" % args.time)
    write(path, "\n".join(lines).rstrip() + "\n")
    write(where.mine(os.path.join(places.path("checkpoint", issue_dir=args.issue_dir), "validate-work.json")),
          json.dumps({"step": "recorded", "run_record": path, "overall": verdict.get("overall"),
                      "not_checked": verdict.get("not_checked")}) + "\n")
    print(json.dumps({"ok": True, "run_record": path}))
    return 0


def main(argv, run=tracker.default_run):
    p = argparse.ArgumentParser(description="The verdict of validate-work.")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect")
    c.add_argument("--plan", required=True)
    c.add_argument("--functional")
    c.add_argument("--own-tests")
    c.add_argument("--audit", action="append")
    c.add_argument("--issue", type=issue_id.typed_text, required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--comment", required=True)
    s = sub.add_parser("post")
    s.add_argument("--comment", required=True)
    s.add_argument("--issue", type=issue_id.typed_text, required=True)
    s.add_argument("--branch")
    s.add_argument("--stop", choices=("on", "off"), required=True)
    s.add_argument("--reply")
    s.add_argument("--pr")
    s.add_argument("--issue-dir")
    s.add_argument("--config", default=".garura/core/config.yaml")
    r = sub.add_parser("record")
    r.add_argument("--verdict", required=True)
    r.add_argument("--issue-dir", required=True)
    r.add_argument("--time", required=True)
    r.add_argument("--read")
    r.add_argument("--posted")
    args = where.own_paths(p.parse_args(argv))
    try:
        if args.cmd == "collect":
            return collect(args)
    except (where.Stop, where.settings.BadSetting) as exc:
        print(json.dumps({"ok": False, "plain": str(exc)}))
        return 2
    if args.cmd == "record":
        return record(args)
    with open(args.comment, encoding="utf-8") as fh:
        body = fh.read()
    if args.issue_dir:
        keep_overall(args.issue_dir, body)
    try:
        place = where.of_run(".", args.issue_dir, command="validate-work") if args.issue_dir and where.setting(".") else None
        client = AdapterClient(where.tracker_config(place) if place else tracker.read_config(args.config), run)
        if place:  # the request the home remembers, and never the one of a branch of the home
            request = where.request_of(place, client.tracker)
            args.branch, args.pr = None, args.pr or (request["number"] if request and request["state"] == "open" else None)
    except (where.Stop, where.settings.BadSetting, tracker.HostError) as exc:
        print(json.dumps({"ok": False, "posted": False, "reason": str(exc)}))
        return 1
    result = post(client, body, args.issue, args.branch, args.stop, args.reply, args.pr)
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
