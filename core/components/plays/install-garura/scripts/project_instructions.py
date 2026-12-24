#!/usr/bin/env python3
"""project_instructions.py — Garura's short instructions in a project's CLAUDE.md, between two marker lines (#1196).

    python3 project_instructions.py --target <project> --text <project-instructions.md>

A person's CLAUDE.md keeps every byte: the instructions go after it, and a re-install replaces only what stands between
the markers, wherever the person moved them. take_out, which uninstall runs, gives the file back as it was. A marker counts
only as a whole line; half a part, or two of them, changes nothing and is said. A file whose last line had no line break gets
one before the part, and then none stands after the part: that tells take_out whose break it is. With no CLAUDE.md the file is
made, and taken away again when nothing else was written into it.

Garura's longer text of an earlier install, which filled the whole file, is replaced when nobody edited it; when a person
did, it stays, the instructions go after it and the install says so. A CLAUDE.md.new an earlier install left is removed
when it holds only that text. A CLAUDE.md that leads out of the project, or that cannot be
written, stays as it is: the part goes into CLAUDE.md.new beside it, never through a link.

Prints the file that holds the instructions, or an empty line. Exit 0, or 2 when a file cannot be read or written. Standard library only.
"""
import argparse
import hashlib
import os
import re
import shutil
import sys
import tempfile

NAME = "CLAUDE.md"
START = b"<!-- garura:start \xe2\x80\x94 written by the Garura install; a re-install replaces this part, uninstall removes it -->"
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
    """Write a file whole or not at all: a new one beside it takes its place, with the mode the old one had."""
    if os.path.islink(path):
        path = os.path.realpath(path)  # the link stays, and what it leads to is written
    handle, new = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".garura-")
    try:
        with os.fdopen(handle, "wb") as fh:
            fh.write(data)
        if os.path.exists(path):
            shutil.copymode(path, new)
        else:
            mask = os.umask(0)
            os.umask(mask)
            os.chmod(new, 0o666 & ~mask)
        os.replace(new, path)
    except OSError:
        os.remove(new)
        raise


def is_earlier(data):
    """True for the whole text of an earlier install that nobody edited; only its title held the project's name."""
    body = re.sub(rb"(?m)^# .*\n", b"", (data or b"").replace(b"\r\n", b"\n"), count=1)
    return hashlib.sha256(body).hexdigest() in EARLIER


def span(data):
    """(start, end) of the marked part, from its first marker to the end of its last one; None when there is none. A marker
    counts only as a whole line: one quoted in a sentence is the person's. Half a part, or more than one, raises Unclear."""
    starts, ends = ([m.start() for m in re.finditer(rb"(?m)^%s\r?$" % re.escape(marker), data)] for marker in (START, END))
    if not starts and not ends:
        return None
    if len(starts) != 1 or len(ends) != 1 or ends[0] < starts[0]:
        raise Unclear()
    return starts[0], ends[0] + len(END)


class Unclear(Exception):
    """The markers do not stand as one pair, so nobody can tell which words are Garura's."""


UNCLEAR = ("  CLAUDE.md: Garura's two marker lines do not stand there once each, one after the other, so nothing was changed. "
           "Take what is left of Garura's part out by hand")


def beside(path, part, why, info):
    """Garura's part in CLAUDE.md.new, when CLAUDE.md is not to be written. Never through a link. Returns its name, or None."""
    try:
        if os.path.islink(path + ".new"):
            raise OSError("CLAUDE.md.new is a link")
        write(path + ".new", part)
    except OSError as exc:
        info("  %s, and Garura's instructions could not be put beside it either (%s): they are not in this project" % (why, exc))
        return None
    info("  %s: put the text of CLAUDE.md.new into it by hand" % why)
    return NAME + ".new"


def lay(target, text, info=print):
    """Put the instructions in the project's CLAUDE.md. Returns the name of the file that holds them, or None."""
    path, part = os.path.join(target, NAME), START + b"\n" + text.strip().encode("utf-8") + b"\n" + END
    if not os.path.islink(path + ".new") and is_earlier(read(path + ".new")):
        os.remove(path + ".new")
        info("  CLAUDE.md.new: removed, an earlier install left it")
    if not os.path.realpath(path).startswith(os.path.realpath(target) + os.sep):
        return beside(path, part + b"\n", "CLAUDE.md leads out of the project, so it is not changed", info)
    try:
        there = read(path)
        if there is None or is_earlier(there):
            write(path, part + b"\n")
            info("  CLAUDE.md: wrote Garura's instructions" + (" in place of the longer ones of an earlier install" if there else ""))
            return NAME
        at = span(there)
        if at:
            write(path, there[:at[0]] + part + there[at[1]:])
        elif there.endswith(b"\n"):
            write(path, there + part + b"\n")
        else:  # its last line has no break: the one before the part is Garura's, and a part with none after it says so
            write(path, there + (b"\n" if there else b"") + part)
    except Unclear:
        info(UNCLEAR + ", and install again")
        return NAME
    except OSError as exc:
        return beside(path, part + b"\n", "CLAUDE.md could not be written (%s)" % (exc.strerror or exc), info)
    info("  CLAUDE.md: Garura's part was brought up to date; the rest is as you wrote it" if at
         else "  CLAUDE.md: added Garura's instructions at the end; the rest is as you wrote it")
    if EARLIER_WORDS in there:
        info("  CLAUDE.md also holds the longer instructions of an earlier Garura, which were edited here. They are out of date: "
             "keep what is yours and take the rest out")
    return NAME


def take_out(target, dry=False, info=print):
    """Take the marked part out of CLAUDE.md. Returns the path when it was taken out, else None."""
    path = os.path.join(target, NAME)
    if not os.path.realpath(path).startswith(os.path.realpath(target) + os.sep):
        return None
    try:
        there = read(path)
        at = span(there) if there else None
        if at is None:
            return None
        before, after = there[:at[0]], there[at[1]:]
        made = not before and re.fullmatch(rb"\r?\n", after)
        if after:
            after = re.sub(rb"\A\r?\n", b"", after)
        else:
            before = re.sub(rb"\r?\n\Z", b"", before)
        if not dry:
            os.remove(path) if made else write(path, before + after)
        return path
    except Unclear:
        info(UNCLEAR)
    except OSError as exc:
        info("  CLAUDE.md could not be changed (%s): take Garura's part, between its two marker lines, out by hand" % (exc.strerror or exc))
    return None


def main(argv=None):
    p = argparse.ArgumentParser(description="Put Garura's instructions into a project's CLAUDE.md.")
    p.add_argument("--target", required=True)
    p.add_argument("--text", required=True)
    a = p.parse_args(argv)
    try:
        with open(a.text, encoding="utf-8") as fh:
            print(lay(a.target, fh.read(), lambda m: print(m, file=sys.stderr)) or "")
        return 0
    except OSError as exc:
        sys.stderr.write("project_instructions.py: %s\n" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
