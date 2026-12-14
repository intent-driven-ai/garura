#!/usr/bin/env python3
"""persons_files.py — what a person already had where Garura lays a part is kept, and put back.

A path that exists and that no earlier Garura manifest lists is the person's own. Before Garura's part takes
its place it is moved beside it, as `<name>.before-garura`, and the install says so; uninstall puts it back. A
kept folder's SKILL.md gets the same ending, or the host would load a second skill of the same name. When what
was there is the same, byte for byte, as what Garura lays, it was Garura's, and nothing is kept.

install.py's adapters use Keeper. The public installer (installer/install.sh) runs the same code:

    python3 persons_files.py aside  --target <project> --path <relative path>
    python3 persons_files.py record --target <project> --components <path> ... [--surface CLAUDE.md|CLAUDE.md.new]
                                    [--context <folder>] [--files <path> ...]

aside   makes room for one part, and notes it in the install manifest at once
record  writes the manifest of the install, so uninstall can reverse it and the next install knows its own parts

Exit 0, or 2 when a file cannot be read or moved. Python 3, standard library only.
"""
import argparse
import json
import os
import shutil
import sys

SUFFIX = ".before-garura"
MANIFEST = os.path.join(".garura", "install-manifest.json")


def read_record(target):
    try:
        with open(os.path.join(target, MANIFEST), encoding="utf-8") as fh:
            record = json.load(fh).get("record")
        return record if isinstance(record, dict) else {}
    except (OSError, ValueError, AttributeError):
        return {}


def write_record(target, record):
    path = os.path.join(target, MANIFEST)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"installer": "install-garura", "version": 2, "record": record}, fh, indent=2)
        fh.write("\n")


def owned(record):
    """The paths an earlier install laid, as its manifest names them (its first form kept names only)."""
    paths = list(record.get("components") or [])
    if "components" not in record:
        paths += [".claude/skills/%s" % n for k in ("skills", "plays", "commands") for n in record.get(k) or []]
        paths += [".claude/agents/%s" % n for n in record.get("agents") or []]
    return {os.path.normpath(p) for p in paths}


def inside(target, rel):
    """The full path of something a manifest names, or None when it is not inside the project."""
    base = os.path.abspath(target)
    full = os.path.normpath(os.path.join(base, rel))
    return full if full.startswith(base + os.sep) else None


def _flip(folder, hide):
    """Give a kept folder's SKILL.md the ending that keeps the host from loading it, or take it off again."""
    a, b = os.path.join(folder, "SKILL.md"), os.path.join(folder, "SKILL.md" + SUFFIX)
    if os.path.isdir(folder) and not os.path.islink(folder) and os.path.lexists(a if hide else b):
        os.rename(*((a, b) if hide else (b, a)))


def _bytes(path):
    """{a file inside: its bytes} of a file or a folder; caches are nobody's."""
    if not os.path.isdir(path):
        with open(path, "rb") as fh:
            return {"": fh.read()}
    out = {}
    for at, dirs, names in os.walk(path):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for name in names:
            with open(os.path.join(at, name), "rb") as fh:
                out[os.path.relpath(os.path.join(at, name), path).replace("SKILL.md" + SUFFIX, "SKILL.md")] = fh.read()
    return out


class Keeper:
    """Makes room for the parts of one install. `kept` is what the manifest records."""

    def __init__(self, target, info=print):
        record = read_record(target)
        self.target, self.info, self.owned = target, info, owned(record)
        self.kept = [k for k in record.get("kept") or [] if os.path.lexists(os.path.join(target, k["kept"]))]
        self.new = []

    def aside(self, rel, **more):
        """Move what a person has at `rel` out of the way. Garura's own parts stay where they are."""
        full = os.path.join(self.target, rel)
        if not os.path.lexists(full) or os.path.normpath(rel) in self.owned:
            self.owned.add(os.path.normpath(rel))
            return None
        kept, n = rel + SUFFIX, 1
        while os.path.lexists(os.path.join(self.target, kept)):
            n += 1
            kept = "%s%s-%d" % (rel, SUFFIX, n)
        os.rename(full, os.path.join(self.target, kept))
        _flip(os.path.join(self.target, kept), hide=True)
        entry = dict({"path": rel, "kept": kept}, **more)
        self.new.append(entry)
        self.owned.add(os.path.normpath(rel))
        return entry

    def text_of(self, rel):
        """The text of the person's own file at `rel`, kept now or by an earlier install, or None."""
        for entry in self.new + self.kept:
            if entry["path"] == rel and os.path.isfile(os.path.join(self.target, entry["kept"])):
                with open(os.path.join(self.target, entry["kept"]), encoding="utf-8") as fh:
                    return fh.read()
        return None

    def settle(self):
        """Once the parts are laid: what is the same as Garura's part was Garura's. Says what is kept, and returns it."""
        for entry in self.new:
            path, kept = (os.path.join(self.target, entry[k]) for k in ("path", "kept"))
            if os.path.exists(path) and os.path.exists(kept) and _bytes(path) == _bytes(kept):
                shutil.rmtree(kept) if os.path.isdir(kept) and not os.path.islink(kept) else os.remove(kept)
                continue
            self.kept.append(entry)
            self.info("  KEPT YOURS: %s was there already. It is now %s, and uninstall puts it back." % (entry["path"], entry["kept"]))
        self.new = []
        return self.kept


def put_back(target, entries, info=print, dry=False):
    """Give the person back what was kept. Returns the entries that could not go back."""
    left = []
    for entry in entries:
        path, kept = inside(target, entry["path"]), inside(target, entry["kept"])
        if not path or not kept or not os.path.lexists(kept):
            continue
        if os.path.lexists(path) and not dry:
            info("  your own %s stays at %s, because something else is in its place now" % (entry["path"], entry["kept"]))
            left.append(entry)
            continue
        info("  %s your own %s" % ("would put back" if dry else "put back", entry["path"]))
        if not dry:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            _flip(kept, hide=False)
            os.rename(kept, path)
    return left


def main(argv=None):
    p = argparse.ArgumentParser(description="Keep what a person had where Garura lays a part.")
    p.add_argument("do", choices=("aside", "record"))
    p.add_argument("--target", required=True)
    p.add_argument("--path")
    p.add_argument("--components", nargs="*", default=[])
    p.add_argument("--files", nargs="*", default=[])
    p.add_argument("--surface")
    p.add_argument("--context")
    a = p.parse_args(argv)
    try:
        if a.do == "aside":
            keeper = Keeper(a.target)
            entry = keeper.aside(a.path)
            if entry:  # noted at once, so an install that stops here still gives it back
                record = read_record(a.target)
                write_record(a.target, dict(record, components=record.get("components") or [], kept=keeper.kept + [entry]))
            return 0
        record = read_record(a.target)
        keeper = Keeper(a.target)
        before = {k["kept"] for k in record.get("settled") or []}
        keeper.new, keeper.kept = [k for k in keeper.kept if k["kept"] not in before], [k for k in keeper.kept if k["kept"] in before]
        kept = keeper.settle()
        gone = [c for c in record.get("components") or [] if c not in a.components and os.path.lexists(os.path.join(a.target, c))]
        here = lambda *paths: [f for f in paths if os.path.exists(os.path.join(a.target, f))]  # noqa: E731
        tools = os.path.join(".garura", "core", "tools")
        names = sorted(os.listdir(os.path.join(a.target, tools))) if here(tools) else []
        # "memory" below is the context tool's folder in an older install: never recorded as a tool of today
        write_record(a.target, {
            "tool": "claude", "components": a.components + gone, "instruction_surface": a.surface, "context": a.context, "global_files": [],
            "config": (here(".garura/core/config.yaml") or [None])[0], "status_gitignore": (here(".garura/.gitignore") or [None])[0],
            "tools": [os.path.join(tools, n) for n in names if n not in ("context", "memory") and os.path.isdir(os.path.join(a.target, tools, n))],
            "tools_gitignore": (here(os.path.join(tools, ".gitignore")) or [None])[0],
            "context_system": {"tool": (here(os.path.join(tools, "context")) or [None])[0], "guide": (here(".claude/rules/garura-context.md") or [None])[0]},
            "files": here(*a.files), "kept": kept, "settled": kept})
        return 0
    except OSError as exc:
        sys.stderr.write("persons_files.py: %s\n" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
