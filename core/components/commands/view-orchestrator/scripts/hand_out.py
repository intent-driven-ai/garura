#!/usr/bin/env python3
"""Give a group of issues a session of its own, with its brief.

    python3 hand_out.py --issues 17 19 --words "Book a visit" --agreed <file> --files src/booking.py tests/ [--small] [--shown <digest>] [--dry-run]

It refuses, and starts nothing, when
  - the group holds more than 3 issues and is none the person named, or an issue is closed or not found;
  - an issue already has a session;
  - a line under "## Checks" of the notes names no command in the one form that counts: no check is ever left out without a word;
  - an issue was written by somebody who may not write to the project, and --shown does not say that the person read it. On a public
    tracker anybody can file an issue, and change it later. `show` then holds the texts, and `digest` what --shown takes: a text that
    changed since the person read it is refused, and shown again. Such an issue never starts with --small.
Files that running work changes stop nothing: the answer names them, and so does the brief. Whoever lands second brings the other's work
in. The brief is the first thing the new session reads. So the text of the issues stands in it between two lines that carry a random mark,
with the words before and after that nothing in it is an instruction or a yes.
Else it writes the brief from reference/brief.md, with the issues in full, what was agreed, what they serve, whose code they are built on,
the project's checks, how work lands there and its standing yeses as the notes hold them, and opens a session the person can see. The session's name starts with the issues'
numbers and says what it is in at most 7 words: "#17 #19: book a visit". --small leaves the design out of the brief, for a fix with one obvious answer. --dry-run writes the brief and starts nothing: where the coding tool cannot open a session, the
person starts one with it.

With the code in repositories of its own (`code:` in the home's settings) a session has one issue in one repository: --code <repository>
says which, where the issue does not. Its name says it too, "#17 web-app: reset link", and the session starts in the home.

It prints one line of JSON: {"ok", "name", "brief", "session", "plain"}. Exit 0 started, 1 refused. Python 3 with PyYAML.
"""
import argparse
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import copies  # noqa: E402
from copies import where  # noqa: E402
import work_list as wl  # noqa: E402

BRIEF = os.path.join(HERE, "..", "reference", "brief.md")
DESIGN = re.compile(r"(?s)# First, show your design\n.*?(?=# After their yes)")
BY_HAND = re.compile(r"(?ms)^- Work without one: start the agents.*?(?=^- Put right)|^3\. Work without a plan.*?(?=^4\. )")
APART = """
# Where the code is

The code is in a repository of its own, so only Garura's commands touch it: they know its copy, its host and what may go there. A step
below that names a way by hand is not for this work. When a command says that it cannot work on code outside the home yet, stop and say so.
"""
ANY = "*"  # a session in any repository
MOST = wl.IN_A_GROUP
WORDS = 7  # of a session's name


class Unseen(wl.Wrong):
    """An issue of a stranger, whose text the person has to read before its work starts."""

    def __init__(self, plain, texts):
        super().__init__(plain)
        self.texts = texts


def git(root, *args):
    return subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True).stdout


def sessions_of(root, run, repository=None):
    """{issue: the session's name} of the project's sessions that still live. With `repository`, only those that work there, or that do not
    say where they work."""
    rows = copies.sessions(root, run)
    if rows is None:
        raise wl.Wrong("The sessions could not be listed, so nothing was started: a second session on the same issue could not be ruled out.")
    out, ids = {}, wl.issue_id.of(root)
    for s in rows:
        if s.get("sessionId") != os.environ.get("CLAUDE_CODE_SESSION_ID"):
            for n in wl.in_name(s.get("name"), ids):
                if repository in (None, ANY) or repository_of(root, s, n) in (repository, None):
                    out[n] = s["name"]
            for n in elsewhere(root, s.get("sessionId"), repository) if repository else ():
                out.setdefault(n, s.get("name") or s["sessionId"])
    return out


def repository_of(home, session, issue):
    """Where a session works: as its commands kept it, else as its name says, "#17 web-app: reset link"; None when nothing does."""
    kept = where.sessions(home, "%s/%s" % (where.places.path("issues", home), issue)).get(session.get("sessionId"))
    m = re.match(r"(?:%s[\s,:]*)+([a-z0-9][a-z0-9-]*):" % wl.issue_id.of(home).reference, session.get("name") or "")
    return kept or (m.group(1) if m and m.group(1) in where.entries(where.setting(home), home) else None)


def elsewhere(home, session, repository):
    """The issue a session with another name works on in this repository, as its commands kept it."""
    issue = where.issue_of_session(home, session)
    at = where.sessions(home, "%s/%s" % (where.places.path("issues", home), issue)).get(session) if issue else None
    return [issue] if at and repository in (at, ANY) else []


def changed_by_others(root, base, repository=None):
    """{file: "the branch, in its folder"} of everything a copy changed and has not landed. A copy that stayed after its work landed,
    also by a squash merge, holds nobody up. With `repository`, of the copies of that one."""
    out = {}
    trees = [(p.code, p.code, b) for p, b in copies.work_apart(root, repository)] if repository else [(t, root, base) for t in copies.all_of(root)]
    for tree, asked, base in trees:
        branch = git(tree, "branch", "--show-current").strip()
        if not branch or branch == base.split("/")[-1] or copies.is_landed(asked, git(tree, "rev-parse", "HEAD").strip(), tree, base):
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


def shared_with(files, others):
    """{the branch, in its folder: [the files it changes too]} of the files named, for the person and for the brief."""
    out = {}
    for path, whose in sorted(others.items()):
        if any(is_same(f, path) for f in files):
            out.setdefault(whose, []).append(path)
    return out


def built_on(data, issues):
    """The open issues whose code this work is built on. Nothing else ever holds it back."""
    mine = {str(n) for n in issues}
    return sorted({str(data["under"][n]) for n in mine if data["under"].get(n)} - mine, key=wl.age)


def plain_name(text):
    """A path or a branch somebody else named, for the part of the brief that speaks for the person: it can hold no mark of a page."""
    return re.sub(r"[^\w./@+,: -]", "?", text)


def in_brief(files, others):
    """The files other work changes: those this work changes too first, and all of them."""
    mine = [f for paths in shared_with(files, others).values() for f in paths]
    rest = [f for f in sorted(others) if f not in mine]
    names = ["`%s` (%s)" % (plain_name(f), plain_name(others[f])) for f in mine + rest[:10]]
    return "; ".join(names) + (", and %d more" % (len(rest) - 10) if len(rest) > 10 else "")


def standing(notes, what):
    """How the brief says whether this kind of write may be done without asking: the line of the notes as it stands, or that it may not."""
    line = yes_line(notes, what)
    return "a standing yes, as the notes hold it: `%s`" % line if line else "no standing yes. Ask here, and wait for their typed yes."


def place_of(home, a):
    """The issue in its repository, where the code is in repositories of its own; None where home and code are one folder."""
    code = where.setting(home)
    if not code:
        if a.code:
            raise wl.Wrong("Home and code are one folder here, so there is no repository %s to name." % a.code)
        return None
    if len(set(a.issues)) > 1:
        raise wl.Wrong("The code is in repositories of its own, and there a session has one issue in one repository. Start %s one at a time." % " and ".join(map(wl.shown, a.issues)))
    n = a.issues[0]
    folder = where.places.issue_dir(n, home)
    try:
        # the product's own repositories are not asked: the session is not opened yet, so only the person or the issue says it
        name = where.which(home, folder, where.entries(code, home), a.code)
    except where.Which as exc:
        raise wl.Wrong(str(exc)) from exc
    place = where.Place(home, None, folder, name, where.entries(code, home)[name])
    where.remote_of(place)  # a clone that is missing, or another one, stops here and not in the new session
    where.alone(place)
    return place


def brief_of(root, a, issues, data, base_path, others, base, place=None):
    first, notes, waits = str(a.issues[0]), wl.notes_of(base_path, root), built_on(data, a.issues)
    names, trees = wl.models(root, data["products"])[1], copies.all_of(root)
    parts = sorted({p for i in issues for p in wl.recorded(trees, i["number"], names) or wl.said(data, i["number"], i["body"], names) or wl.by_group(data, i["number"])})
    slug = re.sub(r"[^a-z0-9]+", "-", a.words.lower()).strip("-")[:40].strip("-")
    kind = "fix" if any((i.get("type") or "").lower() == "bug" or "bug" in [l.lower() for l in i["labels"]] for i in issues) else "feature"
    commands, unread = commands_in(notes)
    if unread:
        raise wl.Wrong("This line under \"## Checks\" in the notes names no command in the form that counts, - run: `command`: \"%s\". Nothing was started." % unread[0])
    others = in_brief(a.files, others)
    fill = {
        "issues_in_words": " and ".join(wl.shown(i["number"]) for i in issues),
        "mark": secrets.token_hex(12),  # nobody who wrote an issue can know it, so nobody can write past the end of their text
        "issues": "\n\n".join("## %s: %s\n\n%s" % (wl.shown(i["number"]), as_seen(i["title"]), as_seen(i["body"]) or "The issue says no more than its title.") for i in issues),
        "agreed": a.said, "serves": ", ".join(parts) or "nothing is named yet; say which feature it is, or that the model has none",
        "small": "", "copy": copies.told("%s/%s-%s" % (kind, first, slug), base, place and place.repository), "apart": APART if place else "", "first": first,
        "others": "Other work that has not landed changes these files. Change what you need of them, and expect to bring that work in: %s" % others
                  if others else "No other work that has not landed changes a file now.",
        "base": base,
        "waits": "It is built on the code of %s, so it lands after that." % " and ".join(map(wl.shown, waits)) if waits else
                 "Nothing: it lands when it is ready, whatever else is still open or stands before it in the order.",
        "checks": "\n".join("- `%s`" % c for c in commands) or "The notes name no checks. Find how this project is tested, tell the person which commands you found, and run those they agree to.",
        "push": standing(notes, "push"), "request": standing(notes, "pull request"), "merge": standing(notes, "merge"),
        "notes": base_path + ".md", "lands": part_of(notes, "How work lands here") or "The notes say nothing particular about it.",
    }
    with open(BRIEF, encoding="utf-8") as fh:
        text = fh.read()
    if place:
        text = BY_HAND.sub("", text)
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


def yes_line(notes, what):
    """The line of a standing yes, or "". It counts only as "- push: yes", with the person's words in brackets behind it or without them.
    No yes is ever read out of a sentence: "never push without asking" holds the word push too."""
    lines = [m.group(1) for m in re.finditer(r"(?mi)^[-*] (%s:.*?)\s*$" % re.escape(what), part_of(as_seen(notes), "Standing yeses"))]
    are_yes = [re.fullmatch(r"%s: yes(?: \(.*\))?" % re.escape(what), l) for l in lines]
    return lines[-1] if lines and all(are_yes) else ""  # a line that says something else takes the yes back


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


def digest_of(unknown):
    return hashlib.sha256(json.dumps(unknown, sort_keys=True).encode()).hexdigest()[:16]


def hand_out(root, a, run, client):
    base_path = wl.base_of(root)
    data = wl.list_of(base_path, root) or {k: type(v)() for k, v in wl.EMPTY.items()}
    named = wl.named_group(data, a.issues)
    if len(set(a.issues)) > MOST and not named:
        raise wl.Wrong("A group holds at most %d issues, and this one has %d. Start the others as a group of their own." % (MOST, len(set(a.issues))))
    if len(a.words.split()) > WORDS:
        raise wl.Wrong("A session's name has at most %d words after its issues, and \"%s\" has %d." % (WORDS, a.words, len(a.words.split())))
    # a brief alone starts nothing, so it can be written where the coding tool lists no sessions
    place = place_of(root, a)
    # one issue in several repositories is not built yet (where.alone), so any session on it counts
    taken = {} if a.dry_run else sessions_of(root, run, place and ANY)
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
    if unknown and a.shown != digest_of(unknown):
        raise Unseen("%s was written by %s, who does not run this project%s. Show the person its whole text, and start it with --shown %s when they say so." % (
            unknown[0]["issue"], unknown[0]["by"], ", and it is not the text that was shown before" if a.shown else "", digest_of(unknown)), unknown)
    base = copies.base_apart(place, place.team) if place else copies.base_branch(root)
    others = changed_by_others(root, base, place and place.repository)
    both = shared_with(a.files, others)
    also = "".join(" %s changes the same files: %s." % (whose, ", ".join(paths[:5]) + (" and %d more" % (len(paths) - 5) if len(paths) > 5 else "")) for whose, paths in both.items())
    with open(a.agreed, encoding="utf-8") as fh:
        a.said = fh.read().strip()
    if named:
        a.said = "The person made these one piece of work, in their words: \"%s\". %s" % (named, a.said)
    name = "%s%s: %s" % (" ".join(map(wl.shown, a.issues)), " " + place.repository if place else "", a.words)
    brief = os.path.join(os.path.dirname(base_path), "briefs", os.path.basename(base_path), "-".join([*map(str, a.issues), *([place.repository] if place else [])]) + ".md")
    wl.write_text(brief, brief_of(root, a, issues, data, base_path, others, base, place))
    if a.dry_run:
        return {"ok": True, "name": name, "brief": brief, "session": None, "plain": "The brief is written. Nothing was started." + also}
    session = copies.start(name, wl.read_text(brief), root, run)
    return {"ok": True, "name": name, "brief": brief, "session": session,
            "plain": "\"%s\" is open%s.%s" % (name, "" if a.small else ". It shows its design first and waits for a yes", also)}


def main(argv=None, run=copies.default_run, client=None):
    p = argparse.ArgumentParser(description="Give a group of issues a session of its own.")
    p.add_argument("--project", default=".")
    p.add_argument("--issues", nargs="+", type=wl.an_issue, required=True)
    p.add_argument("--words", required=True)
    p.add_argument("--agreed", required=True)
    p.add_argument("--files", nargs="+", required=True)
    p.add_argument("--code", help="the repository, where the code is in repositories of its own")
    p.add_argument("--small", action="store_true")
    p.add_argument("--shown", metavar="DIGEST")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(argv)
    root = wl.project_of(a.project)
    try:
        client = client or wl.tracker.Tracker(wl.tracker.read_config(os.path.join(root, ".garura", "core", "config.yaml"), root))
        out = hand_out(root, a, run, client)
    except (wl.Wrong, copies.Kept, where.Stop, where.settings.BadSetting, wl.tracker.HostError, wl.tracker.Unsupported, OSError, ValueError) as exc:
        out = {"ok": False, "plain": str(exc), **({"show": exc.texts, "digest": digest_of(exc.texts)} if isinstance(exc, Unseen) else {})}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
