#!/usr/bin/env python3
"""Write the change's line in CHANGELOG.md, the way this project writes its release notes, and never rewrite an old one (S20).

Usage (from the project's root; <I> is the issue's folder, <W> is <I>/context/merge-work):
    python3 changelog.py line   --issue-dir <I> [--base main] [--say "<words>" | --no-line "<why>"]
    python3 changelog.py add    --file CHANGELOG.md --section Fixed --text "..." [--ref "#42"] [--dry-run]
    python3 changelog.py verify --file CHANGELOG.md [--base HEAD] [--repo .]

line     the one line of this change, under "Unreleased". A project with no CHANGELOG.md gets one. A line this branch wrote
         itself is kept, and nothing is added. No line is written when only files changed that no user of the product
         notices, and `why` says so. --say puts the person's words in its place ("Fixed: ..." also names the section), and
         --no-line takes it out; both commit the file, and touch no line but this change's own. The answer is kept in <W>/changelog.json:
         {"ok", "state": "written" | "there" | "none", "section", "line", "why", "style", "notes"}.
         How it writes is this project's work intelligence: the page STYLE_PAGE of its context, read through the context tool.
         Its list may say, each on a line of its own (what it does not say is as DEFAULT has it):
             - Words from: the issue's title            (or: the plan's title, the last commit)
             - Line: {words} ({ref})
             - Branch feature: Added                    (the kind of branch, and the section its line goes under)
             - Branch fix: Fixed
             - No line for: docs/, README.md, tests     (`tests` is every test file)
         A line of the page it cannot use is named in `notes`, and the default stands.
add      puts an entry as "- <text> (<ref>)" under its section of the unreleased changes. A missing file is started with the
         Keep a Changelog header; a missing Unreleased part goes above the first released version; a missing section is added
         in the standard order (Added, Changed, Deprecated, Removed, Fixed, Security). It follows the headings the file has:
         "## [Unreleased]" or "## Unreleased", "### Added" or "**Added**". An entry whose text is already there is skipped.
         Before writing, the new text is compared with the old: every old line must still be there, unchanged and in order,
         with lines only added. Anything else writes nothing and exits 1.
verify   the same comparison against the file as git holds it at --base (HEAD by default).

    both(common, ours, theirs)   the file when two branches each only added lines to it, or None (ready_check.py update)

Prints one line of JSON. Exit 0 ok, 1 refused, 2 bad input. Python 3, standard library only.
"""
import argparse
import difflib
import fnmatch
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
from changelog_parts import FILE, HEADER, SECTIONS, SUB, UNRELEASED, VERSION, unreleased_bounds  # noqa: E402
import gather  # noqa: E402  (the context tool, which a command's script may ask)
import issue_id  # noqa: E402
import issue_name  # noqa: E402
import places  # noqa: E402
import rollback  # noqa: E402
import tasks as tasklist  # noqa: E402
import tracker  # noqa: E402
import where  # noqa: E402

STYLE_PAGE = "core/context/work-intelligence/release-notes.md"
WORDS_FROM = {"the issue's title": "issue", "the plan's title": "plan", "the last commit": "commit"}
DEFAULT = {"words": "issue", "line": "{words} ({ref})", "branches": {"feature": "Added", "fix": "Fixed"},
           "quiet": ["docs/", "README.md", "tests", ".garura/", ".claude/", FILE]}


class Refused(Exception):
    pass


def only_added(old, new):
    """True when `new` holds every line of `old`, unchanged and in order, plus added lines only."""
    ops = difflib.SequenceMatcher(a=old, b=new, autojunk=False).get_opcodes()
    return all(tag in ("equal", "insert") for tag, *_ in ops)


def entry_line(e):
    text = " ".join(str(e.get("text", "")).split())
    if not text:
        raise Refused("an entry has no text")
    if e.get("section") not in SECTIONS:
        raise Refused("section %r is not one of %s" % (e.get("section"), ", ".join(SECTIONS)))
    ref = str(e.get("ref") or "").strip()
    return "- %s%s" % (text, " (%s)" % ref if ref and ref not in text else "")


def same(one, other):
    """Is it the same entry? The same words with another number are another change's."""
    return " ".join(one.lower().split()) == " ".join(other.lower().split())


def add(old_text, entries):
    """The new text and what happened to each entry. Raises Refused; never loses a line."""
    lines = old_text.splitlines() if old_text is not None else list(HEADER)
    start, end = unreleased_bounds(lines)
    if start is None:
        first = next((i for i, l in enumerate(lines) if VERSION.match(l)), len(lines))
        block = ["## [Unreleased]", ""]
        lines[first:first] = block
        start, end = unreleased_bounds(lines)
    added, skipped = [], []
    bold = any(SUB.match(l) and l.startswith("**") for l in lines) and not any(SUB.match(l) and l.startswith("#") for l in lines)
    for e in entries:
        line = e["line"] if e.get("line") else entry_line(e)
        start, end = unreleased_bounds(lines)
        if any(same(l, line) for l in lines[start:end] if l.startswith("- ")):
            skipped.append(line)
            continue
        subs = {SUB.match(lines[i]).group(1): i for i in range(start, end) if SUB.match(lines[i])}
        if e["section"] in subs:
            i = subs[e["section"]] + 1
            while i < end and not SUB.match(lines[i]) and not VERSION.match(lines[i]):
                i += 1
            while i > subs[e["section"]] + 1 and not lines[i - 1].strip():
                i -= 1
            lines[i:i] = [line]
        else:
            later = [subs[s] for s in SECTIONS[SECTIONS.index(e["section"]) + 1:] if s in subs]
            at = min(later) if later else end
            block = ["**%s**" % e["section"] if bold else "### %s" % e["section"], line, ""]
            if at > 0 and lines[at - 1].strip():
                block = [""] + block
            lines[at:at] = block[:-1] if at == len(lines) else block  # at the end of the file no blank line follows
        added.append(line)
    new_text = "\n".join(lines) + "\n"
    if old_text is not None and not only_added(old_text.splitlines(), new_text.splitlines()):
        raise Refused("the new changelog would change or remove an existing line; nothing was written")
    return new_text, added, skipped


def write_new(path, entries, dry_run=False):
    """Add the entries to the file, keeping its line endings. Returns (was it there, added, skipped)."""
    old, end = None, "\n"
    if os.path.isfile(path):
        with open(path, encoding="utf-8", newline="") as fh:
            old = fh.read()
        end = "\r\n" if "\r\n" in old else "\n"  # the file keeps the line endings it has
        old = old.replace("\r\n", "\n")
    new, added, skipped = add(old, entries)
    if not dry_run and added:
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(new.replace("\n", end))
    return old is not None, added, skipped


def cmd_add(a):
    there, added, skipped = write_new(a.file, [{"section": a.section, "text": a.text, "ref": a.ref}], a.dry_run)
    return {"ok": True, "file": a.file, "created": not there and bool(added), "added": added,
            "skipped_as_present": skipped, "written": bool(added) and not a.dry_run}


# --- the line of this change (S20) ----------------------------------------------------------------

def git(repo, *args):
    done = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    return done.stdout if done.returncode == 0 else None


def style_of(text):
    """(the style a page of the project's context asks for, what of it could not be used). `text` is None when there is no page."""
    style, notes = dict(DEFAULT, branches=dict(DEFAULT["branches"])), []
    for key, value in re.findall(r"(?m)^\s*[-*]\s+([^:\n]+):\s+(\S.*?)\s*$", text or ""):
        name, value = key.strip("*` ").lower(), value.strip("`")
        if name == "words from" and value.lower().rstrip(".") in WORDS_FROM:
            style["words"] = WORDS_FROM[value.lower().rstrip(".")]
        elif name == "line" and "{words}" in value and not set(re.findall(r"{(\w*)}", value)) - {"words", "ref"}:
            style["line"] = re.sub(r"^[-*]\s+", "", value)
        elif name.startswith("branch ") and value.rstrip(".") in SECTIONS:
            style["branches"][name.split()[1].strip("/")] = value.rstrip(".")
        elif name == "no line for":
            style["quiet"] = [v.strip("` ") for v in value.split(",") if v.strip("` ")] + [FILE]
        elif name in ("words from", "line", "no line for") or name.startswith("branch "):
            notes.append("The project's page on release notes says \"%s: %s\", which this script cannot use, so it did as usual there." % (key.strip(), value))
    return style, notes


def project_style(root):
    """This project's way of writing release notes, from its context, through the context tool."""
    try:
        page = gather.ask(root, "read", {"tier": "project", "path": STYLE_PAGE})["text"]
    except gather.BadGather as exc:
        style, _ = style_of(None)
        return style, "default", [] if "has no file" in str(exc) else ["This project's way of writing release notes could not be read: %s" % exc]
    style, notes = style_of(page)
    return style, "project", notes


def is_quiet(path, quiet):
    """Is it a file whose change no user of the product notices?"""
    return any(bool(rollback.TEST.search(path)) if q == "tests" else path.startswith(q) if q.endswith("/") else fnmatch.fnmatch(path, q) for q in quiet)


def words_of(source, root, issue, issue_dir, client):
    """What the change is called: by the source the style names, else the next one that says something."""
    def from_issue():
        try:
            return (client.view_issue(issue) or {}).get("title") if issue else None
        except (tracker.HostError, tracker.Unsupported, ValueError, KeyError, TypeError):
            return None

    def from_plan():
        try:
            said = re.search(r"(?m)^#\s+Plan:\s*(.+?)\s*$", tasklist.read(os.path.join(where.home_of(root), tasklist.plan_of(where.home_of(root), issue_dir=issue_dir))))
        except OSError:
            return None
        return said.group(1) if said else None
    ways = {"issue": from_issue, "plan": from_plan, "commit": lambda: (git(root, "log", "-1", "--no-merges", "--format=%s") or "").strip()}
    for name in [source] + [n for n in ways if n != source]:
        said = " ".join(str(ways[name]() or "").split())
        said = re.sub(r"^[a-z]+(?:\([^)]*\))?!?:\s+", "", said)      # feat(x): ...
        said = re.sub(r"(?:\s*\(%s\))+$" % issue_id.of(where.home_of(root)).reference, "", said).rstrip(".")
        if said:
            return said[0].upper() + said[1:] if said[0].isalpha() else said
    return None


def own_lines(root, ref):
    """The entries this branch and the files here added to the changelog since it left the base."""
    since = (git(root, "merge-base", ref, "HEAD") or "").strip() or ref
    text = git(root, "diff", "--no-color", "-U0", since, "--", FILE) or ""
    path = os.path.join(root, FILE)
    if not text and os.path.isfile(path) and git(root, "ls-files", "--error-unmatch", FILE) is None:
        with open(path, encoding="utf-8") as fh:
            return [l for l in fh.read().splitlines() if l.startswith("- ")]
    return [l[1:].rstrip("\r") for l in text.splitlines() if l.startswith("+- ")]


def line(root, issue_dir, client, base, say=None, no_line=None):
    home, team = where.home_of(root), where.place_apart(root)
    work = os.path.join(home, where.mine(os.path.join(issue_dir, "context", "merge-work"), home))
    kept, name = os.path.join(work, "changelog.json"), os.path.basename(issue_dir.rstrip("/"))
    issue, here = issue_id.of_folder(name), (git(root, "rev-parse", "--abbrev-ref", "HEAD") or "").strip()

    def answer(state, **more):
        out = {"ok": True, "state": state, "section": None, "line": None, "why": None, "style": "default", "notes": [], **more}
        os.makedirs(work, exist_ok=True)
        with open(kept, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
        return out
    if here in (base, "HEAD", ""):
        return answer("none", why="the checkout is not on the branch of a change")
    ref = next((r for r in ("%s/%s" % (where.remote_name(root), base), base) if git(root, "rev-parse", "--verify", "--quiet", r) is not None), None)
    if ref is None:
        raise Refused("there is no branch %s to compare with" % base)
    mine = own_lines(root, ref)
    style, whose, notes = project_style(home)
    if team and not os.path.isfile(os.path.join(root, FILE)):
        return answer("none", why="%s keeps no changelog" % team.repository)
    if os.path.islink(os.path.join(root, FILE)):
        raise Refused("%s is a link to another file" % FILE)
    if say or no_line:
        return changed(root, issue, mine, style, here, say, no_line, lambda state, **more: answer(state, style=whose, notes=notes, **more))
    if mine:
        return answer("there", line=mine[0], why="the work wrote its own line", style=whose, notes=notes)
    names = set(filter(None, (git(root, "diff", "--name-only", "--no-renames", "-z", ref + "...HEAD") or "").split("\0")))
    names |= {e[3:] for e in (git(root, "status", "--porcelain", "-z", "--untracked-files=all", "--no-renames") or "").split("\0") if len(e) > 3}
    if all(is_quiet(n, style["quiet"]) for n in names):
        return answer("none", why="only files changed that a user of the product does not notice" if names else "nothing changed", style=whose, notes=notes)
    words = words_of(style["words"], root, issue, issue_dir, client)
    if not words:
        raise Refused("nothing says what this change is called; type the line")
    section = section_for(here, style)
    text = shaped(style, words, issue_name.said(issue, where.home_of(root), where.place_apart(root)))
    if not write_new(os.path.join(root, FILE), [{"section": section, "line": text}])[1]:
        return answer("there", line=text, why="the changelog holds this line already", style=whose, notes=notes)
    return answer("written", section=section, line=text, style=whose, notes=notes)


def section_for(branch, style):
    return style["branches"].get(branch.split("/")[0], "Changed")


def shaped(style, words, named):
    """The line, in the shape the project uses; `named` is how a reader finds the issue, and with none the reference goes, with
    the brackets around it."""
    text = style["line"] if named else re.sub(r"^\s*[(\[]?{ref}[)\]]?[\s:,-]*|\s*[(\[]?{ref}[)\]]?", "", style["line"])
    return "- " + text.replace("{words}", " ".join(words.split())).replace("{ref}", named)


def changed(root, issue, mine, style, branch, say, no_line, answer):
    """The person's own words for the line of this change, or no line: only what this branch added is touched, and it is committed."""
    path = os.path.join(root, FILE)
    section, words = section_for(branch, style), say
    named = re.match(r"^\s*(%s)\s*:\s*(\S.*)$" % "|".join(SECTIONS), say or "", re.I | re.S)
    if named:
        section, words = named.group(1).capitalize(), named.group(2)
    text = shaped(style, words, issue_name.said(issue, where.home_of(root), where.place_apart(root))) if say else None
    if say and os.path.isfile(path):  # before anything is taken away: the new words may stand there as another line
        with open(path, encoding="utf-8") as fh:
            if any(same(l, text) and l not in mine[:1] for l in fh.read().splitlines()):
                raise Refused("it holds \"%s\" already; type other words" % text[2:])
    if mine:
        with open(path, encoding="utf-8", newline="") as fh:
            lines = fh.read().split("\n")
        at = [n for n, l in enumerate(lines) if l.rstrip("\r") == mine[0]]
        if len(at) != 1:
            raise Refused("the line of this change is not once in %s; nothing was written" % FILE)
        if say and not named:
            head = next((SUB.match(l.rstrip("\r")).group(1) for l in reversed(lines[:at[0]]) if SUB.match(l.rstrip("\r"))), section)
            section = head  # and it takes the place of the old line, so no other one moves
        lines[at[0]:at[0] + 1] = [text + ("\r" if lines[at[0]].endswith("\r") else "")] if say and not named else []  # the same section: in its place
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write("\n".join(lines))
    if say and (named or not mine):
        write_new(path, [{"section": section, "line": text}])
    if git(root, "status", "--porcelain", "--", FILE):
        git(root, "add", "--", FILE)
        if git(root, "commit", "-q", "-m", "docs: the changelog line of the work%s" % issue_name.tail(issue, where.home_of(root), where.place_apart(root)), "--", FILE) is None:
            raise Refused("the changelog could not be committed")
        if where.place_apart(root):
            where.keep(where.place_apart(root), commits=[git(root, "rev-parse", "HEAD").strip()])
    return answer("written", section=section, line=text) if say else answer("none", why="the person said: %s" % " ".join(no_line.split()))


def both(common, ours, theirs):
    """Theirs with the entries ours added, when each only added to `common`; None when that is not all that happened."""
    old, mine = common.splitlines(), ours.splitlines()
    if not only_added(old, mine) or not only_added(old, theirs.splitlines()):
        return None
    new = [mine[n] for tag, _, _, a, b in difflib.SequenceMatcher(a=old, b=mine, autojunk=False).get_opcodes() if tag == "insert" for n in range(a, b)]
    if any(l.strip() and l not in HEADER and not l.startswith("- ") and not SUB.match(l) and not UNRELEASED.match(l) for l in new):
        return None
    start, end = unreleased_bounds(mine)
    entries, section = [], None
    for l in mine[start:end] if start is not None else []:
        section = SUB.match(l).group(1) if SUB.match(l) else section
        if l.startswith("- ") and l in new:
            entries.append({"section": section, "line": l})
    if len(entries) != sum(l.startswith("- ") for l in new) or not all(e["section"] for e in entries):
        return None
    try:
        return add(theirs, entries)[0]
    except Refused:
        return None


def cmd_line(a):
    where.folders(a)
    config = tracker.read_config(os.path.join(a.home, a.config), root=a.home)
    client = tracker.Tracker(config)
    base = a.base or (where.record(a.place)["base"] if a.place.apart else None) or tracker.default_branch(a.repo, tracker.default_run)
    out = line(a.repo, a.issue_dir, client, base, a.say, a.no_line)
    where.leave(a.place)  # the line is this work's own, also when the run ends here
    return out


def cmd_verify(a):
    where.folders(a)
    rel = os.path.relpath(os.path.abspath(a.file), os.path.abspath(a.repo))
    done = subprocess.run(["git", "-C", a.repo, "show", "%s:%s" % (a.base, rel)], capture_output=True, text=True)
    if not os.path.isfile(a.file):
        return {"ok": done.returncode != 0, "plain": "no changelog here" if done.returncode != 0 else
                "the changelog was deleted"}
    if done.returncode != 0:
        return {"ok": True, "plain": "the changelog is new in this run"}
    with open(a.file, encoding="utf-8") as fh:
        now = fh.read()
    ok = only_added(done.stdout.splitlines(), now.splitlines())
    return {"ok": ok, "plain": "only lines were added" if ok else
            "an existing line of the changelog was changed or removed since %s" % a.base}


def main(argv):
    p = argparse.ArgumentParser(description="Write the line of a change in CHANGELOG.md, never rewrite an old one.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("add")
    s.add_argument("--file", default="CHANGELOG.md")
    s.add_argument("--section", choices=SECTIONS, required=True)
    s.add_argument("--text", required=True)
    s.add_argument("--ref")
    s.add_argument("--dry-run", action="store_true")
    v = sub.add_parser("verify")
    v.add_argument("--file", default="CHANGELOG.md")
    v.add_argument("--base", default="HEAD")
    where.arguments(v)
    w = sub.add_parser("line")
    w.add_argument("--issue-dir", required=True)
    w.add_argument("--base")
    where.arguments(w, issue=False)
    w.add_argument("--config", default=".garura/core/config.yaml")
    said = w.add_mutually_exclusive_group()
    said.add_argument("--say")
    said.add_argument("--no-line")
    a = p.parse_args(argv)
    try:
        result = {"add": cmd_add, "verify": cmd_verify, "line": cmd_line}[a.cmd](a)
    except Refused as exc:
        print(json.dumps({"ok": False, "error": str(exc), "plain": "The changelog was not changed: %s." % str(exc).rstrip(".")}))
        return 1
    except (OSError, ValueError, where.Stop, where.settings.BadSetting) as exc:
        print(json.dumps({"ok": False, "error": str(exc), "plain": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
