#!/usr/bin/env python3
"""
check_versions.py — check the history of the architecture or the surfaces: one version in force,
every earlier version untouched, one answer per job or per property and guideline.

The position is never edited in place, so this check holds the run to that:

  - _current.yaml names exactly one version, and that version's file exists;
  - every version file (and its readable .md copy) that existed at the run's start commit is byte
    for byte the same now (read with git show), and none is gone;
  - the version numbers run 1..n with no hole, each file says its own number, the first replaces
    nothing and each later one replaces the one before it;
  - in the version in force, each job is held by one part (architecture), or each surface,
    property id and guideline id appears once per surface (surfaces);
  - every changes entry, in every version, says what changed and why.

    python3 check_versions.py --kind architecture|surfaces --folder <folder>
                              --start-head <sha> --repo . --out <W>/version-check.json

Exit: 0 ok; 1 a check failed; 2 bad input (for example git cannot read the start commit).
"""

import argparse
import os
import re
import subprocess
import sys

import design_common as c

SCRIPT = "check_versions.py"


def git(repo, *args, binary=False):
    proc = subprocess.run(["git", "-C", repo, *args], capture_output=True)
    if proc.returncode != 0:
        raise c.BadInput(f"git {' '.join(args)} failed: {proc.stderr.decode('utf-8', 'replace').strip()}")
    return proc.stdout if binary else proc.stdout.decode("utf-8", "replace")


def files_at_start(kind, repo, folder_rel, start):
    """{relative path: bytes} of the version files in the folder at the start commit."""
    pattern = re.compile(c.VERSION_RE_TEMPLATE.format(prefix=re.escape(c.KINDS[kind]["prefix"])))
    listing = git(repo, "ls-tree", "--name-only", start, folder_rel.rstrip("/") + "/")
    found = {}
    for path in listing.splitlines():
        if pattern.match(os.path.basename(path)):
            found[path] = git(repo, "show", f"{start}:{path}", binary=True)
    return found


def in_force_duplicates(kind, doc):
    problems = []
    if kind == "architecture":
        jobs = {}
        for part in c.as_list(doc.get("parts")):
            if isinstance(part, dict) and not c.blank(part.get("job")):
                jobs.setdefault(str(part["job"]).strip().lower(), []).append(str(part.get("id")))
        for job, owners in jobs.items():
            if len(owners) > 1:
                problems.append(f"Two answers are in force for the job {job!r}: parts {', '.join(owners)}.")
        ids = [str(p.get("id")) for p in c.as_list(doc.get("parts")) if isinstance(p, dict)]
        for pid in sorted({i for i in ids if ids.count(i) > 1}):
            problems.append(f"The part {pid} is in force twice.")
    else:
        sids = [str(s.get("id")) for s in c.as_list(doc.get("surfaces")) if isinstance(s, dict)]
        for sid in sorted({i for i in sids if sids.count(i) > 1}):
            problems.append(f"The surface {sid} is in force twice.")
        for s in c.as_list(doc.get("surfaces")):
            if not isinstance(s, dict):
                continue
            for what in ("properties", "guidelines"):
                ids = [str(x.get("id")) for x in c.as_list(s.get(what)) if isinstance(x, dict)]
                for dup in sorted({i for i in ids if ids.count(i) > 1}):
                    label = "property" if what == "properties" else "guideline"
                    problems.append(f"Two answers are in force for {label} {s.get('id')}/{dup}.")
    return problems


def check(args):
    repo = os.path.abspath(args.repo)
    folder = args.folder if os.path.isabs(args.folder) else os.path.join(repo, args.folder)
    folder_rel = os.path.relpath(folder, repo)
    problems = []

    # Earlier versions untouched.
    start_files = files_at_start(args.kind, repo, folder_rel, args.start_head)
    unchanged = []
    for rel, data in sorted(start_files.items()):
        path = os.path.join(repo, rel)
        if not os.path.isfile(path):
            problems.append(f"{rel} existed at the start of the run and is gone.")
            continue
        with open(path, "rb") as fh:
            if fh.read() != data:
                problems.append(f"{rel} was edited; a version file is never changed after it is written.")
            else:
                unchanged.append(rel)

    # Numbers, replaces, in force.
    numbers = c.list_versions(args.kind, folder)
    if numbers and numbers != list(range(1, len(numbers) + 1)):
        problems.append(f"The version numbers are {numbers}; they must run 1..{len(numbers)} with no hole.")
    docs = {}
    for n in numbers:
        doc = c.read_yaml(os.path.join(folder, c.version_name(args.kind, n)), "version file")
        docs[n] = doc
        if doc.get("version") != n:
            problems.append(f"{c.version_name(args.kind, n)} says version {doc.get('version')!r}.")
        expected = None if n == 1 else n - 1
        if doc.get("replaces") != expected:
            problems.append(f"Version {n} replaces {doc.get('replaces')!r}; it must replace {expected!r}.")
        for i, change in enumerate(c.as_list(doc.get("changes")), 1):
            if not isinstance(change, dict) or c.blank(change.get("why")):
                problems.append(f"Version {n}, change {i}, does not say why.")
        if not os.path.isfile(os.path.join(folder, c.version_name(args.kind, n, "md"))):
            problems.append(f"Version {n} has no readable copy ({c.version_name(args.kind, n, 'md')}).")

    in_force = c.current_version(folder) if os.path.isdir(folder) else None
    if in_force is None:
        if numbers:
            problems.append(f"Versions exist but {c.CURRENT_FILE} names none in force.")
    elif in_force not in docs:
        problems.append(f"{c.CURRENT_FILE} names version {in_force}, which has no file.")
    else:
        problems += in_force_duplicates(args.kind, docs[in_force])

    return {"kind": args.kind, "start_head": args.start_head, "versions": numbers, "in_force": in_force,
            "unchanged_since_start": unchanged, "problems": problems}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the version history and the version in force.")
    c.add_kind_arg(ap)
    ap.add_argument("--folder", required=True)
    ap.add_argument("--start-head", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        report = check(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
