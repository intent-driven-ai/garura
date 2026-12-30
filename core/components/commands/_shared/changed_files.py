#!/usr/bin/env python3
"""Which files under a folder changed between two moments, as git and the disk have them, whoever says what about it.

A command that lets a sub-agent change files makes a list before it starts and one after, and reads the difference:

    before = changed_files.listed(root, folder)      {path from the root: its fingerprint}
    changed_files.differ(before, changed_files.listed(root, folder))      the paths that were changed, added or removed

listed takes every file git knows, and every new one it does not ignore; a link counts as a link, and what it leads to is not read. In a
folder that is in no git repository nothing is ignored, so every file on the disk counts.

Python 3, standard library only. Not run on its own.
"""
import contextlib
import hashlib
import os
import subprocess


def listed(root, folder):
    """{path from the root: what it holds, as a fingerprint, or where it leads when it is a link} of every file under the folder."""
    done = subprocess.run(["git", "-C", root, "--literal-pathspecs", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", folder], capture_output=True)
    names = os.fsdecode(done.stdout).split("\0") if done.returncode == 0 else on_disk(root, folder)
    out = {}
    for path in filter(None, names):
        full = os.path.join(root, path)
        if os.path.islink(full):
            out[path] = "a link to " + os.readlink(full)
        elif os.path.isfile(full):
            with contextlib.suppress(OSError), open(full, "rb") as fh:  # somebody else may take it away in this moment
                out[path] = hashlib.sha256(fh.read()).hexdigest()
    return out


def on_disk(root, folder):
    return [os.path.relpath(os.path.join(at, name), root) for at, folders, names in os.walk(os.path.join(root, folder))
            for name in names + [f for f in folders if os.path.islink(os.path.join(at, f))]]


def differ(before, after):
    """The paths, sorted, that are not the same in two such lists."""
    return sorted(p for p in {**before, **after} if before.get(p) != after.get(p))
