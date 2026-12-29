#!/usr/bin/env python3
"""Which finding of the open review is fixed, and whether it may be (S17).

Usage:
    python3 findings.py pick --typed "<what the person typed, as it came>" [--issue <n>] [--repo .] [--config C]
    python3 findings.py together --findings F1,F3 --issue-dir <I> [--repo .] [--config C]
    python3 findings.py take --finding F3 --issue-dir <I> [--kind behaviour|test|bar] [--repo .] [--config C]

pick   reads the last verdict of the pull request of this branch (else of the issue) through
       _shared/review_record.py, and says which of its findings the words name: ids ("--finding F1,F3",
       "fix F2"), "all", words that tell one finding from the others ("the refund is paid twice"), or
       no more than "fix it" or the issue's number, which means every must-fix finding still open.
       Words that name no finding are an ordinary defect: "findings" is empty.
       Refused, with nothing taken: a finding the review does not hold, one already fixed, one a
       person accepted, and an id with no open pull request to look in.
together  several findings are fixed in one go, so they get one analysis, one page and one yes: writes <W>/report.md with
       each of them in the reviewer's words, and <W>/findings.json. Refused as `take` is.
take   writes one finding for the run: <I>/context/fix-work/report.md, what is wrong in the reviewer's
       words, and finding.json beside it, with its place, its suggested fix, the commit the run
       starts from and the one the change started from. It refuses when the checkout is not on the
       pull request's own branch, or holds changes no one committed. After `together` the report and the analysis stay as they
       are, since the yes was given to them; the finding's own parts are cut out of that analysis, and a finding the analysis
       found nothing to fix for is refused with its question.

The kind says how a finding is proved:
    bar         the quality bar was lowered: the floor guard found it
    test        the code is right and no test, or a weak one, guards it
    behaviour   anything else: the product does the wrong thing
--kind changes it, when the analysis shows that the review read it wrongly.

Each prints one line of JSON. pick: {"ok", "pr", "branch", "on_branch", "issue", "findings": [{"id",
"kind", "severity", "what", "place"}], "refused": [{"id", "why"}], "candidates": [...], "nothing_left",
"plain"}. Exit 0 ok, 1 refused, 2 the pull request or git cannot be read.

Python 3, standard library only.
"""
import argparse
import json
import os
import re
import shutil
import sys

from check_analysis import write_parts
from fix_common import ISSUES_DIR, BadInput, bad, changes, emit, folders, git, open_copy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import analysis  # noqa: E402
import issue_id  # noqa: E402
import places  # noqa: E402
import review_record as rr  # noqa: E402
import tracker  # noqa: E402
import where  # noqa: E402

KINDS = ("behaviour", "test", "bar")
ID = re.compile(r"\bF\d+\b", re.I)
# Words that point at the review and say nothing about what is wrong.
POINTERS = set("a all and any both each every everything finding findings fix fixed in is it items last left me must my "
               "now of on open please points pr problem problems pull request review reviews s still that the them "
               "these they this those to up what which with work".split())
SMALL = POINTERS | set("are be but can does for from has have not no or so than then there was were when will".split())
CLEAR = 0.6  # the share of the person's words a finding must hold


def words(text):
    return {w[:-1] if w.endswith("s") and len(w) > 4 else w
            for w in re.findall(r"[a-z][a-z0-9]+", str(text or "").lower()) if w not in SMALL}


def kind_of(f):
    if f.get("move") or "floor-guard" in (f.get("sources") or []):
        return "bar"
    return "test" if f.get("test") or f.get("bare") else "behaviour"


def ask_git(repo):
    """Git as review_record asks it: (exit code, text)."""
    def ask(*args):
        try:
            return 0, git(repo, *args)
        except BadInput as exc:
            return 1, str(exc)
    return ask


def branch_of(repo):
    return git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip()


def in_branch(branch, repo="."):
    """The issue in a branch's name, as text, or None."""
    found = issue_id.of(repo).in_branch(branch, strict=True)
    return None if found is None else str(found)


NOTHING = {"ok": True, "pr": None, "branch": None, "on_branch": False, "issue": None, "findings": [], "refused": [],
           "candidates": [], "nothing_left": False, "plain": "The words name no finding of an open review; this is a defect of its own."}


def nothing_yet(args):
    """With the code apart: True when the issue the words or the session name has no copy, so no request of it is under review."""
    home = args.home or "."
    if not where.setting(home):
        return False
    typed = args.typed or ""
    explicit = "--finding" in typed or bool(ID.search(typed)) and named(typed, None)[2]
    said = issue_id.of(home).typed(typed) or next(iter(issue_id.of(home).named(typed, whole=True)), None)
    args.issue = args.issue or (str(said) if said is not None else None)
    folder = places.issue_dir(args.issue, home)
    if folder.endswith("/_unfiled"):
        if explicit:
            raise BadInput("this session works on no issue yet, so nothing says whose finding that is: type the issue before it")
        return True
    args.issue_dir = folder
    if not where.waits(home, folder):
        if explicit:
            raise BadInput("%s has no work under review here" % issue_id.shown(args.issue or folder.rsplit("/", 1)[1]))
        return True
    place = where.of_run(home, folder, args.code)
    if not place.code:  # cleared, or on another machine, while its request may be open: the copy is made again on the same branch
        open_copy(place, where.record(place)["branch"], args.setup_yes)
    return False


def open_pr(client, branch, issue, place=None):
    """The open pull request of this branch, else of the issue, or None. With the code apart the home's record names it."""
    if place is not None and place.apart:
        pr = where.request_of(place, client) or client.view_pr(branch)
        return pr if pr and pr["state"] == "open" else None
    here = in_branch(branch)
    pr = client.view_pr(branch) if here and issue in (None, here) else None
    if not pr or pr["state"] != "open":
        issue = issue or here
        own = re.compile(r"^[a-z]+/%s-" % re.escape(str(issue)))  # one that only names the issue is other work
        found = [p for p in (client.find_prs(issue=issue) if issue else []) if p["state"] == "open" and own.match(p["head"] or "")]
        pr = client.view_pr(found[0]["number"]) if found else None
    return pr


class Review:
    """The last verdict of one pull request, and what became of each finding since."""

    def __init__(self, pr, repo, issue_dir):
        team = where.place_apart(repo)
        self.pr, self.last = pr, rr.newest_review(pr.get("comments"))
        data = (self.last or {}).get("data") or {}
        self.findings = {f["id"]: f for f in data.get("findings") or []}
        self.last_id = data.get("last_id") or 0
        self.accepted = rr.standing(rr.acceptances(pr.get("comments"), issue_dir, repository=team and team.repository), pr["number"])
        self.fixed = rr.fixed_since(ask_git(repo), self.last["sha"], pr["head"]) if self.last else {}
        self.left = [f["id"] for f in rr.must_fix(self.last) if f["id"] not in self.accepted and f["id"] not in self.fixed]

    def why_not(self, fid):
        """Why the finding cannot be fixed now, or None."""
        if fid not in self.findings:
            if int(fid[1:]) <= self.last_id:
                return "the last review no longer holds it, so it is already fixed"
            return "the last review holds no such finding; it holds %s" % (", ".join(self.findings) or "none")
        if fid in self.fixed:
            return "commit %s already fixed it; /review-work checks it next" % self.fixed[fid]
        if fid in self.accepted:
            row = self.accepted[fid]
            return "%s accepted it as it is, because %s" % (row.get("by"), str(row.get("why")).rstrip(". "))
        return None


def named(typed, review):
    """(ids the words name, ids that tie, do the words speak of the review alone)."""
    ids = list(dict.fromkeys(i.upper() for i in ID.findall(typed)))
    rest = set(re.findall(r"[a-z]+", ID.sub(" ", typed).lower())) - POINTERS
    if "--finding" in typed or not rest:
        if ids:
            return ids, [], True
        return (list(review.left) if review else []), [], True
    if not review:
        return [], [], False
    ids = [i for i in ids if i in review.findings or int(i[1:]) <= review.last_id]
    if ids:
        return ids, [], True
    said = words(typed)
    score = {}
    for fid, f in review.findings.items():
        both = said & words("%s %s" % (f.get("what"), f.get("criterion")))
        if len(both) >= 2 and len(both) >= CLEAR * len(said):
            score[fid] = len(both)
    best = [fid for fid, n in score.items() if n == max(score.values())]
    return (best, [], True) if len(best) == 1 else ([], best, bool(best))


def row(f):
    return {"id": f["id"], "kind": kind_of(f), "severity": f.get("severity"), "what": f.get("what"), "place": rr.place(f)}


def pick(args, client):
    typed = args.typed or ""
    ids = issue_id.of(args.home)
    said = ids.typed(typed) or next(iter(ids.named(typed, whole=True)), None)
    issue = args.issue or (str(said) if said else None)
    out = dict(NOTHING, issue=issue)
    branch = branch_of(args.repo)
    explicit = "--finding" in typed or bool(ID.search(typed)) and named(typed, None)[2]
    try:
        pr = open_pr(client, branch, issue, args.place)
    except (tracker.HostError, tracker.Unsupported) as exc:
        if explicit:
            raise
        return dict(out, plain=out["plain"] + " The pull request could not be read: %s." % str(exc)[:160])
    here = args.place.issue if args.place.apart else in_branch((pr or {}).get("head") or branch, args.repo)
    folder = os.path.join(args.home, ".garura/project/issues", str(issue or here or "_unfiled"))
    review = Review(pr, args.repo, folder) if pr else None
    if not review or not review.last or not review.last["data"]:
        if explicit:
            return dict(out, ok=False, plain="There is no finding to fix: %s." % (
                "no pull request of this work is open" if not pr else "its review holds no findings with ids; run /review-work first"))
        return out
    ids, ties, about = named(typed, review)
    out.update(pr=pr["number"], branch=pr["head"], on_branch=branch == pr["head"])
    if here:
        out["issue"] = here
    if ties:
        return dict(out, ok=False, candidates=[row(review.findings[i]) for i in ties],
                    plain="The words fit %s; say which one." % " and ".join(ties))
    if about and not ids:
        done = " %s was fixed since; /review-work checks it next." % ", ".join(review.fixed) if review.fixed else ""
        return dict(out, nothing_left=True, plain="The last review leaves nothing that must be fixed." + done)
    if not ids:
        return out
    out["refused"] = [{"id": i, "why": why} for i, why in ((i, review.why_not(i)) for i in ids) if why]
    out["findings"] = [row(review.findings[i]) for i in ids if not review.why_not(i)]
    if out["refused"]:
        return dict(out, ok=False, plain="Nothing was started. " + " ".join(
            "%s: %s." % (r["id"], r["why"]) for r in out["refused"]) + (
                " %s can be fixed." % ", ".join(f["id"] for f in out["findings"]) if out["findings"] else ""))
    out["plain"] = "From the review of pull request #%s: %s." % (pr["number"], "; ".join(
        "%s, %s" % (f["id"], str(f["what"]).rstrip(".")) for f in out["findings"]))
    return out


def merge_base(repo, base, remote="origin"):
    for ref in ("refs/remotes/%s/%s" % (remote, base), base):
        try:
            return git(repo, "merge-base", ref, "HEAD").strip()
        except BadInput:
            continue
    raise BadInput("the base branch %s cannot be found, here or on the remote" % base)


OF_A_REVIEW = re.compile(r"# F\d+.*, from the review of pull request ")


def keep_the_defect(work):
    """The defect as it was reported and its analysis, before a finding takes their place: the next review still holds the fix to them."""
    try:
        with open(os.path.join(work, "report.md"), encoding="utf-8") as fh:
            if OF_A_REVIEW.match(fh.read()):
                return
    except OSError:
        return
    for name, kept in (("report.md", "defect.md"), ("analysis.json", "defect-analysis.json")):
        if os.path.isfile(os.path.join(work, name)):
            shutil.copyfile(os.path.join(work, name), os.path.join(work, kept))


def under_review(args, client):
    """The open review of the branch the checkout is on, or a refusal."""
    branch = branch_of(args.repo)
    pr = open_pr(client, branch, None, args.place)
    if not pr or pr["head"] != branch:
        raise BadInput("the checkout is on %s, which has no open pull request; switch to the pull request's own branch" % branch)
    dirty = [p for p in changes(args.repo, "HEAD") if not p.startswith(ISSUES_DIR)]
    if dirty and not getattr(args, "kind", None):  # with --kind the run is under way, and its test may be there
        return pr, None, {"ok": False, "plain": "A fix starts clean, and these files have changes no one committed: %s." % ", ".join(dirty[:8])}
    return pr, Review(pr, args.repo, args.issue_dir), None


def work_of(args):
    work = where.mine(os.path.join(args.issue_dir, "context", "fix-work"), args.home)
    os.makedirs(work, exist_ok=True)
    return work


def said(f, number, head="#"):
    return "%s %s (%s), from the review of pull request #%s\n\n%s\n%s" % (
        head, f["id"], f.get("severity"), number, f.get("what"), "\nIt is about: %s\n" % f["criterion"] if f.get("criterion") else "")


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
        fh.write("\n")


def together(args, client):
    pr, review, refused = under_review(args, client)
    if refused:
        return refused
    ids = list(dict.fromkeys(i.upper() for i in ID.findall(args.findings)))
    why = ["%s: %s" % (i, review.why_not(i)) for i in ids if review.why_not(i)]
    if why or not ids:
        return {"ok": False, "plain": "Nothing was started. %s." % ("; ".join(why) or "No finding is named")}
    found, work = [review.findings[i] for i in ids], work_of(args)
    keep_the_defect(work)
    for name in ("finding.json", "analysis.json", "approach.md", "answer.json"):  # what an earlier run left is about something else
        if os.path.exists(os.path.join(work, name)):
            os.remove(os.path.join(work, name))
    with open(os.path.join(work, "report.md"), "w", encoding="utf-8") as fh:
        fh.write("# %s, from the review of pull request #%s\n\nThese findings are fixed together: one analysis covers them all.\n\n" % (", ".join(ids), pr["number"])
                 + "\n".join(said(f, pr["number"], "##") for f in found))
    rows = [dict(row(f), kind=kind_of(f), fix=f.get("fix")) for f in found]
    write_json(os.path.join(work, "findings.json"), {"pr": pr["number"], "findings": rows})
    return {"ok": True, "findings": rows, "alone": len(rows) == 1 or all(r["kind"] == "bar" for r in rows)}


def its_own(work, fid):
    """(the analysis that covers this finding and others, its item), when the run began with `together`; else (None, None)."""
    if fid not in [f.get("id") for f in (read_json(os.path.join(work, "findings.json")) or {}).get("findings") or []]:
        return None, None
    a = read_json(os.path.join(work, "analysis.json")) or {}
    return a, next((i for i in a.get("items") or [] if isinstance(i, dict) and i.get("finding") == fid), None)


STOPPED = ("new_need", "cannot_reproduce", "needs_decision", "needs_design")


def take(args, client):
    fid, branch = args.finding.strip().upper(), branch_of(args.repo)
    pr, review, refused = under_review(args, client)
    if refused:
        return refused
    why = review.why_not(fid)
    if why:
        return {"ok": False, "plain": "%s: %s." % (fid, why)}
    f = review.findings[fid]
    data = {k: f.get(k) for k in ("id", "severity", "file", "line", "what", "fix", "criterion", "move", "sources")}
    data.update(kind=args.kind or kind_of(f), pr=pr["number"], branch=branch, reviewed=review.last["sha"],
                start_head=git(args.repo, "rev-parse", "HEAD").strip(), base=merge_base(args.repo, pr["base"], where.remote_of(args.place)))
    work = work_of(args)
    a, item = its_own(work, fid)
    if a and not item:
        return {"ok": False, "plain": "The analysis of these findings holds nothing on %s." % fid}
    if item and item.get("outcome") in STOPPED:
        stop = item.get("stop") or {}
        return {"ok": False, "outcome": item["outcome"], "plain": "%s is not fixed: %s" % (fid, stop.get("question") or stop.get("reason") or item.get("new_need") or item.get("summary"))}
    if item:
        data["kind"] = args.kind or {"test": "test", "bar": "bar"}.get(item.get("outcome"), "behaviour")
        if item.get("outcome") != "bar":
            write_parts(os.path.join(work, "parts"), *analysis.cut_parts(a, fid))
    else:
        keep_the_defect(work)
        with open(os.path.join(work, "report.md"), "w", encoding="utf-8") as fh:
            fh.write(said(f, pr["number"]))
    write_json(os.path.join(work, "finding.json"), data)
    return dict(data, ok=True)


def main(argv=None, client=None):
    p = argparse.ArgumentParser(description="Which finding of the open review is fixed.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("pick")
    s.add_argument("--typed", default="")
    s.add_argument("--issue", type=issue_id.typed_text)
    s.add_argument("--setup-yes", default="")
    g = sub.add_parser("together")
    g.add_argument("--findings", required=True)
    g.add_argument("--issue-dir", required=True)
    t = sub.add_parser("take")
    t.add_argument("--finding", required=True)
    t.add_argument("--issue-dir", required=True)
    t.add_argument("--kind", choices=KINDS)
    for s in (s, g, t):
        where.arguments(s, issue=s not in (g, t))
        s.add_argument("--config", default=".garura/core/config.yaml")
    args = p.parse_args(argv)
    refused = where.refuse("fix-work", args.home or ".")
    if refused:
        return emit(refused)
    try:
        if args.cmd == "pick" and nothing_yet(args):
            return emit(dict(NOTHING, issue=args.issue or None))
        folders(args)
        client = client or tracker.Tracker(where.tracker_config(args.place, args.config if not args.place.apart else None))
        return emit({"pick": pick, "together": together, "take": take}[args.cmd](args, client))
    except where.NeedsYes as ask:
        return emit({"ok": False, "needs": "setup-yes", "show": str(ask), "plain": str(ask)})
    except (BadInput, where.Stop, tracker.HostError, tracker.Unsupported) as exc:
        return bad("findings.py", exc)


if __name__ == "__main__":
    sys.exit(main())
