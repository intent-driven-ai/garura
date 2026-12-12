#!/usr/bin/env python3
"""Collect what happened in merged work, as numbered evidence a lesson can cite (S1, S10, S11).

Usage:
    python3 collect_lessons_input.py --issue 42 [--pr 17] [--repo .] [--config C] --out lessons-input.json
    python3 collect_lessons_input.py --prs 17,18,20-22 [--repo .] [--config C] --out lessons-input.json

For one issue, the pull request is the --pr typed, else the `pr` in the issue's status files
(merge-work.json, review-work.json), else "pull request #<n>" in its merge-work or review-work run
record. For a range, each pull request is read in turn; one that is not merged is listed and left
out. For each merged pull request it collects:
  - the merged commits (the merge commit's first parent to the merge commit) and their subjects;
  - the tasks of tasks/todo.md as they stood in the merge, done and open;
  - review-work's verdict comments (marked "<!-- review-work:verdict ... -->") and validate-work's
    ("## QA verdict for #n: ...") on the pull request, with their finding lines;
  - the issue's run records: every command's "Noticed but not touching" and "Left open" lists, the
    verdict lines, and each fix-work run whole;
  - the "To set up" items of CONSTRAINTS.md;
  - each doc (README.md, docs/**/*.md, not ADRs or the changelog) that names a file the work
    changed and was not changed with it, judged by commit order the way the practice says: stale
    when the code changed after the doc, "can't tell" when the order cannot be read (S10);
  - whether CHANGELOG.md exists and has an [Unreleased] section.
Every fact becomes an evidence item {id, kind, issue, source, text} (and `path`, `line` when it
comes from a file), so each lesson names the lines it rests on. Nothing is written but --out.
With no merged pull request and no run record, the answer says so: {"empty": true, "plain": ...}
(S11).

Prints one line of JSON. Exit 0 ok (also when empty), 2 when the repository cannot be read.
Python 3, standard library only.
"""
import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import tracker  # noqa: E402

ISSUES = ".garura/project/issues"
CLOSES = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)\b")
BRANCH_ISSUE = re.compile(r"(?:^|/)(\d+)-[^/]*$")
PLAN_ISSUE = re.compile(r"^Issue:\s*#(\d+)", re.M)
RUN_NAME = re.compile(r"^([a-z]+-[a-z]+)-(\d{8}-\d{4,6})\.md$")
REVIEW_MARK = re.compile(r"<!--\s*review-work:verdict\s+(\S+)\s*-->")
QA_HEAD = re.compile(r"^##\s+QA verdict for #\d+:\s*(\w+)", re.M)
ITEM = re.compile(r"^\s*[-*]\s+\[([ xX])\]\s+(.*)$")
TASK_ID = re.compile(r"^(?:\*\*)?(?:Task\s+)?(\d+[a-z]?)(?:\*\*)?\s*[.:)\-—–]?\s+(.*)$", re.I)
TASK_HEAD = re.compile(r"^##\s+Task\s+(\d+[a-z]?)\s*[:.\-—–]?\s*(.*)$", re.I)
LISTS = {"noticed": re.compile(r"(?i)noticed but not touching"), "left-open": re.compile(r"(?i)^#*\s*left open\b")}
VERDICT_LINE = re.compile(r"(?i)(overall verdict|verdict)\s*:")
CODE_SKIP = (".garura/", "tasks/", "docs/", "CHANGELOG.md", "README.md")


class CannotRead(Exception):
    pass


class Collector:
    def __init__(self, repo, client, run=tracker.default_run):
        self.repo, self.client, self.run = repo, client, run
        self.evidence, self.problems = [], []

    # -- plumbing
    def git(self, *args):
        code, out, _ = self.run(["git", "-C", self.repo] + list(args))
        return out if code == 0 else None

    def read(self, rel):
        try:
            with open(os.path.join(self.repo, rel), encoding="utf-8") as fh:
                return fh.read()
        except OSError:
            return None

    def add(self, kind, issue, source, text, path=None, line=None):
        item = {"id": "E%d" % (len(self.evidence) + 1), "kind": kind, "issue": issue,
                "source": source, "text": text.strip()}
        if path:
            item.update(path=path, line=line)
        self.evidence.append(item)
        return item["id"]

    # -- which pull requests
    def pr_of_issue(self, issue):
        folder = os.path.join(ISSUES, str(issue))
        for name in ("merge-work.json", "review-work.json"):
            try:
                data = json.loads(self.read(os.path.join(folder, "status", name)) or "{}")
            except ValueError:
                continue
            if str(data.get("pr", "")).isdigit():
                return int(data["pr"])
        for path in sorted(glob.glob(os.path.join(self.repo, folder, "runs", "*-work-*.md")), reverse=True):
            if os.path.basename(path).split("-")[0] in ("merge", "review"):
                with open(path, encoding="utf-8") as fh:
                    m = re.search(r"(?i)pull request\s+#?(\d+)", fh.read())
                if m:
                    return int(m.group(1))
        return None

    # -- one merged pull request
    def pull_request(self, number, issue_hint=None):
        try:
            pr = self.client.view_pr(number)
        except (tracker.HostError, ValueError) as exc:
            self.problems.append("Pull request #%s could not be read: %s" % (number, exc))
            return None
        if pr is None:
            self.problems.append("Pull request #%s was not found." % number)
            return None
        m = CLOSES.search(pr.get("body") or "") or BRANCH_ISSUE.search(pr.get("head") or "")
        issue = int(m.group(1)) if m else issue_hint
        out = {"number": pr["number"], "title": pr["title"], "state": pr["state"], "issue": issue,
               "head": pr.get("head"), "base": pr.get("base"), "merge_id": pr.get("merge_id"),
               "commits": [], "changed": []}
        if pr["state"] != "merged":
            self.problems.append("Pull request #%s is %s, not merged; it is left out." % (number, pr["state"]))
            return out
        mid = pr.get("merge_id")
        if not mid or self.git("cat-file", "-e", mid + "^{commit}") is None:
            self.problems.append("The merge commit of pull request #%s is not in this clone; pull the base "
                                 "branch and run again." % number)
        else:
            log = self.git("log", "--format=%H%x1f%s%x1e", "%s^1..%s" % (mid, mid)) or ""
            for rec in [r.strip() for r in log.split("\x1e") if r.strip()]:
                sha, subject = rec.split("\x1f", 1)
                out["commits"].append({"sha": sha, "subject": subject})
                self.add("commit", issue, "commit %s" % sha[:12], subject)
            out["changed"] = [p for p in (self.git("diff", "--name-only", mid + "^1", mid) or "").splitlines() if p]
            self.tasks(issue, mid)
        for i, c in enumerate(pr.get("comments") or [], 1):
            self.comment(issue, number, i, c.get("body") or "")
        return out

    def tasks(self, issue, ref):
        plan, todo = self.git("show", ref + ":tasks/plan.md"), self.git("show", ref + ":tasks/todo.md")
        m = PLAN_ISSUE.search(plan or "")
        if not todo or (m and issue and int(m.group(1)) != int(issue)):
            return
        lines = todo.splitlines()
        for n, line in enumerate(lines, 1):
            head = TASK_HEAD.match(line)
            box = ITEM.match(line)
            if head:
                rest = lines[n:]
                end = next((k for k, l in enumerate(rest) if l.startswith("## ")), len(rest))
                boxes = [ITEM.match(l).group(1) for l in rest[:end] if ITEM.match(l)]
                done = bool(boxes) and all(b.lower() == "x" for b in boxes)
                self.add("task", issue, "tasks/todo.md:%d (in the merge)" % n,
                         "Task %s: %s (%s)" % (head.group(1), head.group(2), "done" if done else "open"))
            elif box and TASK_ID.match(box.group(2)):
                self.add("task", issue, "tasks/todo.md:%d (in the merge)" % n,
                         "%s (%s)" % (box.group(2), "done" if box.group(1).lower() == "x" else "open"))

    def comment(self, issue, pr, index, body):
        source = "pull request #%s, comment %d" % (pr, index)
        if REVIEW_MARK.search(body):
            verdict = "approved" if "## Review: approved" in body else "changes requested"
            self.add("review", issue, source, "Review verdict: %s" % verdict)
            for line in body.splitlines():
                if re.match(r"^\s*(\d+\.|[-*])\s+\S", line):
                    self.add("review", issue, source, line)
        elif QA_HEAD.search(body):
            self.add("qa", issue, source, "QA verdict: %s" % QA_HEAD.search(body).group(1))
            for line in body.splitlines():
                if line.startswith("|") and "fail" in line.lower() or re.match(r"^\s*[-*]\s+\S", line):
                    self.add("qa", issue, source, line)

    # -- the issue's own files
    def run_records(self, issue):
        folder = os.path.join(ISSUES, str(issue), "runs")
        names = sorted(os.listdir(os.path.join(self.repo, folder))) if os.path.isdir(
            os.path.join(self.repo, folder)) else []
        records = []
        for name in names:
            m = RUN_NAME.match(name)
            if not m:
                continue
            rel = "%s/%s" % (folder, name)
            lines = (self.read(rel) or "").splitlines()
            records.append({"command": m.group(1), "time": m.group(2), "path": rel})
            current = None
            for n, line in enumerate(lines, 1):
                src = "%s:%d" % (rel, n)
                if m.group(1) == "fix-work" and line.strip() and not line.startswith("#"):
                    self.add("fix-run", issue, src, line, rel, n)
                    continue
                hit = next((k for k, rx in LISTS.items() if rx.search(line)), None)
                if hit:
                    current = hit
                    tail = re.split(r"(?i)noticed but not touching|left open", line, maxsplit=1)[-1].strip(" :-#*")
                    if tail and not line.startswith("#"):
                        self.add(hit, issue, src, tail, rel, n)
                    continue
                if current and re.match(r"^\s*[-*]\s+\S", line):
                    if not re.match(r"^\s*[-*]\s+(none|nothing)\.?\s*$", line, re.I):
                        self.add(current, issue, src, line.strip()[2:], rel, n)
                    continue
                if current and (line.startswith("#") or (line.strip() and not line.startswith(" "))):
                    current = None
                if VERDICT_LINE.search(line):
                    self.add("run", issue, src, "%s: %s" % (m.group(1), line.strip()), rel, n)
        return records

    def to_set_up(self, issue):
        text = self.read("CONSTRAINTS.md") or ""
        inside = False
        for n, line in enumerate(text.splitlines(), 1):
            if line.startswith("## "):
                inside = line[3:].strip().lower() == "to set up"
                continue
            if inside and re.match(r"^\s*[-*]\s+\S", line):
                self.add("to-set-up", issue, "CONSTRAINTS.md:%d" % n, line.strip()[2:], "CONSTRAINTS.md", n)

    # -- docs that may have drifted (the practice's commit-order check)
    def order(self, code_path, doc_path):
        code = (self.git("log", "-1", "--format=%H", "--", code_path) or "").strip()
        doc = (self.git("log", "-1", "--format=%H", "--", doc_path) or "").strip()
        shallow = os.path.join(self.repo, ".git", "shallow")
        if not code or not doc:
            return "can't tell", "no commit touches one of the paths"
        if os.path.isfile(shallow) and {code, doc} & set(self.read(".git/shallow").split()):
            return "can't tell", "a shallow boundary commit; older history was not fetched"
        if code == doc:
            return "current", "changed together"
        if self.run(["git", "-C", self.repo, "merge-base", "--is-ancestor", doc, code])[0] == 0:
            return "stale", "the code changed after the doc"
        if self.run(["git", "-C", self.repo, "merge-base", "--is-ancestor", code, doc])[0] == 0:
            return "current", "the doc changed after the code"
        return "can't tell", "the two commits are not in one line of history"

    def drift(self, issue, changed):
        code = [p for p in changed if not p.startswith(CODE_SKIP) and not p.endswith(".md")]
        docs = ["README.md"] + sorted(glob.glob(os.path.join(self.repo, "docs", "**", "*.md"), recursive=True))
        for doc in docs:
            rel = os.path.relpath(doc, self.repo) if os.path.isabs(doc) else doc
            if rel.startswith("docs/adr/") or rel in changed:
                continue
            text = self.read(rel)
            if not text:
                continue
            for path in code:
                if path in text:
                    state, why = self.order(path, rel)
                    if state != "current":
                        line = next(n for n, l in enumerate(text.splitlines(), 1) if path in l)
                        self.add("drift", issue, "%s:%d" % (rel, line),
                                 "%s names %s: %s (%s)" % (rel, path, state, why), rel, line)


def parse_prs(text):
    out = []
    for part in [p.strip().lstrip("#") for p in text.split(",") if p.strip()]:
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def collect(repo, client, issue=None, pr=None, prs=None, run=tracker.default_run):
    c = Collector(repo, client, run)
    if c.git("rev-parse", "--git-dir") is None:
        raise CannotRead("%s is not a git repository" % repo)
    numbers = prs or ([pr] if pr else ([c.pr_of_issue(issue)] if issue else []))
    numbers = [n for n in numbers if n]
    if issue and not numbers:
        c.problems.append("No pull request was found for #%s in its status files or run records; pass --pr "
                          "to read its merged commits and verdict comments." % issue)
    pulls = [p for p in (c.pull_request(n, issue) for n in numbers) if p]
    issues = sorted({p["issue"] for p in pulls if p["issue"]} | ({int(issue)} if issue else set()))
    records, changed = {}, sorted({f for p in pulls for f in p["changed"]})
    for i in issues:
        records[i] = c.run_records(i)
    first = issues[0] if issues else None
    c.to_set_up(first)
    c.drift(first, changed)
    changelog = c.read("CHANGELOG.md")
    merged = [p for p in pulls if p["state"] == "merged"]
    out = {"ok": True, "issues": issues, "pull_requests": pulls, "run_records": records,
           "changed": changed, "evidence": c.evidence, "problems": c.problems,
           "changelog": {"exists": changelog is not None,
                         "unreleased": bool(changelog and re.search(r"(?m)^## \[Unreleased\]", changelog))}}
    if not merged and not any(records.values()):
        out.update(empty=True, plain="Nothing to learn from yet: no merged pull request and no run record "
                                     "was found for %s." % (("#%s" % issue) if issue else "those pull requests"))
    else:
        out["empty"] = False
    return out


def main(argv, run=tracker.default_run):
    p = argparse.ArgumentParser(description="Collect the evidence of merged work.")
    p.add_argument("--issue", type=int)
    p.add_argument("--pr", type=int)
    p.add_argument("--prs")
    p.add_argument("--repo", default=".")
    p.add_argument("--config", default=".garura/core/config.yaml")
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    if not a.issue and not a.prs:
        print(json.dumps({"ok": False, "error": "give --issue or --prs"}))
        return 2
    client = tracker.Tracker(tracker.read_config(os.path.join(a.repo, a.config)), run=run)
    try:
        result = collect(a.repo, client, a.issue, a.pr, parse_prs(a.prs) if a.prs else None, run)
    except CannotRead as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
        fh.write("\n")
    print(json.dumps({"ok": True, "empty": result["empty"], "evidence": len(result["evidence"]),
                      "issues": result["issues"], "problems": result["problems"],
                      "plain": result.get("plain")}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
