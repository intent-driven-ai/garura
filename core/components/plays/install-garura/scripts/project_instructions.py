#!/usr/bin/env python3
"""project_instructions.py — Garura's short instructions in a project's CLAUDE.md, between two marker lines (#1196).

    python3 project_instructions.py --target <project> --text <project-instructions.md>

A person's CLAUDE.md keeps every byte: the instructions go after it, and a re-install replaces only what stands between
the markers, wherever the person moved them. take_out, which uninstall runs, gives the file back as it was. The one line
break before the start marker is the install's own, so nothing has to be remembered. With no CLAUDE.md the file is made,
and taken away again when nothing else was written into it.

Garura's longer text of an earlier install, which filled the whole file, is replaced when nobody edited it; when a person
did, it stays, the instructions go after it and the install says so. A CLAUDE.md.new an earlier install left is removed
when it holds only that text. A CLAUDE.md that leads out of the project is not written: CLAUDE.md.new is, beside it.

Prints the file that holds the instructions. Exit 0, or 2 when a file cannot be read or written. Standard library only.
"""
import argparse
import hashlib
import os
import re
import sys

NAME = "CLAUDE.md"
START = b"<!-- garura:start \xe2\x80\x94 written by the Garura install; a re-install replaces this part, uninstall removes it -->"
START_LIKE = b"<!-- garura:start"
END = b"<!-- garura:end -->"
# the texts earlier installs wrote as the whole file, without their title line
EARLIER = {"c94083edd7bc0bf1607c3084c390e3f59f979fbe6933b2cc96a005f3ce18532c", "37e025732ca8a42cf1aaba111247dc5a5fd0d3a015edb816ec4de289b68cf66c",
           "e4a5fb4845337061b96772f9066356277a58145aabcee148dcc3acad3478ec34"}
EARLIER_WORDS = b"This project uses Garura commands. These rules tell Claude Code how to run them here."


def read(path):
    try:
        with open(path, "rb") as fh:
            return fh.read()
    except FileNotFoundError:
        return None


def write(path, data):
    with open(path, "wb") as fh:
        fh.write(data)


def is_earlier(data):
    """True for the whole text of an earlier install that nobody edited; only its title held the project's name."""
    body = re.sub(rb"(?m)^# .*\n", b"", (data or b"").replace(b"\r\n", b"\n"), count=1)
    return hashlib.sha256(body).hexdigest() in EARLIER


def span(data):
    """(start, end) of the marked part, its last line break included; None when there is none, or half of one."""
    start = data.find(START_LIKE)
    end = data.find(END, start) if start >= 0 else -1
    if end < 0:
        return None
    end += len(END)
    for line_break in (b"\r\n", b"\n"):
        if data.startswith(line_break, end):
            return start, end + len(line_break)
    return start, end


def lay(target, text, info=print):
    """Put the instructions in the project's CLAUDE.md. Returns the name of the file that holds them."""
    path, part = os.path.join(target, NAME), START + b"\n" + text.strip().encode("utf-8") + b"\n" + END + b"\n"
    if is_earlier(read(path + ".new")):
        os.remove(path + ".new")
        info("  CLAUDE.md.new: removed, an earlier install left it")
    base = os.path.realpath(target)
    if not os.path.realpath(path).startswith(base + os.sep):
        write(path + ".new", part)
        info("  CLAUDE.md leads out of the project, so it is not changed: put the text of CLAUDE.md.new into it by hand")
        return NAME + ".new"
    there = read(path)
    if there is None or is_earlier(there):
        write(path, part)
        info("  CLAUDE.md: wrote Garura's instructions" + (" in place of the longer ones of an earlier install" if there else ""))
        return NAME
    at = span(there)
    if at is None and START_LIKE in there:
        info("  CLAUDE.md: the line that ends Garura's part is gone, so nothing was changed. Take the rest of that part out and install again")
        return NAME
    write(path, there[:at[0]] + part + there[at[1]:] if at else there + b"\n" + part)
    info("  CLAUDE.md: Garura's part was brought up to date; the rest is as you wrote it" if at
         else "  CLAUDE.md: added Garura's instructions at the end; the rest is as you wrote it")
    if EARLIER_WORDS in there:
        info("  CLAUDE.md also holds the longer instructions of an earlier Garura, which were edited here. They are out of date: "
             "keep what is yours and take the rest out")
    return NAME


def take_out(target, dry=False):
    """Take the marked part out of CLAUDE.md. Returns the path when there was one, else None."""
    path = os.path.join(target, NAME)
    there = read(path) if os.path.realpath(path).startswith(os.path.realpath(target) + os.sep) else None
    at = span(there) if there else None
    if at is None:
        return None
    start, made = at[0], at[0] == 0  # the install made the file when its part is the very first thing
    before = re.sub(rb"\r?\n\Z", b"", there[:start])
    rest = before + there[at[1]:]
    if not dry:
        if made and not rest:
            os.remove(path)
        else:
            write(path, rest)
    return path


def main(argv=None):
    p = argparse.ArgumentParser(description="Put Garura's instructions into a project's CLAUDE.md.")
    p.add_argument("--target", required=True)
    p.add_argument("--text", required=True)
    a = p.parse_args(argv)
    try:
        with open(a.text, encoding="utf-8") as fh:
            print(lay(a.target, fh.read(), lambda m: print(m, file=sys.stderr)))
        return 0
    except OSError as exc:
        sys.stderr.write("project_instructions.py: %s\n" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
