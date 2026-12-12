#!/usr/bin/env python3
"""Find the one issue of a piece of work, or create it, and name its branch (shape-work, S1, S2).

Usage:
    resolve_issue.py resolve   [--issue N] [--branch NAME] [--title T] [--summary S] [--config C]
    resolve_issue.py branch    --number N --title T
    resolve_issue.py mark-plan --issue N --branch NAME [--config C]

`resolve` decides, in this order (S1):
  1. an issue number typed by the person (`--issue`), else the number in a branch named
     `<prefix>/<n>-...` (`--branch`): read it; it must exist and be open;
  2. else an open issue whose title matches `--title`: the best match is used when it is the
     only best one; two equal best matches come back as "ambiguous" for the person to pick;
  3. else one new issue, titled `--title`, with a short body: `--summary` (one paragraph, what the
     work delivers) and a line that says the plan lives in tasks/plan.md on the issue's branch.
It never creates more than one issue, and never creates one when an issue was found.

`mark-plan` puts one line in the issue's body that links to tasks/plan.md on the branch (S10).
It replaces its own line on a later run, so the body holds one link. Where the tracker cannot
edit a body (GitLab here), it posts the link as a comment instead.

Every call to the tracker goes through a client object. `AdapterClient` is the real one: it
runs the platform adapter's verbs (view-issue, list-issues, create-issue, edit-issue-body,
comment-issue), with the commands the adapter's reference lists for GitHub and GitLab, as argv
lists. Tests pass their own client and never reach a tracker.

Each subcommand prints one JSON object; exit 0 on success, 1 when the issue cannot be resolved.
Python 3, standard library only.
"""
import argparse
import json
import re
import subprocess
import sys

STOPWORDS = {"a", "an", "the", "of", "to", "for", "in", "on", "and", "or", "with", "by", "is",
             "be", "as", "at", "it", "its", "from", "that", "this"}
MATCH_AT = 0.6
MARK = "<!-- shape-work:plan -->"


class Unsupported(Exception):
    """The tracker has no such verb (for example, editing a body on GitLab)."""


# --- the real client: the platform adapter's verbs --------------------------------------------

def read_config(path):
    """The platform and the repository's web address from .garura/core/config.yaml."""
    platform, repo, owner, name, block = "github", None, None, None, None
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                m = re.match(r"^platform:\s*(\S+)", line)
                if m:
                    platform = m.group(1).strip("\"'")
                if re.match(r"^(github|gitlab):\s*$", line):
                    block = line.split(":")[0]
                    continue
                if block and re.match(r"^\S", line):
                    block = None
                if block == platform:
                    for key in ("repo", "owner", "name", "host"):
                        km = re.match(r"\s+%s:\s*(\S+)" % key, line)
                        if km:
                            value = km.group(1).strip("\"'")
                            if key == "repo":
                                repo = value
                            elif key == "owner":
                                owner = value
                            elif key == "name":
                                name = value
    except FileNotFoundError:
        pass
    if not repo and owner and name:
        host = "gitlab.com" if platform == "gitlab" else "github.com"
        repo = "https://%s/%s/%s" % (host, owner, name)
    return {"platform": platform, "repo": repo, "owner": owner, "name": name}


def default_run(argv):
    done = subprocess.run(argv, capture_output=True, text=True)
    return done.returncode, done.stdout, done.stderr


class AdapterClient:
    """The tracker, through the platform adapter's verbs. `run` is injected so tests mock it."""

    def __init__(self, config, run=default_run):
        self.platform = config["platform"]
        self.owner, self.name = config.get("owner"), config.get("name")
        self.run = run

    def _call(self, argv):
        code, out, err = self.run(argv)
        if code != 0:
            raise RuntimeError("%s failed: %s" % (" ".join(argv[:3]), (err or out).strip()))
        return out

    @staticmethod
    def _normal(issue):
        state = str(issue.get("state", "")).lower()
        return {"number": issue.get("number", issue.get("iid")), "title": issue.get("title", ""),
                "state": "open" if state in ("open", "opened") else "closed",
                "body": issue.get("body", issue.get("description")) or "",
                "url": issue.get("url", issue.get("web_url"))}

    def view_issue(self, number):          # verb: view-issue
        argv = (["gh", "issue", "view", str(number), "--json", "number,title,labels,state,body,url,closedAt"]
                if self.platform == "github" else ["glab", "issue", "view", str(number), "--output", "json"])
        code, out, _err = self.run(argv)
        return self._normal(json.loads(out)) if code == 0 and out.strip() else None

    def list_issues(self, query):          # verb: list-issues
        argv = (["gh", "issue", "list", "--state", "open", "--search", query, "--json",
                 "number,title,updatedAt,labels,state", "--limit", "30"]
                if self.platform == "github" else
                ["glab", "issue", "list", "--state", "opened", "--search", query, "--output", "json"])
        return [self._normal(i) for i in json.loads(self._call(argv) or "[]")]

    def create_issue(self, title, body):   # verb: create-issue
        argv = (["gh", "issue", "create", "--title", title, "--body", body, "--assignee", "@me"]
                if self.platform == "github" else
                ["glab", "issue", "create", "--title", title, "--description", body])
        out = self._call(argv)
        m = re.search(r"/issues/(\d+)", out)
        if not m:
            raise RuntimeError("create-issue gave no issue address: %s" % out.strip())
        return {"number": int(m.group(1)), "title": title, "state": "open", "body": body,
                "url": re.search(r"\S+/issues/\d+", out).group(0)}

    def edit_issue_body(self, number, body):  # verb: edit-issue-body (GitHub only)
        if self.platform != "github":
            raise Unsupported("edit-issue-body")
        self._call(["gh", "api", "-X", "PATCH", "repos/%s/%s/issues/%s" % (self.owner, self.name, number),
                    "-f", "body=%s" % body])

    def comment_issue(self, number, body):    # verb: comment-issue
        argv = (["gh", "issue", "comment", str(number), "--body", body] if self.platform == "github"
                else ["glab", "issue", "note", str(number), "--message", body])
        self._call(argv)


# --- the decisions -----------------------------------------------------------------------------

def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS}


def similarity(a, b):
    wa, wb = words(a), words(b)
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)


def slug(title, limit=40):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    if len(s) > limit:
        s = s[:limit].rsplit("-", 1)[0]
    return s or "work"


def branch_for(number, title):
    return "feature/%d-%s" % (int(number), slug(title))


def number_in_branch(branch):
    m = re.match(r"^[\w.-]+/(\d+)-", branch or "")
    return int(m.group(1)) if m else None


def short_body(summary):
    paragraph = " ".join((summary or "").split())
    return ("%s\n\nThe plan and the task list of this work are kept in `tasks/plan.md` and "
            "`tasks/todo.md` on this issue's branch." % paragraph)


def resolve(client, issue=None, branch=None, title=None, summary=None):
    """The one issue of the work (S1), and the branch it is built on (S2)."""
    number = issue or number_in_branch(branch)
    if number:
        found = client.view_issue(number)
        if not found:
            return {"ok": False, "action": "missing", "reason": "issue #%s does not exist" % number}
        if found["state"] != "open":
            return {"ok": False, "action": "closed", "issue": found,
                    "reason": "issue #%s is closed; name an open issue or none" % number}
        on_it = number_in_branch(branch) == int(found["number"]) and branch.startswith("feature/")
        return {"ok": True, "action": "read", "issue": found, "on_branch": on_it,
                "branch": branch if on_it else branch_for(found["number"], found["title"])}
    if not title or not title.strip():
        return {"ok": False, "action": "missing", "reason": "no issue number and no title to find or create one"}
    scored = sorted(((similarity(title, i["title"]), i) for i in client.list_issues(title)
                     if i["state"] == "open"), key=lambda x: -x[0])
    best = [i for s, i in scored if s >= MATCH_AT and s == scored[0][0]]
    if len(best) == 1:
        return {"ok": True, "action": "found", "issue": best[0], "branch": branch_for(best[0]["number"], best[0]["title"])}
    if len(best) > 1:
        return {"ok": False, "action": "ambiguous", "candidates": best,
                "reason": "%d open issues match the title equally well" % len(best)}
    if not summary or not summary.strip():
        return {"ok": False, "action": "missing", "reason": "no issue matches; a one-paragraph summary is needed to create one"}
    created = client.create_issue(title.strip(), short_body(summary))
    return {"ok": True, "action": "created", "issue": created, "branch": branch_for(created["number"], title)}


def plan_link(config, branch):
    repo = (config.get("repo") or "").rstrip("/")
    repo = repo[:-4] if repo.endswith(".git") else repo
    if not repo:
        return "`tasks/plan.md` on the branch `%s`" % branch
    sep = "/-/blob/" if config.get("platform") == "gitlab" else "/blob/"
    return "[tasks/plan.md](%s%s%s/tasks/plan.md) on the branch `%s`" % (repo, sep, branch, branch)


def mark_plan(client, number, link):
    """One line in the issue body that links to the plan; replaced, never repeated (S10)."""
    issue = client.view_issue(number)
    if not issue:
        return {"ok": False, "reason": "issue #%s does not exist" % number}
    line = "%s Plan: %s" % (MARK, link)
    body = issue["body"] or ""
    kept = [l for l in body.splitlines() if MARK not in l]
    new_body = ("\n".join(kept).rstrip() + "\n\n" + line).strip()
    if new_body == body.strip():
        return {"ok": True, "action": "unchanged"}
    try:
        client.edit_issue_body(number, new_body)
        return {"ok": True, "action": "body"}
    except Unsupported:
        client.comment_issue(number, "Plan: %s" % link)
        return {"ok": True, "action": "comment"}


def main(argv, client=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("resolve")
    r.add_argument("--issue", type=int)
    r.add_argument("--branch")
    r.add_argument("--title")
    r.add_argument("--summary")
    r.add_argument("--config", default=".garura/core/config.yaml")
    b = sub.add_parser("branch")
    b.add_argument("--number", type=int, required=True)
    b.add_argument("--title", required=True)
    m = sub.add_parser("mark-plan")
    m.add_argument("--issue", type=int, required=True)
    m.add_argument("--branch", required=True)
    m.add_argument("--config", default=".garura/core/config.yaml")
    args = ap.parse_args(argv[1:])

    if args.cmd == "branch":
        print(json.dumps({"branch": branch_for(args.number, args.title)}))
        return 0
    config = read_config(args.config)
    client = client or AdapterClient(config)
    if args.cmd == "resolve":
        result = resolve(client, args.issue, args.branch, args.title, args.summary)
    else:
        result = mark_plan(client, args.issue, plan_link(config, args.branch))
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
