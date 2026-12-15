#!/usr/bin/env python3
"""config_system.py — bring a project's own config up to date, and give three commands their model.

    python3 config_system.py --target <path> --source <garura's core/config.yaml> [--keep-config]

Two steps, shared by the install-garura tool and the public installer:
1. An install over an existing config changes nothing a person wrote. It adds each setting of SETTINGS
   the config lacks, with its comment and its default; `places`, where Garura keeps its work (#1119), is one.
   A setting a person wrote on one line (`checks: {...}`) is left as it is. --keep-config skips this step: the config is new.
2. models.think of the config (an older config's models.writer) becomes the `model:` line of the three
   commands that work on it: a higher model thinks, a lower one (models.write) writes. Claude
   Code gives a command that a person types the model its SKILL.md names, for that turn; in auto mode
   and in plan mode the session keeps its own, and the command then says that the two differ.

Prints what it did, one line each. Exit 0, or 2 when a file cannot be read.

Python 3, standard library only.
"""
import argparse
import os
import re
import sys

from adapters import common

SETTINGS = ("places", "depth", "evidence", "checks", "screen-flows")
WRITERS = ("specify-product", "design-ux", "shape-work")  # /design-tech starts its tech lead on that model instead
KEY = re.compile(r"^([\w.-]+):(.*)$")
SUBKEY = re.compile(r"^(\s+)([\w.-]+):(.*)$")


def value_of(text):
    return re.sub(r"(^|\s)#.*$", "", text).strip().strip("\"'")


def blocks(text):
    """[(key, the comment above it, its line and what is nested under it)] of a config. A blank line ends
    a comment, so a heading above a comment is not taken for part of it."""
    out, comment = [], []
    for line in text.splitlines():
        if KEY.match(line):
            out.append((KEY.match(line).group(1), comment, [line]))
            comment = []
        elif out and line.startswith((" ", "\t")) and line.strip():
            out[-1][2].append(line)
        elif not line.strip():
            comment = []
        else:
            comment.append(line)
    return out


def nested(lines):
    """[(key, its comment and its line)] of the lines under a key."""
    out, comment = [], []
    for line in lines:
        comment.append(line)
        if SUBKEY.match(line):
            out.append((SUBKEY.match(line).group(2), comment))
            comment = []
    return out


def retire_v3(existing):
    """v3.0.0 had an `evidence:` block of another shape under the same name. Its lines become comments, so
    that the setting of today can be added and the person still sees what they had."""
    for key, _, lines in blocks(existing):
        under = {k for k, _ in nested(lines[1:])}
        if key == "evidence" and not value_of(KEY.match(lines[0]).group(2)) and "record" in under and under <= {"record", "plays", "loop-product-spec"}:
            old = "\n".join(lines)
            return existing.replace(old, "# Garura before the 11 commands; nothing reads it now:\n" + "\n".join("# " + line for line in lines), 1)
    return existing


def add_missing(existing, source):
    """(the config with each missing setting added, the names added)."""
    existing = retire_v3(existing)
    theirs = {key: lines for key, _, lines in blocks(existing)}
    new, names = [], []
    for key, comment, lines in blocks(source):
        if key not in SETTINGS:
            continue
        if key != "checks":
            if key not in theirs:
                new += [""] + comment + lines
                names.append(key)
            continue
        if value_of(KEY.match(theirs.get(key, ["checks:"])[0]).group(2)):
            continue  # a person wrote it on one line; the commands say what is wrong with that
        have = {k for k, _ in nested(theirs.get(key, [""])[1:])} | {k.split(".", 1)[1] for k in theirs if k.startswith("checks.")}
        lacking = [(k, text) for k, text in nested(lines[1:]) if k not in have]
        names += ["checks." + k for k, _ in lacking]
        if lacking and key not in theirs:
            new += ["", "checks:"] + [line for _, text in lacking for line in text]
        elif lacking:
            at, mine = existing.splitlines(), theirs[key]
            start = at.index(mine[0])
            end = start + 1
            while end < len(at) and (not at[end].strip() or at[end].startswith((" ", "\t"))):
                end += 1
            while not at[end - 1].strip():
                end -= 1
            pad = next((SUBKEY.match(line).group(1) for line in mine[1:] if SUBKEY.match(line)), "  ")
            at[end:end] = [pad + line.strip() for _, text in lacking for line in text]
            existing = "\n".join(at) + "\n"
    if new:
        existing = existing.rstrip("\n") + "\n" + "\n".join(new) + "\n"
    return existing, names


def update(path, source_text, info=print):
    """Add to a project's own config the settings it lacks. Returns their names."""
    with open(path, encoding="utf-8", newline="") as fh:
        existing = fh.read()
    end = "\r\n" if "\r\n" in existing else "\n"  # the file keeps the line endings it has
    text, names = add_missing(existing.replace("\r\n", "\n"), source_text)
    if names:
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(text.replace("\n", end))
        info("  config: kept yours, and added with their defaults: %s" % ", ".join(names))
    else:
        info("  config: kept existing")
    return names


def writer_of(config_text):
    """models.think of a config, or the older models.writer when it has no think, or None."""
    found = {}
    for key, _, lines in blocks(config_text):
        for name, text in nested(lines[1:]) if key == "models" else []:
            found[name] = value_of(SUBKEY.match(text[-1]).group(3))
    return found.get("think") or found.get("writer") or None


def set_writer_model(target, config_text, info=print):
    """Write models.think as the model of the three commands that work on it."""
    writer, done = writer_of(config_text), []
    for name in WRITERS:
        path = os.path.join(target, ".claude", "skills", name, "SKILL.md")
        if not os.path.isfile(path):
            continue
        head, sep, body = common.read_text(path).partition("\n---\n")
        lines = [line for line in head.split("\n") if not line.startswith("model:")]
        common.write_text(path, "\n".join(lines + (["model: %s" % writer] if writer else [])) + sep + body)
        done.append(name)
    if done and writer:
        info("  models.think: %s, for %s" % (writer, ", ".join(done)))
    return done


def main(argv=None):
    p = argparse.ArgumentParser(description="Bring a project's config up to date and set the writer's model.")
    p.add_argument("--target", required=True)
    p.add_argument("--source", required=True)
    p.add_argument("--keep-config", action="store_true")
    a = p.parse_args(argv)
    path = os.path.join(a.target, ".garura", "core", "config.yaml")
    try:
        if not a.keep_config:
            update(path, common.read_text(a.source))
        set_writer_model(a.target, common.read_text(path))
    except OSError as exc:
        sys.stderr.write("config_system.py: %s\n" % exc)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
