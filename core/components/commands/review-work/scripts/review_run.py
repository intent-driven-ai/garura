#!/usr/bin/env python3
"""The parts of a review that are no one's judgement: what the reviewers handed in, the page the person sees, and the
records committed after the run.

Usage (from the project's root; <I> is the issue's folder, <W> is <I>/context/review-work):
    python3 review_run.py open    --issue-dir <I> --title "<title>" --base <base> --body-file <W>/pr-body.md
    python3 review_run.py reports --issue-dir <I>
    python3 review_run.py page    --issue-dir <I> --issue <n>
    python3 review_run.py keep    --issue-dir <I> --issue <n>

open     Pushes the branch and opens its one pull request, or updates the open one, through the open-pr skill's own script,
         which writes <W>/pr.json (S2, S6, S10). It never opens a second one and never merges.
reports  Each reviewer handed in its findings as one thin JSON form (_shared/handoff.py hand-in), and none saw another's.
         This writes them as the reports merge_findings.py reads: <W>/code.json from the code reviewer, <W>/second.json from
         the second code reviewer (its job is `second-review`), <W>/security.json and <W>/coverage.json. Each report keeps the
         time its form was handed in, so a form of an earlier review is never read as this one's (S7). A form that says
         `stopped` gives no report, and `stopped` names the reviewer and its reason: there is no verdict.
page     The page the person approves before the verdict is posted (S13), written by script from review.json, so the command
         writes none: the verdict and why, the worst problems in plain words, what nobody looked at, and the links. stop_page.py
         checks it before it is shown.
keep     Commits what this run changed in the issue's <evidence> and <review> folders alone, one commit
         ("docs(runs): review-work run for #<n>"), and pushes the branch, never with force. A file that looks like a secret
         stops it (_shared/secret_check.py). Nothing changed: nothing is committed.

Each prints one line of JSON. Exit 0 done, 1 refused (a secret), 2 a reviewer stopped or a file cannot be read.

Python 3, standard library only.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import issue_id  # noqa: E402
import issue_name  # noqa: E402
import places  # noqa: E402
import secret_check  # noqa: E402
import stop_page  # noqa: E402
import where  # noqa: E402

REPORTS = {("code-reviewer", "review"): "code.json", ("code-reviewer", "second-review"): "second.json",
           ("security-auditor", "review"): "security.json", ("coverage-reviewer", "review"): "coverage.json"}
WHERE = re.compile(r"^(.*?):(\d+)(?:[-:]\d+)?$")
REF = re.compile(r"([\w./-]+\.\w+)(?::|\s+line\s+)(\d+)")
WORST_FIRST = ("Critical", "Required", "Optional", "Nit")


def work_of(issue_dir):
    return where.mine(os.path.join(issue_dir, places.in_issue("context"), "review-work"))


def forms(work):
    try:
        with open(os.path.join(work, "handoffs.json"), encoding="utf-8") as fh:
            return json.load(fh)["forms"]
    except (OSError, ValueError, KeyError):
        return []


def place(where):
    """'src/a.py:12' -> ('src/a.py', 12), and every other place its words name."""
    where = str(where or "").strip()
    m = WHERE.match(where)
    first = (m.group(1), int(m.group(2))) if m and "://" not in where else (where, None)
    return first, [[p, int(n)] for p, n in REF.findall(where)]


def as_finding(item, role):
    (path, line), more = place(item.get("where"))
    out = {"severity": item.get("severity", ""), "what": item["what"], "fix": item.get("fix", ""), "breaks": item.get("breaks", "")}
    if role == "security-auditor":
        out.update(where=item["where"], **{k: item[k] for k in ("exploit", "evidence", "scan") if item.get(k)})
        return out
    out.update(file=path, line=line, places=more[1:] if more and more[0] == [path, line] else more,
               **{k: item[k] for k in ("criterion", "scan") if item.get(k)})
    out["axis" if role == "code-reviewer" else "kind"] = item.get("kind", "")
    return out


def report_of(form):
    """The report merge_findings.py reads, from a reviewer's thin form."""
    role = form["role"]
    out = {"reviewer": role, "findings": [as_finding(f, role) for f in form.get("findings") or []],
           "scan": form.get("scan") or [], "earlier": form.get("earlier") or []}
    if role == "security-auditor":
        out.update(lens="security", not_checked=form.get("not_checked") or [], tools_run=form.get("tools_run") or [])
    if role == "coverage-reviewer":
        out["criteria"] = form.get("criteria") or []
    return out


def reports(issue_dir):
    work, written, stopped = work_of(issue_dir), [], []
    last = {}
    for form in forms(work):
        last[(form["role"], form.get("job"))] = form
    for key, name in REPORTS.items():
        form = last.get(key)
        if not form:
            continue
        if form.get("status") != "done":
            stopped.append({"reviewer": key[0], "says": form.get("says", "")})
            continue
        path = os.path.join(work, name)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(report_of(form), fh, indent=1)
        os.utime(path, (form["at"], form["at"]))
        written.append(path)
    out = {"ok": not stopped, "written": written, "stopped": stopped}
    if stopped:
        out["plain"] = "There is no verdict: %s." % "; ".join("the %s could not review: %s" % (s["reviewer"].replace("-", " "), s["says"]) for s in stopped)
    return out


# --- the page --------------------------------------------------------------------------------------

def found(review):
    """The part of the page with every finding the comment will post, the worst first. It stands apart from what the person
    approves, because a finding may name a file."""
    order = {s: n for n, s in enumerate(WORST_FIRST)}
    out = ["- %s (%s): %s." % (f.get("id", "?"), ", ".join([f["severity"]] + ([f["criterion"]] if f.get("criterion") else [])),
                               stop_page.literal(" ".join(f["what"].split()).rstrip(".")))
           for f in sorted(review["findings"], key=lambda f: order.get(f["severity"], len(order)))]
    if review.get("accepted"):
        out.append("- Accepted by a person earlier, and still owed: %s." % ", ".join(review["accepted"]))
    return ["", "## What the reviewers found", ""] + (out or ["Nothing."])


def page(issue_dir, issue):
    work = work_of(issue_dir)
    with open(os.path.join(work, "review.json"), encoding="utf-8") as fh:
        review = json.load(fh)
    verdict = "asks for changes" if review["verdict"] != "approve" else "approves it"
    lines = ["# Approve: the review of %s, before it is posted" % issue_id.shown(issue), "", "## What you approve",
             "The reviewers, who did not write this change, %s: %s. After your yes the verdict goes on the pull request as one "
             "comment. Nothing is merged." % (verdict, "; ".join(review.get("reasons") or ["nothing must change"]).rstrip("."))]
    nobody = []
    if review.get("quality_guard") == "off":
        nobody.append("nobody checked whether the quality bar was lowered; it stays owed")
    if review.get("depth") == "light":
        nobody.append("one code reviewer read it, and no one compared each promised behaviour with a test" + (
            ", apart from the risky tasks" if review.get("apart") else ""))
    if review.get("uncovered"):
        nobody.append("no test guards %d promised behaviour(s)" % len(review["uncovered"]))
    lines += ["", "Nobody looked at: %s." % "; ".join(nobody) if nobody else "Every reviewer the depth asks for read it."]
    lines += found(review)
    if review.get("round") == "again":
        since = "A second review: fixed %s; still open %s." % (", ".join(review.get("fixed") or []) or "nothing",
                                                                ", ".join(f["id"] for f in review["findings"] if f.get("earlier")) or "nothing")
    else:
        since = "First time."
    lines += ["", "## What changed since last time", since, "", "## Assumptions that matter most", "None.", "", "## Open questions",
              stop_page.open_part(stop_page.default_questions("review-work", issue_dir)), "",
              "## Full files", "- [the comment that will be posted](%s)" % os.path.join(work, "comment.md"),
              "- [every finding, with its place](%s)" % os.path.join(work, "review.json")]
    path = os.path.join(work, "stop-draft.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return {"ok": True, "draft": path, "verdict": review["verdict"]}


# --- the records -----------------------------------------------------------------------------------

def git(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError("git %s: %s" % (" ".join(args), p.stderr.strip()))
    return p.stdout


def pusher():
    for up in (("..", ".."), ("..", "..", "..", "skills")):
        path = os.path.join(HERE, *up, "open-pr", "scripts", "open_pr.py")
        if os.path.isfile(path):
            return os.path.realpath(path)
    raise RuntimeError("the script that pushes a branch is not installed")


def open_pr(issue_dir, title, base, body_file, repo=".", place=None):
    out = os.path.join(work_of(issue_dir), "pr.json")
    p = subprocess.run([sys.executable, pusher(), "open", "--title", title, "--base", base, "--body-file", body_file, "--out", out,
                        *(["--issue-dir", issue_dir] if place else [])], capture_output=True, text=True, cwd=repo)
    said = (p.stdout.strip().splitlines() or ["{}"])[-1]
    try:
        answer = json.loads(said)
    except ValueError:
        answer = {"ok": False, "plain": p.stderr.strip()[-300:] or said}
    answer = dict(answer, ok=p.returncode == 0 and answer.get("ok", True))
    if place and answer["ok"] and answer.get("number"):  # a request may not name its issue, so the home remembers which it is (#1207)
        where.keep(place, request={"number": answer["number"], "url": answer.get("url")})
    return answer


def keep(issue_dir, issue, repo=".", place=None):
    if place:
        folders = [os.path.join(issue_dir, places.in_issue(w)) for w in ("evidence", "review")]
        kept = [os.path.relpath(os.path.join(d, f), repo) for folder in folders for d, _, names in os.walk(os.path.join(repo, folder)) for f in names]
        secret = secret_check.refusal(repo, kept)
        if secret:
            return {"ok": False, "committed": False, "plain": secret}
        made = where.commit_home(place, kept, "docs(runs): review-work run%s" % issue_name.run_of(issue, repo))
        where.leave(place)
        return {"ok": True, "committed": bool(made), "files": kept, "pushed": False}
    folders = [os.path.join(issue_dir, places.in_issue(w)) for w in ("evidence", "review")]
    changed = [e[3:] for e in git(repo, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames", "--", *folders).split("\0") if len(e) > 3]
    if not changed:
        return {"ok": True, "committed": False}
    secret = secret_check.refusal(repo, changed)
    if secret:
        return {"ok": False, "committed": False, "plain": secret}
    git(repo, "add", "--", *changed)
    git(repo, "commit", "-q", "-m", "docs(runs): review-work run%s" % issue_name.run_of(issue, repo), "--", *changed)
    p = subprocess.run([sys.executable, pusher(), "push"], capture_output=True, text=True, cwd=repo)
    said = (p.stdout.strip().splitlines() or ["{}"])[-1]
    return {"ok": True, "committed": True, "files": changed, "pushed": p.returncode == 0, "push": json.loads(said) if said.startswith("{") else said}


def main(argv=None):
    ap = argparse.ArgumentParser(description="What the reviewers handed in, the page, and the records of a review.")
    ap.add_argument("do", choices=("open", "reports", "page", "keep"))
    ap.add_argument("--issue-dir", required=True)
    ap.add_argument("--issue", type=issue_id.typed_text)
    ap.add_argument("--title")
    ap.add_argument("--base")
    ap.add_argument("--body-file")
    where.arguments(ap, issue=False)
    a = ap.parse_args(argv)
    try:
        where.folders(a)
        place = a.place if a.place.apart else None
        out = open_pr(a.issue_dir, a.title, a.base, a.body_file, a.home, place) if a.do == "open" else reports(a.issue_dir) if a.do == "reports" else page(a.issue_dir, a.issue) if a.do == "page" else keep(a.issue_dir, a.issue, a.home, place)
    except (OSError, ValueError, KeyError, RuntimeError, where.Stop, places.settings.BadSetting) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc), "plain": str(exc)}))
        return 2
    print(json.dumps(out))
    return 0 if out["ok"] else 2 if a.do == "reports" else 1


if __name__ == "__main__":
    sys.exit(main())
