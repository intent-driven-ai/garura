#!/usr/bin/env python3
"""Move a project's earlier Garura work into the layout under .garura/ (#1119).

Before #1119 the commands wrote five places at the project's root and made their own folders inside an
issue's folder. The install moves each one into the layout that _shared/places.py reads from the config:

    product/                       -> <product>                 the product model
    design/ux/                     -> <ux>                      the screens and the design system
    design/<anything else>         -> <arch>/<the same name>    the technical design, DESIGN.md and its files
    CONSTRAINTS.md                 -> <arch>/CONSTRAINTS.md     the quality bar
    docs/adr/                      -> <arch>/adr/               the decision records, only when they are Garura's
    (<product>, <ux> and <arch> are the folders of the repository's one product, else of <name>, the repository's
    folder name: see #1137 below)
    tasks/plan.md, tasks/todo.md   -> <I>/specs/                of the issue in the branch's name, else _unfiled
    <I>/runs/                      -> <I>/evidence/             and runs/accepted.md -> <I>/review/accepted.md
    <I>/status/                    -> <I>/checkpoint/
    <I>/briefs/                    -> <I>/context/briefs/
    <I>/eval/                      -> <I>/evidence/eval/        the hidden eval
    <I>/issue.md                   -> <I>/specs/issue.md        the local tracker's issue
    <I>/comments.md, <I>/pr.json   -> <I>/review/               its comments and its pull request

Since #1137 each product has a folder of its own under each of the three product places. A model kept directly
in the product place (an _index.yaml at its top) moves into <product>/<name>/, with <name> the repository's folder
name, and what sits loose in <ux> and <arch> moves into <ux>/<name>/ and <arch>/<name>/ of the one product the
repository holds (or <name> when it holds none). With several products, loose ux and arch files stay, and the answer
says so. This step runs in Garura's own source repository too: its .garura/ is an installed copy.

Rules:
  - In a git repository a tracked file moves with `git mv`, so its history follows it; a file git does not
    track, and every file of a project that is no git repository, moves with a plain rename. Nothing is
    ever deleted: a folder is taken away only once it is empty.
  - A place whose new place is there already is not moved, and the answer says so.
  - docs/adr/ moves only when every record in it is Garura's: it carries the header lines Garura's
    template writes (**Level:**, **ICE impact:**, **Business intent check:**) at a project level
    (product, capability or feature). A folder that holds any other record stays, and the answer says so.
  - tasks/ moves only its plan.md and todo.md; anything else in it stays and is named.
  - The local tracker's files are kept out of git (.git/info/exclude); the install adds their new places there
    too, so a moved file never shows up as a change to commit.
  - Garura's own source repository (it has core/components/commands/) is never moved: its root folders are
    Garura's code, not a project's work.

    plan(target)      [{"from", "to", "how"}], and what stays with why ([{"path", "why"}])
    move(target)      does the plan; {"moved": [...], "left": [...], "lines": [the words printed]}

    python3 layout_move.py --target <project> [--dry-run]     prints the lines, then one line of JSON

Python 3, standard library only.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for shared in (os.path.join(HERE, "..", "..", "..", "commands", "_shared"),):
    if os.path.isdir(shared):
        sys.path.insert(0, os.path.abspath(shared))
import places  # noqa: E402

GARURA_HEADER = ("Level", "ICE impact", "Business intent check")
PROJECT_LEVELS = ("product", "capability", "feature")
RECORD = re.compile(r"^\d{3}-.+\.md$")
FIELD = re.compile(r"^\*\*([A-Za-z][A-Za-z ]*):\*\*\s*(.*)$", re.M)
OLD_IN_ISSUE = {"runs": "evidence", "status": "checkpoint", "briefs": "briefs", "eval": "eval"}
# the local tracker's files, which sat loose in an issue's folder, and the place that holds each now
TRACKER_FILES = {"issue.md": "specs", "comments.md": "review", "pr.json": "review"}
BRANCH_ISSUE = re.compile(r"^[\w.-]+/(\d+)-")


def git(target, *args):
    p = subprocess.run(["git", "-C", target] + list(args), capture_output=True, text=True)
    return p.returncode, p.stdout


def is_git(target):
    code, out = git(target, "rev-parse", "--show-toplevel")
    return code == 0 and os.path.realpath(out.strip()) == os.path.realpath(target)


def tracked(target, rel):
    return git(target, "ls-files", "--error-unmatch", "--", rel)[0] == 0


def files_under(target, rel):
    """Every file under a folder, relative to the target, in order."""
    full = os.path.join(target, rel)
    if os.path.isfile(full):
        return [rel]
    out = []
    for root, dirs, names in os.walk(full):
        dirs.sort()
        for name in sorted(names):
            out.append(os.path.relpath(os.path.join(root, name), target))
    return out


def is_garura_record(text):
    fields = {k.strip(): v.strip() for k, v in FIELD.findall(text)}
    if not all(h in fields for h in GARURA_HEADER):
        return False
    return fields["Level"].split()[0].strip("*").lower() in PROJECT_LEVELS


def adr_folder(target):
    """(True, None) when docs/adr/ holds only Garura's records; else (False, why)."""
    folder = os.path.join(target, "docs", "adr")
    names = sorted(os.listdir(folder))
    records = [n for n in names if RECORD.match(n)]
    others = [n for n in names if n not in records and n != "_index.md"]
    if not records:
        return False, "docs/adr/ holds no numbered decision record, so it is not Garura's"
    foreign = []
    for name in records:
        with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as fh:
            if not is_garura_record(fh.read()):
                foreign.append(name)
    if foreign:
        return False, ("docs/adr/ holds records Garura did not write (%s), so it stays where it is; Garura keeps "
                       "its own records in %s" % (", ".join(foreign[:3]) + (" and more" if len(foreign) > 3 else ""),
                                                   places.path("adr", target)))
    if others:
        return False, "docs/adr/ holds other files (%s), so it stays where it is" % ", ".join(others[:3])
    return True, None


def branch_issue(target):
    code, out = git(target, "rev-parse", "--abbrev-ref", "HEAD")
    m = BRANCH_ISSUE.match(out.strip()) if code == 0 else None
    return m.group(1) if m else "_unfiled"


def plan(target):
    """(moves, left): what moves where, and what stays and why."""
    target = os.path.abspath(target)
    moves, left = [], []
    if os.path.isdir(os.path.join(target, "core", "components", "commands")):
        return [], [{"path": ".", "why": "this is Garura's own source repository, so its folders are Garura's code and stay"}]

    def add(src, dst):
        moves.append({"from": src, "to": dst})

    have = places.products(target)
    owner = have[0] if len(have) == 1 else default_name(target)  # the product the earlier work belongs to (#1137)
    if os.path.isdir(os.path.join(target, "product")):
        add("product", places.path("product", target, product=owner))
    design = os.path.join(target, "design")
    if os.path.isdir(design):
        for name in sorted(os.listdir(design)):
            if name == "ux":
                add("design/ux", places.path("ux", target, product=owner))
            else:
                add("design/" + name, places.path("arch", target, product=owner) + "/" + name)
    if os.path.isfile(os.path.join(target, "CONSTRAINTS.md")):
        add("CONSTRAINTS.md", places.path("constraints", target, product=owner))
    if os.path.isdir(os.path.join(target, "docs", "adr")):
        ours, why = adr_folder(target)
        if ours:
            add("docs/adr", places.path("adr", target, product=owner))
        else:
            left.append({"path": "docs/adr", "why": why})
    tasks = os.path.join(target, "tasks")
    if os.path.isdir(tasks):
        issue = branch_issue(target)
        for name in sorted(os.listdir(tasks)):
            if name in ("plan.md", "todo.md"):
                add("tasks/" + name, places.path("plan" if name == "plan.md" else "todo", target, issue=issue))
            else:
                left.append({"path": "tasks/" + name, "why": "it is not the plan or the task list Garura wrote, so it stays"})
    issues = os.path.join(target, places.path("issues", target))
    for n in sorted(os.listdir(issues)) if os.path.isdir(issues) else []:
        folder = os.path.join(issues, n)
        if not os.path.isdir(folder):
            continue
        rel = os.path.relpath(folder, target)
        for old, word in OLD_IN_ISSUE.items():
            if not os.path.isdir(os.path.join(folder, old)):
                continue
            if old == "runs":
                for name in sorted(os.listdir(os.path.join(folder, old))):
                    to = places.path("review" if name == "accepted.md" else "evidence", target, issue_dir=rel)
                    add("%s/runs/%s" % (rel, name), "%s/%s" % (to, name))
            else:
                add("%s/%s" % (rel, old), places.path(word, target, issue_dir=rel))
        for name, word in TRACKER_FILES.items():
            if os.path.isfile(os.path.join(folder, name)):
                add("%s/%s" % (rel, name), "%s/%s" % (places.path(word, target, issue_dir=rel), name))
    return moves, left


def exclude_tracker_files(target):
    """Add the local tracker's places to the repository's own ignore list, as the tracker itself does."""
    code, out = git(target, "rev-parse", "--git-path", "info/exclude")
    if code != 0:
        return
    path = os.path.join(target, out.strip())
    issues = places.path("issues", target)
    lines = ["**/%s/*/%s/%s" % (issues, places.in_issue(word, target), name) for name, word in TRACKER_FILES.items()]
    text = ""
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    missing = [l for l in lines if l not in text.splitlines()]
    if missing:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(("" if not text or text.endswith("\n") else "\n")
                     + "# Garura's local tracker: issues, comments and pull requests kept as files\n" + "\n".join(missing) + "\n")


def expand(target, move):
    """The one move as file moves: (from file, to file) for each file under it."""
    src, dst = move["from"], move["to"]
    return [(f, dst + f[len(src):]) for f in files_under(target, src)]


def default_name(target):
    """The name of a product nobody named: the repository's folder name, in lower case with hyphens."""
    return places.name_of(os.path.basename(os.path.realpath(target))) or "product"


def product_plan(target):
    """(moves, left, name): what moves into a product's own folder (#1137), what stays and why, and the product that
    loose files belong to."""
    where = places.settings.places_of(target)
    name = default_name(target)
    moves, left = [], []

    def loose(word, keep):
        folder = os.path.join(target, where[word])
        if not os.path.isdir(folder):
            return []
        return [e for e in sorted(os.listdir(folder)) if not e.startswith(".") and e not in keep]

    if places.single(target):
        moves += [{"from": where["product"] + "/" + e, "to": "%s/%s/%s" % (where["product"], name, e), "place": "product"}
                  for e in loose("product", ())]
        owners = [name]
    else:
        owners = places.products(target)
    for word in ("ux", "arch"):
        found = loose(word, owners)
        if found and len(owners) > 1:
            left.append({"path": where[word], "why": "it holds files of no one product (%s) while the repository holds the "
                         "products %s, so they stay; move each into its product's folder by hand" % (", ".join(found[:3]), ", ".join(owners))})
            continue
        owner = owners[0] if owners else name
        moves += [{"from": where[word] + "/" + e, "to": "%s/%s/%s" % (where[word], owner, e), "place": word} for e in found]
    return moves, left, name


def move(target, dry_run=False):
    target = os.path.abspath(target)
    moves, left = plan(target)
    in_git = is_git(target)
    if in_git and not dry_run and any(os.path.basename(m["from"]) in TRACKER_FILES for m in moves):
        exclude_tracker_files(target)
    moved, lines = [], []
    for m in moves:
        pairs = expand(target, m)
        if os.path.lexists(os.path.join(target, m["to"])):
            left.append({"path": m["from"], "why": "%s is there already, so %s was not moved; move it by hand" % (m["to"], m["from"])})
            continue
        how = []
        for src, dst in pairs:
            if dry_run:
                continue
            os.makedirs(os.path.dirname(os.path.join(target, dst)), exist_ok=True)
            if in_git and tracked(target, src):
                code, _ = git(target, "mv", "--", src, dst)
                if code != 0:
                    os.rename(os.path.join(target, src), os.path.join(target, dst))
                    how.append("moved")
                else:
                    how.append("git mv")
            else:
                os.rename(os.path.join(target, src), os.path.join(target, dst))
                how.append("moved")
        if not dry_run:
            remove_empty(target, m["from"])
        way = "git mv" if how and set(how) == {"git mv"} else "moved" if how else "would move"
        moved.append({"from": m["from"], "to": m["to"], "files": len(pairs), "how": way})
        lines.append("  %s %s -> %s (%d file%s)" % (way, m["from"], m["to"], len(pairs), "" if len(pairs) == 1 else "s"))
    if not dry_run:
        olds = {os.path.dirname(m["from"]) for m in moved if m["from"].endswith("/runs/" + os.path.basename(m["from"]))}
        for parent in ["design", "docs", "tasks"] + sorted(olds):
            full = os.path.join(target, parent)
            if os.path.isdir(full) and not os.listdir(full):
                os.rmdir(full)
    split, kept_back, _ = product_plan(target)
    left += kept_back
    per_place = {}
    for m in split:
        if os.path.lexists(os.path.join(target, m["to"])):
            left.append({"path": m["from"], "why": "%s is there already, so %s was not moved; move it by hand" % (m["to"], m["from"])})
            continue
        pairs = expand(target, m)
        how = []
        for src, dst in ([] if dry_run else pairs):
            os.makedirs(os.path.dirname(os.path.join(target, dst)), exist_ok=True)
            if in_git and tracked(target, src) and git(target, "mv", "--", src, dst)[0] == 0:
                how.append("git mv")
            else:
                os.rename(os.path.join(target, src), os.path.join(target, dst))
                how.append("moved")
        if not dry_run:
            remove_empty(target, m["from"])
        way = "git mv" if how and set(how) == {"git mv"} else "moved" if how else "would move"
        moved.append({"from": m["from"], "to": m["to"], "files": len(pairs), "how": way})
        place = per_place.setdefault(m["place"], {"from": os.path.dirname(m["from"]), "to": os.path.dirname(m["to"]), "files": 0, "how": set()})
        place["files"] += len(pairs)
        place["how"].add(way)
    for word in ("product", "ux", "arch"):
        if word in per_place:
            p = per_place[word]
            way = "would move" if p["how"] == {"would move"} else "git mv" if p["how"] == {"git mv"} else "moved"
            lines.append("  %s %s -> %s (%d file%s): %s" % (way, p["from"], p["to"], p["files"], "" if p["files"] == 1 else "s", {
                "product": "the product model now has a folder of its own",
                "ux": "the screens belong to that product", "arch": "the design and the decision records belong to that product"}[word]))
    for entry in left:
        lines.append("  left %s: %s" % (entry["path"], entry["why"]))
    if moved or left:
        lines.insert(0, "layout: Garura's earlier work moved into .garura/" if moved else "layout: nothing was moved")
    return {"ok": True, "moved": moved, "left": left, "lines": lines}


def remove_empty(target, rel):
    """Take away a folder that holds nothing now, and the empty folders inside it; never a file."""
    full = os.path.join(target, rel)
    if not os.path.isdir(full):
        return
    for root, dirs, files in os.walk(full, topdown=False):
        if not os.listdir(root):
            os.rmdir(root)


def main(argv=None):
    p = argparse.ArgumentParser(description="Move a project's earlier Garura work into the layout under .garura/.")
    p.add_argument("--target", required=True)
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(argv)
    out = move(a.target, a.dry_run)
    for line in out["lines"]:
        print(line)
    print(json.dumps({k: v for k, v in out.items() if k != "lines"}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
