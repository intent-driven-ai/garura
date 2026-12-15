#!/usr/bin/env python3
"""config_system.py — bring a project's own config up to date, and give three commands their model.

    python3 config_system.py --target <path> --source <garura's core/config.yaml> [--keep-config]

Two steps, shared by the install-garura tool and the public installer:
1. An install over an existing config changes nothing a person wrote. It adds each setting of SETTINGS
   the config lacks, with its comment and its default; `places`, where Garura keeps its work (#1119), is one.
   One setting says where issues and pull requests live, `tracker.platform`: an older config's top-level
   `platform:` and its `trackers:` block become it, with the value they gave (where issues lived wins),
   and the install says so. A config that names none gets `local`. The host's block (github:, gitlab:) stays.
   A setting a person wrote on one line (`checks: {...}`) is left as it is. It adds the model of each step of design-tech's
   tech lead (models.tech-lead-ask, -design and -fix) the config lacks, with the default, opus, and no other model.
   --keep-config skips this step: the config is new.
2. models.think of the config (an older config's models.writer) becomes the `model:` line of the three
   commands that think in the session. Claude Code gives a command that a person types the model its SKILL.md names, for that turn; in auto mode
   and in plan mode the session keeps its own, and the command then says that the two differ.

Prints what it did, one line each. Exit 0, or 2 when a file cannot be read.

Python 3, standard library only.
"""
import argparse
import os
import re
import sys

from adapters import common

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "commands", "_shared")))
import settings  # noqa: E402
import tracker  # noqa: E402

SETTINGS = ("places", "depth", "evidence", "checks", "screen-flows")
WRITERS = ("specify-product", "design-ux", "shape-work")  # /design-tech starts its tech lead on that model instead
# blocks whose missing keys are added one by one: every check, and the model of each step of design-tech's tech lead. The other
# models stay as a person left them: an older config's `writer` still gives the think model, and a step with no model runs on opus
NESTED = {"checks": lambda k: True, "models": lambda k: k.startswith("tech-lead-")}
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


def to_tracker(existing, source):
    """(the config with one `tracker:` block, what it says in one line or None). An older config's
    top-level `platform:` line and its `trackers:` block go, with the comments Garura wrote about them; the
    value they gave becomes tracker.platform. A config with a `tracker:` block is left as it is."""
    if "tracker" in {key for key, _, _ in blocks(existing)}:
        if settings.says_none(tracker.parse_config(existing)):
            fixed = re.sub(r"(?m)^(\s+platform:\s*)(?:\"none\"|'none'|none)\b", r"\1local", existing, count=1)
            return fixed, "config: tracker.platform none is gone, it is now local"
        return existing, None
    try:
        value, older = settings.tracker_platform(tracker.parse_config(existing))
        gone = settings.says_none(tracker.parse_config(existing))
    except settings.BadSetting:
        value, older, gone = "local", None, False
    comment, lines = next(((c, l) for key, c, l in blocks(source) if key == "tracker"), ([], ["tracker:", "  platform: local"]))
    new = comment + [re.sub(r"^(\s+platform:\s*)\S+", lambda m: m.group(1) + value, line) for line in lines]
    out, para, at, skip = [], [], None, False
    for line in existing.splitlines():
        top = KEY.match(line)
        if skip and (top or not line.strip() or line.startswith("#")):
            skip = False
        if skip:
            continue
        if line.startswith("#"):
            para.append(line)
            continue
        if top and top.group(1) in ("platform", "trackers"):
            if not any("trackers" in p or p.startswith("# Where work is tracked") for p in para):
                out += para
            para, skip = [], top.group(1) == "trackers"
            at = len(out) if at is None else at
            continue
        if para and not any("trackers.work" in p for p in para):
            out += para
        para = []
        out.append(line)
    out += [p for p in para if "trackers.work" not in p]
    if at is None:
        out += [""] + new
    else:
        out[at:at] = new
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(out).strip("\n") + "\n")
    if older:
        return text, "config: %s became tracker.platform: %s%s" % (" and ".join(older), value, " (none is gone)" if gone else "")
    return text, "config: added tracker.platform: local, where issues and pull requests are kept"


def add_missing(existing, source, info=None):
    """(the config with each missing setting added, the names added)."""
    existing = retire_v3(existing)
    existing, said = to_tracker(existing, source)
    if said and info:
        info("  " + said)
    theirs = {key: lines for key, _, lines in blocks(existing)}
    new, names = [], []
    for key, comment, lines in blocks(source):
        if key not in SETTINGS + ("models",):
            continue
        if key not in NESTED:
            if key not in theirs:
                new += [""] + comment + lines
                names.append(key)
            continue
        if value_of(KEY.match(theirs.get(key, [key + ":"])[0]).group(2)):
            continue  # a person wrote it on one line; the commands say what is wrong with that
        have = {k for k, _ in nested(theirs.get(key, [""])[1:])} | {k.split(".", 1)[1] for k in theirs if k.startswith(key + ".")}
        lacking = [(k, text) for k, text in nested(lines[1:]) if k not in have and NESTED[key](k)]
        names += [key + "." + k for k, _ in lacking]
        if lacking and key not in theirs:
            new += ["", key + ":"] + [line for _, text in lacking for line in text]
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
    return existing, (["tracker.platform"] if said else []) + names


def update(path, source_text, info=print):
    """Add to a project's own config the settings it lacks. Returns their names."""
    with open(path, encoding="utf-8", newline="") as fh:
        existing = fh.read()
    end = "\r\n" if "\r\n" in existing else "\n"  # the file keeps the line endings it has
    text, names = add_missing(existing.replace("\r\n", "\n"), source_text, info)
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
