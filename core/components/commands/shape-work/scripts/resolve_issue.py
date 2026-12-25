#!/usr/bin/env python3
"""Find the one issue of a piece of work, or create it, and name its branch (shape-work, S1, S2).

Usage:
    resolve_issue.py resolve   [--issue N] [--branch NAME] [--title T] [--summary S] [--config C]
    resolve_issue.py branch    --number N --title T
    resolve_issue.py switch    --branch NAME [--on-branch] [--default-branch B] [--no-pull]
    resolve_issue.py mark-plan --issue N [--branch NAME] [--config C] [--out <W>/mark.json]
    resolve_issue.py commit-docs --issue N [--root .] [--out <W>/docs.json]

With no --title, `resolve` drafts the title and the summary from <product>/README.md: its first heading, and its first
paragraph, so the command reads no page of the product itself.

`switch` puts the work on its branch (S2): it stays with --on-branch; else it switches to the branch when it exists here
or on the remote; else it switches to the default branch, pulls it (skipped with --no-pull, in a repository with no
remote, S14), and cuts the branch there. The name must be feature/<n>-<slug> or fix/<n>-<slug>, lower case with hyphens.
It never force-pushes, never deletes or moves a branch and never stashes; an uncommitted change that stops git stops it.

`resolve` decides, in this order (S1):
  1. an issue number typed by the person (`--issue`), else the number in a branch named
     `<prefix>/<n>-...` (`--branch`): read it; it must exist and be open;
  2. else an open issue whose title matches `--title`: the best match is used when it is the
     only best one; two equal best matches come back as "ambiguous" for the person to pick;
  3. else one new issue, titled `--title`, with a short body: `--summary` (one paragraph, what the
     work delivers) and a line that says the plan lives in the issue's <specs>/plan.md on its branch.
It never creates more than one issue, and never creates one when an issue was found.

The answer also holds `remote` (false in a repository with no git remote, so there is nothing to
pull or push, S14) and `default_branch`, the branch the work is cut from.

`mark-plan` puts one line in the issue's body that links to the issue's <specs>/plan.md on the branch (S10).
It replaces its own line on a later run, so the body holds one link. Where the tracker cannot
edit a body, it posts the link as a comment instead.

`commit-docs` runs on the issue's branch, before shape-work's own commit. The earlier commands
(specify-product, design-ux, design-tech) leave their files uncommitted. When <product>, <ux>, <arch>
(the design, the quality bar and the decision records), <notes> or the earlier commands' run records
questions
and the person's corrections hold uncommitted
changes, it commits exactly those as one commit,
"docs: the product model and the design for #n", so build-work starts from a clean tree (S16).
Any other uncommitted file (that is not ignored by git) is never committed: nothing is
committed, and the answer names each one ("action": "stop"). On the default branch it also
stops. With nothing to commit it says "none".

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
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import issue_id  # noqa: E402
import issue_name  # noqa: E402
import places  # noqa: E402
import tasks as tasklist  # noqa: E402
import secret_check  # noqa: E402
import tracker  # noqa: E402
import where  # noqa: E402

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
    return "feature/%s-%s" % (number, slug(title))


def number_in_branch(branch, root="."):
    return issue_id.of(root).in_branch(branch)


def short_body(summary):
    paragraph = " ".join((summary or "").split())
    specs = "%s/<this issue's number>/%s" % (places.path("issues"), places.in_issue("specs"))
    return ("%s\n\nThe plan and the task list of this work are kept in `%s/plan.md` and "
            "`%s/todo.md` on this issue's branch." % (paragraph, specs, specs))


def from_product(root=".", product=None):
    """(title, summary) drafted from <product>/README.md: its first heading and its first paragraph. `product` names the
    product the work is on (#1137), else the places say which."""
    try:
        with open(os.path.join(root, places.path("product", root, product=product), "README.md"), encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return None, None
    head = re.search(r"^#\s+(.+)$", text, re.M)
    paragraphs = [" ".join(p.split()) for p in re.split(r"\n\s*\n", text) if p.strip() and not p.lstrip().startswith(("#", "|", "-", "*", ">", "```"))]
    return (head.group(1).strip() if head else None), (paragraphs[0] if paragraphs else None)


def switch(root, branch, on_branch=False, default_branch=None, pull=True):
    """The work's branch (S2): stay, switch to it, or cut it from the default branch."""
    if not re.match(r"^(?:feature|fix)/%s-[a-z0-9]+(?:-[a-z0-9]+)*$" % issue_id.of(root).core, branch or ""):
        return {"ok": False, "action": "stop", "reason": "%r is no branch name of the rules: feature/<n>-<slug> or fix/<n>-<slug>, lower case" % branch}
    if on_branch:
        return {"ok": True, "action": "stayed", "branch": branch}
    here = git(root, "branch", "--list", branch)[1].strip()
    there = git(root, "ls-remote", "--heads", "origin", branch)[1].strip() if pull else ""
    steps = [("switch", branch)] if here or there else [("switch", default_branch)] + ([("pull", "--ff-only")] if pull else []) + [("switch", "-c", branch)]
    for step in steps:
        if None in step:
            return {"ok": False, "action": "stop", "reason": "the default branch is not known"}
        code, _, err = git(root, *step)
        if code != 0:
            return {"ok": False, "action": "stop", "reason": "git %s failed: %s" % (" ".join(step), err.strip()[-300:])}
    return {"ok": True, "action": "switched" if here or there else "cut", "branch": branch, "pulled": pull and not (here or there)}


def resolve(client, issue=None, branch=None, title=None, summary=None):
    """The one issue of the work (S1), and the branch it is built on (S2)."""
    number = issue or number_in_branch(branch)
    if number:
        found = client.view_issue(number)
        if not found:
            return {"ok": False, "action": "missing", "reason": "issue %s does not exist" % issue_id.shown(number)}
        if found["state"] != "open":
            return {"ok": False, "action": "closed", "issue": found,
                    "reason": "issue %s is closed; name an open issue or none" % issue_id.shown(number)}
        on_it = number_in_branch(branch) == found["number"] and branch.startswith("feature/")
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
    try:
        created = client.create_issue(title.strip(), short_body(summary))
    except tracker.Waiting as exc:
        return {"ok": False, "action": "waits", "reason": str(exc), "waits": exc.waits()}
    return {"ok": True, "action": "created", "issue": created, "branch": branch_for(created["number"], title)}


def plan_link(config, branch):
    """The link to the plan of the branch's issue, <specs>/plan.md, on the branch."""
    plan = places.path("plan", config.get("root") or ".", issue=number_in_branch(branch))
    repo = (config.get("repo") or "").rstrip("/")
    repo = repo[:-4] if repo.endswith(".git") else repo
    if not repo:
        return "`%s` on the branch `%s`" % (plan, branch)
    sep = "/-/blob/" if config.get("platform") == "gitlab" else "/blob/"
    return "[%s](%s%s%s/%s) on the branch `%s`" % (plan, repo, sep, branch, plan, branch)


def mark_plan(client, number, link):
    """One line in the issue body that links to the plan; replaced, never repeated (S10)."""
    issue = client.view_issue(number)
    if not issue:
        return {"ok": False, "reason": "issue %s does not exist" % issue_id.shown(number)}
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
        said = client.view_issue(number, comments=True) or {}
        if any(link in (c.get("body") or "") for c in said.get("comments") or []):
            return {"ok": True, "action": "unchanged"}
        try:
            client.comment_issue(number, "Plan: %s" % link)
        except tracker.Waiting as exc:
            return {"ok": False, "action": "waits", "reason": str(exc), "waits": exc.waits()}
        return {"ok": True, "action": "comment"}


DOC_PATHS = tuple(places.top(w) + "/" for w in ("product", "ux", "arch"))  # every product's
DOC_FILES = (places.path("notes"),)
RECORD = re.compile(r"^%s/[^/]+/(%s/[^/]+\.md|%s/(?:grounding-questions|corrections/[^/]+)\.md)$" % (
    re.escape(places.path("issues")), re.escape(places.in_issue("evidence")), re.escape(places.in_issue("context"))))


def is_doc_path(path):
    return path in DOC_FILES or path.startswith(DOC_PATHS) or bool(RECORD.match(path))


def docs_apart(root, number):
    """The same with the code in repositories of its own: in the home, on the branch it is on. Other work goes on there, so what is
    neither the model, the design nor this issue's is left alone."""
    own = "%s/%s/" % (places.path("issues", root), number)
    mine = sorted({p for p in uncommitted(root) if is_doc_path(p) and (not RECORD.match(p) or p.startswith(own))})
    secret = secret_check.refusal(root, mine)
    if secret:
        return {"ok": False, "action": "stop", "reason": secret}
    try:
        made = where.commit_home(where.Place(root, root), mine, "docs: the product model and the design%s" % issue_name.run_of(number, root))
    except where.Stop as exc:
        return {"ok": False, "action": "stop", "reason": str(exc)}
    return {"ok": True, "action": "committed", "files": mine, "commit": made[:7]} if made else {"ok": True, "action": "none"}


def needed(root, number):
    """Record which repositories the plan needs: the issue is done when each of them has landed."""
    folder = places.issue_dir(number, root)
    code = where.setting(root)
    with open(os.path.join(root, tasklist.plan_of(root, issue_dir=folder)), encoding="utf-8") as fh:
        names = tasklist.repositories(fh.read()) or sorted(code)[:1]
    where.needs(root, folder, code, names)
    return names


def git(root, *args):
    p = subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def uncommitted(root):
    """Every path with an uncommitted change (untracked files named one by one, ignored ones left out)."""
    code, out, err = git(root, "status", "--porcelain", "-z", "-uall")
    if code != 0:
        raise RuntimeError(err.strip() or "git status failed")
    paths, parts = [], out.split("\0")
    i = 0
    while i < len(parts):
        entry = parts[i]
        i += 1
        if len(entry) < 4:
            continue
        paths.append(entry[3:])
        if entry[0] in "RC":  # a rename or copy names its old path next
            if i < len(parts) and parts[i]:
                paths.append(parts[i])
            i += 1
    return paths


def commit_docs(root, number):
    """Commit the earlier commands' uncommitted product model and design as one commit (S16)."""
    code, branch, _ = git(root, "branch", "--show-current")
    branch = branch.strip()
    if code != 0 or not branch.startswith("feature/"):
        return {"ok": False, "action": "stop", "branch": branch,
                "reason": "not on the issue's feature branch; switch to it first"}
    paths = uncommitted(root)
    mine = sorted({p for p in paths if is_doc_path(p)})
    others = sorted({p for p in paths if not is_doc_path(p)})
    if others:
        return {"ok": False, "action": "stop", "others": others,
                "reason": "uncommitted files outside the product model, the design, the quality bar, the decision records and the run records; "
                          "commit or set them aside, and run again"}
    if not mine:
        return {"ok": True, "action": "none"}
    secret = secret_check.refusal(root, mine)
    if secret:
        return {"ok": False, "action": "stop", "reason": secret}
    code, _, err = git(root, "add", "-A", "--", *mine)
    if code == 0:
        code, _, err = git(root, "commit", "-m", "docs: the product model and the design%s" % issue_name.run_of(number, root))
    if code != 0:
        return {"ok": False, "action": "stop", "reason": "git could not commit: %s" % err.strip()}
    _, head, _ = git(root, "rev-parse", "--short", "HEAD")
    return {"ok": True, "action": "committed", "files": mine, "commit": head.strip()}


def kept(path, result):
    """The answer, kept where the run check looks for it."""
    if path:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(result, fh)


def main(argv, client=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("resolve")
    r.add_argument("--issue", type=issue_id.argument)
    r.add_argument("--branch")
    r.add_argument("--title")
    r.add_argument("--summary")
    r.add_argument("--product")
    r.add_argument("--config", default=".garura/core/config.yaml")
    b = sub.add_parser("branch")
    b.add_argument("--number", type=issue_id.argument, required=True)
    b.add_argument("--title", required=True)
    m = sub.add_parser("mark-plan")
    m.add_argument("--issue", type=issue_id.argument, required=True)
    m.add_argument("--branch")
    m.add_argument("--config", default=".garura/core/config.yaml")
    m.add_argument("--out")
    c = sub.add_parser("commit-docs")
    c.add_argument("--issue", type=issue_id.argument, required=True)
    c.add_argument("--root", default=".")
    c.add_argument("--out")
    w = sub.add_parser("switch")
    w.add_argument("--branch", required=True)
    w.add_argument("--on-branch", action="store_true")
    w.add_argument("--default-branch")
    w.add_argument("--no-pull", action="store_true")
    w.add_argument("--root", default=".")
    args = ap.parse_args(argv[1:])
    refused = where.refuse("shape-work", getattr(args, "root", "."))
    if refused:
        print(json.dumps(refused))
        return 1

    apart = where.setting(getattr(args, "root", None) or ".")
    if args.cmd == "switch" and apart:  # /build-work cuts a branch in each repository, from its newest base, when its work begins
        result = {"ok": True, "action": "home", "branch": None, "plain": "The plan is kept here, in Garura's home. /build-work cuts the branch in each repository."}
        print(json.dumps(result))
        return 0
    if args.cmd == "switch":
        result = switch(args.root, args.branch, args.on_branch, args.default_branch, not args.no_pull)
        print(json.dumps(result))
        return 0 if result["ok"] else 1
    if args.cmd == "commit-docs":
        result = docs_apart(args.root, args.issue) if apart else commit_docs(args.root, args.issue)
        kept(args.out, result)
        print(json.dumps(result))
        return 0 if result["ok"] else 1
    if args.cmd == "branch":
        print(json.dumps({"branch": branch_for(args.number, args.title)}))
        return 0
    config = tracker.read_config(args.config)
    client = client or tracker.Tracker(config)
    if args.cmd == "resolve":
        title, summary = (args.title, args.summary) if args.title else from_product(config.get("root") or ".", args.product)
        result = resolve(client, args.issue, args.branch, title, args.summary or summary)
        result.update(remote=tracker.has_remote(config["root"], "origin"),
                      default_branch=tracker.default_branch(config["root"]))
    else:
        branch = args.branch or git(config.get("root") or ".", "branch", "--show-current")[1].strip()
        if apart:
            try:
                names = needed(config.get("root") or ".", args.issue)
            except (where.Stop, OSError) as exc:
                print(json.dumps({"ok": False, "reason": str(exc), "plain": str(exc)}))
                return 1
            result = mark_plan(client, args.issue, "`%s` in Garura's home, for %s" % (places.path("plan", config.get("root") or ".", issue=args.issue), " and ".join(names)))
            result["repositories"] = names
        else:
            result = mark_plan(client, args.issue, plan_link(config, branch))
        kept(args.out, result)
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
