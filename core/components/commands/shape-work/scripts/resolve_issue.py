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

The answer also holds `remote` (false in a repository with no git remote, so there is nothing to
pull or push, S14) and `default_branch`, the branch the work is cut from.

`mark-plan` puts one line in the issue's body that links to tasks/plan.md on the branch (S10).
It replaces its own line on a later run, so the body holds one link. Where the tracker cannot
edit a body, it posts the link as a comment instead.

Every call to the tracker goes through a client object. The real one is the shared tracker
client (`_shared/tracker.py`), for GitHub, GitLab and `local` (issues kept as files). Tests pass their own client and never
reach a tracker.

Each subcommand prints one JSON object; exit 0 on success, 1 when the issue cannot be resolved.
Python 3, standard library only.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import tracker  # noqa: E402

STOPWORDS = {"a", "an", "the", "of", "to", "for", "in", "on", "and", "or", "with", "by", "is",
             "be", "as", "at", "it", "its", "from", "that", "this"}
MATCH_AT = 0.6
MARK = "<!-- shape-work:plan -->"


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
    scored = sorted(((similarity(title, i["title"]), i) for i in client.find_issues(title)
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
    except tracker.Unsupported:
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
    config = tracker.read_config(args.config)
    client = client or tracker.Tracker(config)
    if args.cmd == "resolve":
        result = resolve(client, args.issue, args.branch, args.title, args.summary)
        result.update(remote=tracker.has_remote(config["root"], "origin"),
                      default_branch=tracker.default_branch(config["root"]))
    else:
        result = mark_plan(client, args.issue, plan_link(config, args.branch))
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
