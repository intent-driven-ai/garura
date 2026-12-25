#!/usr/bin/env python3
"""The parts of a QA run that are no one's judgement: what the auditors handed in, the page the person sees, and the
records committed after the run.

Usage (from the project's root; <I> is the issue's folder, <W> is <I>/context/validate-work):
    python3 lens_run.py reports --issue-dir <I>
    python3 lens_run.py page    --issue-dir <I> --issue <n>
    python3 lens_run.py keep    --issue-dir <I> --issue <n>

reports  Each auditor handed in its findings as one thin JSON form (_shared/handoff.py hand-in), and none saw another's (S7).
         This writes them as the answers verdict.py reads, <W>/audit-<lens>.json: the performance auditor's, the
         accessibility auditor's and the security auditor's. Each answer keeps the time its form was handed in, so a form of an
         earlier run is never read as this one's (S9). A form that says `stopped` gives no answer: its lens is incomplete, and
         `stopped` names the auditor and its reason.
page     The page the person approves before the verdict is posted (S15), written by script from verdict.json, so the command
         writes none: the verdict of each lens and overall, what was checked and what was not, and the links. stop_page.py
         checks it before it is shown.
keep     On the issue's branch, commits what this run changed in the issue's <evidence> folder alone, one commit
         ("docs(runs): validate-work run for #<n>"). On the default branch it commits nothing and says so. A file that looks
         like a secret stops it. Never the status file or <W>.

Each prints one line of JSON. Exit 0 done, 1 refused (a secret), 2 a file cannot be read.

Python 3, standard library only.
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import issue_id  # noqa: E402
import issue_name  # noqa: E402
import places  # noqa: E402
import secret_check  # noqa: E402
import stop_page  # noqa: E402
import tracker  # noqa: E402
import where  # noqa: E402
import open_copy  # noqa: E402

LENS_OF = {"performance-auditor": "performance", "accessibility-auditor": "accessibility", "security-auditor": "security"}
KEPT = ("mode", "tools_run", "checks", "not_checked", "skipped")


def work_of(issue_dir):
    return where.mine(os.path.join(issue_dir, places.in_issue("context"), "validate-work"))


def forms(work):
    try:
        with open(os.path.join(work, "handoffs.json"), encoding="utf-8") as fh:
            return json.load(fh)["forms"]
    except (OSError, ValueError, KeyError):
        return []


def answer_of(form):
    """The answer verdict.py reads, from an auditor's thin form."""
    out = {"lens": LENS_OF[form["role"]], **{k: form[k] for k in KEPT if form.get(k)}}
    out["findings"] = [{k: f[k] for k in ("severity", "where", "what", "breaks", "evidence", "fix", "exploit") if f.get(k)}
                       for f in form.get("findings") or []]
    return out


def reports(issue_dir):
    work, written, stopped, last = work_of(issue_dir), [], [], {}
    for form in forms(work):
        if form["role"] in LENS_OF and form.get("job") == "audit":
            last[form["role"]] = form
    for role, form in last.items():
        if form.get("status") != "done":
            stopped.append({"auditor": role, "says": form.get("says", "")})
            continue
        path = os.path.join(work, "audit-%s.json" % LENS_OF[role])
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(answer_of(form), fh, indent=1)
        os.utime(path, (form["at"], form["at"]))
        written.append(path)
    out = {"ok": True, "written": written, "stopped": stopped}
    if stopped:
        out["plain"] = "; ".join("The %s could not work, so its lens is incomplete: %s" % (s["auditor"].replace("-", " "), s["says"]) for s in stopped)
    return out


def page(issue_dir, issue):
    work = work_of(issue_dir)
    with open(os.path.join(work, "verdict.json"), encoding="utf-8") as fh:
        verdict = json.load(fh)
    rows = ["- %s: %s, %s." % (l["lens"], l["verdict"], (l.get("reason") or "no reason given").rstrip(".")) for l in verdict["lenses"]]
    waiting = stop_page.open_questions(stop_page.default_questions("validate-work", issue_dir))
    lines = ["# Approve: the QA verdict of %s, before it is posted" % issue_id.shown(issue), "", "## What you approve",
             "The checks the builder never saw say: %s. After your yes the verdict goes on the pull request, or on the issue, as one "
             "comment. No code changes." % verdict["overall"], "", *rows, "",
             "Checked: %s." % (verdict.get("checked") or "nothing"), "Not checked: %s." % (verdict.get("not_checked") or "nothing left out"), "",
             "## What changed since last time", "First time.", "", "## Assumptions that matter most", "None.", "", "## Open questions",
             "Also open, each with its proposed answer in the file: %s" % ", ".join(sorted(waiting)) if waiting else "None.", "",
             "## Full files", "- [the comment that will be posted](%s)" % os.path.join(work, "comment.md"),
             "- [the verdict of each lens](%s)" % os.path.join(work, "verdict.json")]
    path = os.path.join(work, "stop-draft.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return {"ok": True, "draft": path, "overall": verdict["overall"]}


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError("git %s: %s" % (" ".join(args), p.stderr.strip()))
    return p.stdout


def checkout(issue_dir, code=None, setup_yes=""):
    """The folder this run checks: the copy the work was done in, else what landed, laid out beside the copies."""
    place = where.of_run(".", issue_dir, code, command="validate-work")
    if not place.apart:
        return {"ok": True, "code": "."}
    try:
        place = where.lay_out(place)
    except where.NeedsYes as ask:
        if not setup_yes or not open_copy.said_yes(setup_yes, ask):
            return {"ok": False, "needs": "setup-yes", "show": str(ask), "plain": str(ask)}
        place = where.lay_out(place)
    return {"ok": True, "code": where.seen(place), "repository": place.repository, "head": git(place.code, "rev-parse", "HEAD").strip()}


def keep_apart(place, issue):
    folder = os.path.join(place.issue_dir, places.in_issue("evidence"))
    files = [os.path.relpath(os.path.join(d, f), place.home) for d, _, names in os.walk(os.path.join(place.home, folder)) for f in names]
    secret = secret_check.refusal(place.home, files)
    if secret:
        return {"ok": False, "committed": False, "plain": secret}
    made = where.commit_home(place, files, "docs(runs): validate-work run%s" % issue_name.run_of(issue, place.home))
    where.gather_in(place)
    return {"ok": True, "committed": bool(made)}


def keep(issue_dir, issue, repo="."):
    here = git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip()
    if here in (tracker.default_branch(repo), "HEAD"):
        return {"ok": True, "committed": False, "plain": "This is the default branch, so the run records are left uncommitted."}
    folder = os.path.join(issue_dir, places.in_issue("evidence"))
    changed = [e[3:] for e in git(repo, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames", "--", folder).split("\0") if len(e) > 3]
    if not changed:
        return {"ok": True, "committed": False}
    secret = secret_check.refusal(repo, changed)
    if secret:
        return {"ok": False, "committed": False, "plain": secret}
    git(repo, "add", "--", *changed)
    git(repo, "commit", "-q", "-m", "docs(runs): validate-work run%s" % issue_name.run_of(issue, repo), "--", *changed)
    return {"ok": True, "committed": True, "files": changed}


def main(argv=None):
    ap = argparse.ArgumentParser(description="What the auditors handed in, the page, and the records of a QA run.")
    ap.add_argument("do", choices=("checkout", "reports", "page", "keep"))
    ap.add_argument("--issue-dir", required=True)
    ap.add_argument("--issue", type=issue_id.typed_text)
    ap.add_argument("--repo", "--code", dest="repo", default=None)
    ap.add_argument("--setup-yes", default="")
    a = ap.parse_args(argv)
    try:
        team = where.of_run(".", a.issue_dir, command="validate-work") if a.do == "keep" else None
        out = checkout(a.issue_dir, a.repo, a.setup_yes) if a.do == "checkout" else keep_apart(where.built(team), a.issue) if team and team.apart else reports(a.issue_dir) if a.do == "reports" else page(a.issue_dir, a.issue) if a.do == "page" else keep(a.issue_dir, a.issue, a.repo or ".")
    except (OSError, ValueError, KeyError, RuntimeError, tracker.Unsupported, where.Stop, places.settings.BadSetting) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc), "plain": str(exc)}))
        return 2
    print(json.dumps(out))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
