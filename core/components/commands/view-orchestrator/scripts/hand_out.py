#!/usr/bin/env python3
"""Give a group of issues a session of its own, with its brief.

    python3 hand_out.py --issues 17 19 --words "Book a visit" --agreed <file> --files src/booking.py tests/ [--small] [--dry-run]

It refuses, and starts nothing, when
  - the group holds more than 3 issues, or an issue is closed or not found;
  - an issue already has a session;
  - running work changes one of the files named, committed on its branch or not yet.
Else it writes the brief from reference/brief.md, with the issues in full, what was agreed, what they serve, the project's checks and
its standing yeses as the notes hold them, and opens a session the person can see. The session's name starts with the issues'
numbers and says what it is in at most 7 words: "#17 #19: book a visit". --small leaves the design out of the brief, for a fix with one obvious answer. --dry-run writes the brief and starts nothing: where the coding tool cannot open a session, the
person starts one with it.

It prints one line of JSON: {"ok", "name", "brief", "session", "plain"}. Exit 0 started, 1 refused. Python 3 with PyYAML.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import work_list as wl  # noqa: E402

BRIEF = os.path.join(HERE, "..", "reference", "brief.md")
DESIGN = re.compile(r"(?s)# First, show your design\n.*?(?=# After their yes)")
MOST = wl.IN_A_GROUP
WORDS = 7  # of a session's name


def default_run(argv, cwd):
    try:
        ran = subprocess.run(argv, capture_output=True, text=True, cwd=cwd)
    except FileNotFoundError:
        return 127, "", "%s is not installed" % argv[0]
    return ran.returncode, ran.stdout, ran.stderr


def git(root, *args):
    return subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True).stdout


def base_branch(root):
    """The branch work is cut from: the remote's own, else main or master."""
    head = git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD").strip()
    if head:
        return head
    return next((b for b in ("main", "master") if git(root, "rev-parse", "--verify", "-q", b).strip()), "main")


def sessions_of(root, run):
    """{issue: the session's name} of the project's sessions that still live."""
    code, out, _ = run(["claude", "agents", "--json"], root)
    try:
        rows = json.loads(out) if code == 0 else None
    except ValueError:
        rows = None
    if rows is None:
        raise wl.Wrong("The sessions could not be listed, so nothing was started: a second session on the same issue could not be ruled out.")
    out = {}
    for s in rows:
        here = s.get("cwd") or ""
        if (here == root or here.startswith(root + "/")) and s.get("sessionId") != os.environ.get("CLAUDE_CODE_SESSION_ID"):
            for n in numbers_in(s.get("name") or ""):
                out[n] = s["name"]
    return out


def numbers_in(name):
    """The issues a session's name says it has: all it starts with, else the one it names."""
    start = re.match(r"((?:(?:%s)[\s,:]*)+)" % wl.ID, name)
    return [n.lstrip("#") for n in (re.findall(wl.ID, start.group(1)) if start else re.findall(wl.ID, name)[:1])]


def changed_by_others(root, base):
    """{file: the worktree's branch} of everything a worktree changed and has not landed."""
    out = {}
    for tree in wl.worktrees(root):
        branch = git(tree, "branch", "--show-current").strip()
        if not branch or branch == base.split("/")[-1]:
            continue
        files = git(tree, "diff", "--name-only", base + "...HEAD").splitlines()
        files += [l[3:].split(" -> ")[-1].strip('"') for l in git(tree, "status", "--porcelain", "--untracked-files=all").splitlines()]
        for f in files:
            out.setdefault(f, branch)
    return out


def is_same(mine, theirs):
    a, b = mine.rstrip("/"), theirs.rstrip("/")
    return a == b or b.startswith(a + "/") or a.startswith(b + "/")


def part_of(notes, heading):
    m = re.search(r"(?ms)^## %s\s*\n(.*?)(?=^## |\Z)" % re.escape(heading), notes)
    return m.group(1).strip() if m else ""


def brief_of(root, a, issues, data, notes, others, base):
    first = str(a.issues[0])
    names, trees = wl.models(root, data["products"])[1], wl.worktrees(root)
    parts = sorted({p for i in issues for p in wl.recorded(trees, i["number"], names) or wl.said(data, i["number"], i["body"], names)})
    slug = re.sub(r"[^a-z0-9]+", "-", a.words.lower()).strip("-")[:40].strip("-")
    kind = "fix" if any((i.get("type") or "").lower() == "bug" or "bug" in [l.lower() for l in i["labels"]] for i in issues) else "feature"
    yeses = part_of(notes, "Standing yeses")
    fill = {
        "issues_in_words": " and ".join("%s (%s)" % (wl.shown(i["number"]), i["title"]) for i in issues),
        "issues": "\n\n".join("## %s: %s\n\n%s" % (wl.shown(i["number"]), i["title"], i["body"].strip() or "The issue says no more than its title.") for i in issues),
        "agreed": a.said, "serves": ", ".join(parts) or "nothing is named yet; say which feature it is, or that the model has none",
        "small": "", "base": base, "branch": "%s/%s-%s" % (kind, first, slug), "first": first,
        "others": "; ".join("`%s` (%s)" % (f, b) for f, b in sorted(others.items())[:20]) or "none now",
        "checks": part_of(notes, "Checks") or "The notes name no checks. Find how this project is tested, run that, and say what you ran.",
        "push": "Push it: the person said \"%s\"." % re.sub(r"\s+", " ", push_yes(yeses)) if push_yes(yeses) else "Do not push it.",
    }
    with open(BRIEF, encoding="utf-8") as fh:
        text = fh.read()
    if a.small:
        text = DESIGN.sub("", text).replace("# After their yes", "# How\n\nThis is small and has one obvious answer, so it needs no design first.")
    return re.sub(r"\{(\w+)\}", lambda m: str(fill.get(m.group(1), m.group(0))), text)


def push_yes(yeses):
    """The standing yes that speaks of pushing, in the person's words."""
    line = next((l for l in yeses.splitlines() if re.search(r"\bpush", l, re.I)), "")
    quoted = re.search(r"[\"“](.+?)[\"”]", line)
    return quoted.group(1) if quoted else ""


def hand_out(root, a, run, client):
    base_path = wl.base_of(root)
    data = dict({k: type(v)() for k, v in wl.EMPTY.items()}, **(wl.read_json(base_path + ".json", None) or {}))
    if len(set(a.issues)) > MOST:
        raise wl.Wrong("A group holds at most %d issues, and this one has %d. Start the others as a group of their own." % (MOST, len(set(a.issues))))
    if len(a.words.split()) > WORDS:
        raise wl.Wrong("A session's name has at most %d words after its issues, and \"%s\" has %d." % (WORDS, a.words, len(a.words.split())))
    # a brief alone starts nothing, so it can be written where the coding tool lists no sessions
    taken = {} if a.dry_run else sessions_of(root, run)
    for n in a.issues:
        if str(n) in taken:
            raise wl.Wrong("%s is already at work in the session \"%s\"." % (wl.shown(n), taken[str(n)]))
    issues = []
    for n in a.issues:
        found = client.view_issue(n)
        if not found or found["state"] == "closed":
            raise wl.Wrong("%s %s." % (wl.shown(n), "is closed" if found else "was not found in " + wl.where(client)))
        issues.append(found)
    base = base_branch(root)
    others = changed_by_others(root, base)
    for f in a.files:
        both = next((o for o in sorted(others) if is_same(f, o)), None)
        if both:
            raise wl.Wrong("%s changes the same files as the branch %s, which has not landed (%s). It can start when that has landed." % (
                " and ".join(map(wl.shown, a.issues)), others[both], both))
    with open(a.agreed, encoding="utf-8") as fh:
        a.said = fh.read().strip()
    name = "%s: %s" % (" ".join(map(wl.shown, a.issues)), a.words)
    brief = os.path.join(os.path.dirname(base_path), "briefs", os.path.basename(base_path), "-".join(map(str, a.issues)) + ".md")
    os.makedirs(os.path.dirname(brief), exist_ok=True)
    with open(brief, "w", encoding="utf-8") as fh:
        fh.write(brief_of(root, a, issues, data, wl.read_text(base_path + ".md"), others, base))
    if a.dry_run:
        return {"ok": True, "name": name, "brief": brief, "session": None, "plain": "The brief is written. Nothing was started."}
    code, out, err = run(["claude", "--bg", "-n", name, wl.read_text(brief)], root)
    if code != 0:
        raise wl.Wrong("The session could not be opened: %s" % (err or out).strip()[:300])
    session = re.search(r"claude attach (\S+)", out)
    return {"ok": True, "name": name, "brief": brief, "session": session.group(1) if session else None,
            "plain": "\"%s\" is open%s." % (name, "" if a.small else ". It shows its design first and waits for a yes")}


def main(argv=None, run=default_run, client=None):
    p = argparse.ArgumentParser(description="Give a group of issues a session of its own.")
    p.add_argument("--project", default=".")
    p.add_argument("--issues", nargs="+", type=wl.an_issue, required=True)
    p.add_argument("--words", required=True)
    p.add_argument("--agreed", required=True)
    p.add_argument("--files", nargs="+", required=True)
    p.add_argument("--small", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(argv)
    root = wl.project_of(a.project)
    try:
        client = client or wl.tracker.Tracker(wl.tracker.read_config(os.path.join(root, ".garura", "core", "config.yaml"), root))
        out = hand_out(root, a, run, client)
    except (wl.Wrong, wl.tracker.HostError, wl.tracker.Unsupported, OSError, ValueError) as exc:
        out = {"ok": False, "plain": str(exc)}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
