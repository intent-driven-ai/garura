#!/usr/bin/env python3
"""Put a lowered quality bar back as it was before the change, and prove the floor guard is clean of it (S19).

Usage:
    python3 restore_bar.py --finding <W>/finding.json --out <W>/checks/restore.json [--check] [--repo .]

The finding is one the floor guard made: a threshold lowered, a test skipped or deleted, a checker
silenced, work left unfinished, an exception added. "Before" is the commit the change started from
(`base` in finding.json), so what comes back comes from git and not from memory:
  - a deleted test file comes back whole;
  - a line that was changed reads again as it did;
  - a line that was taken out stands again where it stood;
  - a mark on a line of its own (a skip, a suppression comment, a row under Exceptions) goes.
It changes nothing else in the file. Where git holds no line to put back, it changes nothing and names
the place under "by_hand": the skip or the suppression came with a new line of code. Take the mark off
by hand, or, when the new code is what is unfinished, fix the finding as wrong behaviour. Then run it
with --check, which only looks.

The proof: the floor guard, from `base`, finds nothing of this finding any more, and nothing that it did
not find when the run started. What it still finds of other findings is named in "left".

Nothing is put back before the person said yes to the page that says what comes back.

It prints one line of JSON, also kept in --out: {"ok", "files": [the files this finding may change],
"restored": [...], "by_hand": [...], "clean": true when the guard finds nothing at all, "left": [...],
"new": [...], "plain"}. Exit 0 proved, 1 not yet, 2 it cannot run.

Python 3, standard library only.
"""
import argparse
import difflib
import os
import re
import sys

from fix_common import BadInput, bad, bar_problem, emit, folders, git, git_plain, read_json, where

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import floor_guard as fg  # noqa: E402

HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
OWN_LINE = re.compile(r"^\s*(?:#|//|/\*|<!--|@|\[|\|)")
ALIKE = 0.6


def guard(repo, base, commit=None):
    """The floor guard's findings from `base` to a commit, or to the working tree."""
    if commit:
        text = git(repo, *git_plain.PLAIN, "diff", "--no-color", "--unified=0", base, commit)
    else:
        text = fg.diff_from_git(repo, base)

    def now(path):
        try:
            if commit:
                return git(repo, "show", "%s:%s" % (commit, path))
            with open(os.path.join(repo, path), encoding="utf-8") as fh:
                return fh.read()
        except (BadInput, OSError):
            return None
    return fg.scan(fg.own(fg.parse_diff(text), repo, base)[0], now)


def mine(finding, hits):
    """The guard's findings this finding of the review is about."""
    what, move, path = str(finding.get("what") or ""), finding.get("move"), finding.get("file")
    hits = [h for h in hits if move in (None, h["move"])]
    by_words = [h for h in hits if h["file"] == path and h["text"] and h["text"] in what]
    if by_words and move != 2:
        return by_words
    in_file = [h for h in hits if h["file"] == path]
    near = [h for h in in_file if finding.get("line") and h["line"] and abs(h["line"] - finding["line"]) <= 10]
    if near and move != 2:
        return near
    # one finding of a reviewer can be about the deleted tests of several files, named in its words
    named = [h for h in hits if os.path.splitext(os.path.basename(h["file"]))[0] in what]
    return in_file + [h for h in named if h not in in_file]


def hunks_of(repo, base, path):
    out = []
    for line in git(repo, "diff", "--no-color", "--no-renames", "--unified=0", base, "--", path).splitlines():
        m = HUNK.match(line)
        if m:
            out.append({"at": int(m.group(3)), "count": int(m.group(4) or 1), "removed": [], "added": []})
        elif out and line[:1] == "-":
            out[-1]["removed"].append(line[1:])
        elif out and line[:1] == "+":
            out[-1]["added"].append(line[1:])
    return out


def before_of(line, removed):
    """The line this one was before the change, or None."""
    key = fg.key_of(line)
    same_key = [r for r in removed if key and fg.key_of(r) == key]
    if same_key:
        return same_key[0]
    ranked = sorted(removed, key=lambda r: -difflib.SequenceMatcher(None, r, line).ratio())
    return ranked[0] if ranked and difflib.SequenceMatcher(None, ranked[0], line).ratio() >= ALIKE else None


def edits_for(hit, hunks):
    """[(first line, how many, the lines that go there)] that undo one finding of the guard, or None."""
    if hit["kind"] == "assertions":
        lost = [h for h in hunks if any(fg.ASSERTION.search(r) for r in h["removed"])]
        if not lost or any(fg.ASSERTION.search(a) for h in lost for a in h["added"]):
            return None  # the hunk holds new checks too; putting it back would lose them
        return [(h["at"] + (0 if h["count"] else 1), h["count"], h["removed"]) for h in lost]
    if hit["text"].startswith("removed: "):
        gone = hit["text"][len("removed: "):]
        for h in hunks:
            old = next((r for r in h["removed"] if r.strip()[:200] == gone[:200]), None)
            if old is None:
                continue
            for i, line in enumerate(h["added"]):
                if before_of(line, [old]) == old:
                    return [(h["at"] + i, 1, [old])]
            return [(h["at"] + (0 if h["count"] else 1), 0, [old])]
        return None
    for h in hunks:
        if h["count"] and h["at"] <= hit["line"] < h["at"] + h["count"]:
            line = h["added"][hit["line"] - h["at"]]
            old = before_of(line, h["removed"])
            if old is not None:
                return [(hit["line"], 1, [old])]
            return [(hit["line"], 1, [])] if OWN_LINE.match(line) else None
    return None


def restore(repo, base, hits):
    """(what was put back, what a person or the session must do by hand)."""
    done, by_hand = [], []
    for path in sorted({h["file"] for h in hits}):
        here = [h for h in hits if h["file"] == path]
        if any(h["kind"] == "deleted-test" for h in here):
            git(repo, "restore", "--source", base, "--worktree", "--", path)
            done.append("%s is back" % path)
            continue
        hunks, edits = hunks_of(repo, base, path), []
        for h in here:
            found = edits_for(h, hunks)
            if found is None:
                by_hand.append({"file": path, "line": h["line"], "text": h["text"], "kind": h["kind"]})
            else:
                edits += [e for e in found if e not in edits]
                done.append("%s: %s" % (path, h["text"]))
        if edits:
            full = os.path.join(repo, path)
            with open(full, encoding="utf-8", newline="") as fh:  # each line keeps the ending it has
                lines = fh.read().split("\n")
            at = {}
            for first, count, put in edits:  # lines that go back in one place keep their order
                was = at.get((first, count), [])
                at[(first, count)] = was + put if not count else put
            for (first, count), put in sorted(at.items(), key=lambda e: e[0], reverse=True):
                near = lines[min(first, len(lines)) - 1] or lines[max(first - 2, 0)]
                end = "\r" if near.endswith("\r") else ""
                lines[first - 1:first - 1 + count] = [line.rstrip("\r") + end for line in put]
            with open(full, "w", encoding="utf-8", newline="") as fh:
                fh.write("\n".join(lines))
    return done, by_hand


def same(a, b):
    return (a["move"], a["kind"], a["file"]) == (b["move"], b["kind"], b["file"]) and \
        (a["kind"] == "assertions" or a["text"] == b["text"])


def run(args):
    f = read_json(args.finding, "finding")
    if not f.get("base") or not f.get("start_head"):
        raise BadInput("finding.json names no base; write it with findings.py take")
    before = guard(args.repo, f["base"], f["start_head"])
    hits = mine(f, before)
    if not hits:
        return {"ok": False, "files": [], "restored": [], "by_hand": [], "clean": not before, "left": [], "new": [],
                "plain": "The floor guard finds nothing of %s in the change as it stood when the run started." % f.get("id")}
    done, by_hand = ([], []) if args.check else restore(args.repo, f["base"], [h for h in hits if any(
        same(h, n) for n in guard(args.repo, f["base"]))])
    after = guard(args.repo, f["base"])
    still = [n for n in after if any(same(n, h) for h in hits)]
    new = [n for n in after if not any(same(n, b) for b in before)]
    out = {"ok": not still and not new, "files": sorted({h["file"] for h in hits}), "restored": done, "by_hand": by_hand,
           "clean": not after, "left": [n for n in after if n not in still and n not in new], "new": new}
    if out["ok"]:
        out["plain"] = "The quality bar stands again as it did before the change, and the floor guard %s." % (
            "is clean" if out["clean"] else "finds nothing more of this finding")
    else:
        out["plain"] = "Not yet: " + "; ".join("%s:%s %s" % (n["file"], n["line"], n["text"]) for n in still + new) + "."
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="Put a lowered quality bar back as it was.")
    p.add_argument("--finding", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--check", action="store_true")
    where.arguments(p)
    args = p.parse_args(argv)
    try:
        folders(args)
        waits = bar_problem(os.path.relpath(os.path.dirname(os.path.abspath(args.finding)), os.path.abspath(args.home or ".")), args.home or ".")
        if waits:  # nothing changes before the person's yes, and no setting skips it
            return emit({"ok": False, "files": [], "restored": [], "by_hand": [], "plain": waits + "."}, args.out)
        return emit(run(args), args.out)
    except (BadInput, fg.CannotRead, OSError) as exc:
        return bad("restore_bar.py", exc)


if __name__ == "__main__":
    sys.exit(main())
