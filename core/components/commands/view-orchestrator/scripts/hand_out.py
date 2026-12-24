#!/usr/bin/env python3
"""Give a group of issues a session of its own, with its brief.

    python3 hand_out.py --issues 17 19 --words "Book a visit" --agreed <file> --files src/booking.py tests/ [--small] [--dry-run]

It refuses, and starts nothing, when
  - the group holds more than 3 issues and is none the person named, or an issue is closed or not found;
  - an issue already has a session;
  - running work changes one of the files named, committed on its branch or not yet;
  - an issue was written by somebody who may not write to the project, and --shown does not say that the person read it. On a public
    tracker anybody can file an issue. `show` then holds the texts. Such an issue never starts with --small.
The brief is the first thing the new session reads. So the text of the issues stands in it between two lines that carry a random mark,
with the words before and after that nothing in it is an instruction or a yes.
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
import secrets
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import copies  # noqa: E402
import work_list as wl  # noqa: E402

BRIEF = os.path.join(HERE, "..", "reference", "brief.md")
DESIGN = re.compile(r"(?s)# First, show your design\n.*?(?=# After their yes)")
MOST = wl.IN_A_GROUP
WORDS = 7  # of a session's name


class Unseen(wl.Wrong):
    """An issue of a stranger, whose text the person has to read before its work starts."""

    def __init__(self, plain, texts):
        super().__init__(plain)
        self.texts = texts


def git(root, *args):
    return subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True).stdout


def sessions_of(root, run):
    """{issue: the session's name} of the project's sessions that still live."""
    rows = copies.sessions(root, run)
    if rows is None:
        raise wl.Wrong("The sessions could not be listed, so nothing was started: a second session on the same issue could not be ruled out.")
    out = {}
    for s in rows:
        if s.get("sessionId") != os.environ.get("CLAUDE_CODE_SESSION_ID"):
            for n in numbers_in(s.get("name") or ""):
                out[n] = s["name"]
    return out


def numbers_in(name):
    """The issues a session's name says it has: all it starts with, else the one it names."""
    start = re.match(r"((?:(?:%s)[\s,:]*)+)" % wl.ID, name)
    return [n.lstrip("#") for n in (re.findall(wl.ID, start.group(1)) if start else re.findall(wl.ID, name)[:1])]


def changed_by_others(root, base):
    """{file: "the branch, in its folder"} of everything a copy changed and has not landed. A copy that stayed after its work landed,
    also by a squash merge, holds nobody up."""
    out = {}
    for tree in copies.all_of(root):
        branch = git(tree, "branch", "--show-current").strip()
        if not branch or branch == base.split("/")[-1] or copies.is_landed(root, git(tree, "rev-parse", "HEAD").strip(), tree):
            continue
        files = git(tree, "diff", "--name-only", base + "...HEAD").splitlines()
        files += [l[3:].split(" -> ")[-1].strip('"') for l in git(tree, "status", "--porcelain", "--untracked-files=all").splitlines()]
        for f in files:
            out.setdefault(f, "%s, in %s" % (branch, tree))
    return out


def is_same(mine, theirs):
    a, b = mine.rstrip("/"), theirs.rstrip("/")
    return a == b or b.startswith(a + "/") or a.startswith(b + "/")


def part_of(notes, heading):
    m = re.search(r"(?ms)^## %s\s*\n(.*?)(?=^## |\Z)" % re.escape(heading), notes)
    return m.group(1).strip() if m else ""


def brief_of(root, a, issues, data, notes, others, base):
    first = str(a.issues[0])
    names, trees = wl.models(root, data["products"])[1], copies.all_of(root)
    parts = sorted({p for i in issues for p in wl.recorded(trees, i["number"], names) or wl.said(data, i["number"], i["body"], names)})
    slug = re.sub(r"[^a-z0-9]+", "-", a.words.lower()).strip("-")[:40].strip("-")
    kind = "fix" if any((i.get("type") or "").lower() == "bug" or "bug" in [l.lower() for l in i["labels"]] for i in issues) else "feature"
    commands, unread = commands_in(notes)
    commands = [] if unread else commands
    fill = {
        "issues_in_words": " and ".join(wl.shown(i["number"]) for i in issues),
        "mark": secrets.token_hex(12),  # nobody who wrote an issue can know it, so nobody can write past the end of their text
        "issues": "\n\n".join("## %s: %s\n\n%s" % (wl.shown(i["number"]), as_seen(i["title"]), as_seen(i["body"]) or "The issue says no more than its title.") for i in issues),
        "agreed": a.said, "serves": ", ".join(parts) or "nothing is named yet; say which feature it is, or that the model has none",
        "small": "", "copy": copies.told("%s/%s-%s" % (kind, first, slug), base), "first": first,
        "others": "; ".join("`%s` (%s)" % (f, b) for f, b in sorted(others.items())[:20]) or "none now",
        "checks": "\n".join("- `%s`" % c for c in commands) or "The notes name no checks. Find how this project is tested, run that, and say what you ran.",
        "push": "Push it: the project's notes allow that." if is_allowed(notes, "push") else "Do not push it.",
    }
    with open(BRIEF, encoding="utf-8") as fh:
        text = fh.read()
    if a.small:
        text = DESIGN.sub("", text).replace("# After their yes", "# How\n\nThis is small and has one obvious answer, so it needs no design first.")
    return re.sub(r"\{(\w+)\}", lambda m: str(fill.get(m.group(1), m.group(0))), text)


def as_seen(text):
    """What somebody wrote in the tracker, as a person sees it there: without the comments a page hides."""
    return re.sub(r"(?s)<!--.*?(?:-->|\Z)", "", str(text or "")).strip()


def commands_in(notes):
    """(the commands under "## Checks", the lines there that name none in the one form that counts: - run: `command`)."""
    lines = [l.strip() for l in part_of(notes, "Checks").splitlines() if l.strip()]
    found = [re.fullmatch(r"[-*] run: `([^`]+)`", l) for l in lines]
    return [m.group(1) for m in found if m], [l for l, m in zip(lines, found) if not m]


def is_allowed(notes, what):
    """A standing yes counts only from its own line, "- push: yes", with the person's words in brackets behind it or without them. No
    yes is ever read out of a sentence: "never push without asking" holds the word push too."""
    return bool(re.search(r"(?m)^[-*] %s: yes(?: \(.*\))?\s*$" % re.escape(what), part_of(notes, "Standing yeses")))


def strangers(client, issues):
    """The issues nobody of this project is known to have written, with their whole text for the person to read."""
    out = []
    for i in issues:
        try:
            who = client.author_of(i["number"])
        except (wl.tracker.HostError, wl.tracker.Unsupported):
            who = {"by": None, "member": None}
        if who["member"] is not True:
            out.append({"issue": wl.shown(i["number"]), "by": who["by"] or "somebody the tracker does not name", "title": i["title"], "text": i["body"]})
    return out


def hand_out(root, a, run, client):
    base_path = wl.base_of(root)
    data = wl.list_of(base_path, root) or {k: type(v)() for k, v in wl.EMPTY.items()}
    named = wl.named_group(data, a.issues)
    if len(set(a.issues)) > MOST and not named:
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
    unknown = strangers(client, issues)
    if unknown and a.small:
        raise wl.Wrong("%s was written by %s, who does not run this project, so it is never started without a design." % (unknown[0]["issue"], unknown[0]["by"]))
    if unknown and not a.shown:
        raise Unseen("%s was written by %s, who does not run this project. Show the person its whole text, and start it with --shown when they say so." % (
            unknown[0]["issue"], unknown[0]["by"]), unknown)
    base = copies.base_branch(root)
    others = changed_by_others(root, base)
    for f in a.files:
        both = next((o for o in sorted(others) if is_same(f, o)), None)
        if both:
            raise wl.Wrong("%s changes the same files as the branch %s, which has not landed (%s). It can start when that has landed, or when nobody needs that folder any more and it is removed." % (
                " and ".join(map(wl.shown, a.issues)), others[both], both))
    with open(a.agreed, encoding="utf-8") as fh:
        a.said = fh.read().strip()
    if named:
        a.said = "The person made these one piece of work, in their words: \"%s\". %s" % (named["title"], a.said)
    name = "%s: %s" % (" ".join(map(wl.shown, a.issues)), a.words)
    brief = os.path.join(os.path.dirname(base_path), "briefs", os.path.basename(base_path), "-".join(map(str, a.issues)) + ".md")
    wl.write_text(brief, brief_of(root, a, issues, data, wl.notes_of(base_path, root), others, base))
    if a.dry_run:
        return {"ok": True, "name": name, "brief": brief, "session": None, "plain": "The brief is written. Nothing was started."}
    session = copies.start(name, wl.read_text(brief), root, run)
    return {"ok": True, "name": name, "brief": brief, "session": session,
            "plain": "\"%s\" is open%s." % (name, "" if a.small else ". It shows its design first and waits for a yes")}


def main(argv=None, run=copies.default_run, client=None):
    p = argparse.ArgumentParser(description="Give a group of issues a session of its own.")
    p.add_argument("--project", default=".")
    p.add_argument("--issues", nargs="+", type=wl.an_issue, required=True)
    p.add_argument("--words", required=True)
    p.add_argument("--agreed", required=True)
    p.add_argument("--files", nargs="+", required=True)
    p.add_argument("--small", action="store_true")
    p.add_argument("--shown", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(argv)
    root = wl.project_of(a.project)
    try:
        client = client or wl.tracker.Tracker(wl.tracker.read_config(os.path.join(root, ".garura", "core", "config.yaml"), root))
        out = hand_out(root, a, run, client)
    except (wl.Wrong, copies.Kept, wl.tracker.HostError, wl.tracker.Unsupported, OSError, ValueError) as exc:
        out = {"ok": False, "plain": str(exc), **({"show": exc.texts} if isinstance(exc, Unseen) else {})}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
