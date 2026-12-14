#!/usr/bin/env python3
"""
adapters/common.py — shared helpers for the install adapters.

The install orchestrator owns the tool-agnostic work (context, config, manifest,
short-term folders). Each adapter owns one host tool's surface (Claude Code, Codex).
This module holds what both adapters need: frontmatter splitting, a model-tier
abstraction, and a few filesystem helpers. No third-party deps — this runs on a
consumer's machine at install time where PyYAML may be absent.

Model tiers
-----------
Garura artifacts carry a `model:` hint in their frontmatter (best / opus /
sonnet / haiku). That value is a *tier* signal, not a literal host model id. We
fold it to one of three neutral tiers, and each adapter maps the tier onto its
own host's real model selection:

    best, opus        -> deep      (most capable)
    sonnet            -> standard
    haiku             -> fast

This is the seam that lets one source serve both Claude and Codex.
"""

import os
import re
import shutil

# garura's source `model:` values -> neutral tier
MODEL_TIER = {
    "best": "deep",
    "deep": "deep",
    "opus": "deep",
    "sonnet": "standard",
    "standard": "standard",
    "haiku": "fast",
    "fast": "fast",
}
DEFAULT_TIER = "standard"

# skills present in source but never deployed to any host
EXCLUDED_SKILLS = set()


def tier_of(model_value):
    """Fold a garura `model:` value to a neutral tier. Unknown -> standard."""
    if not model_value:
        return DEFAULT_TIER
    return MODEL_TIER.get(str(model_value).strip().lower(), DEFAULT_TIER)


SHARED = "_shared"  # blocks the commands and skills share (ADR 039 §9), laid beside them
# the folders whose components install as skills: a command installs like a skill (ADR 072, ADR 074)
SKILL_KINDS = ("skills", "commands")


# the folders whose _shared/ is laid as the one installed _shared/ folder; agents share the context
# reading protocol, the failure format and the copy script there (decision 21 of #860)
SHARED_KINDS = ("commands", "skills", "agents")
# dev tests and caches in a _shared/ folder are not laid
_SHARED_SKIP = shutil.ignore_patterns("test_*", "*.test.js", "__pycache__")


def lay_shared(components, skills_root, rel_root, paths, info, keeper=None):
    """Lay commands/_shared/, skills/_shared/ and agents/_shared/ as one <skills_root>/_shared/,
    where the installed commands, skills and agents point to the blocks they share. A folder
    starting with `_` is otherwise never deployed (agents/_shared/ is never an agent)."""
    sources = [os.path.join(components, kind, SHARED) for kind in SHARED_KINDS]
    sources = [s for s in sources if os.path.isdir(s)]
    if not sources:
        return
    dest = os.path.join(skills_root, SHARED)
    if keeper:
        keeper.aside(os.path.join(rel_root, SHARED))
    if os.path.isdir(dest):
        shutil.rmtree(dest)
    for src in sources:
        shutil.copytree(src, dest, dirs_exist_ok=True, ignore=_SHARED_SKIP)
    paths.append(os.path.join(rel_root, SHARED))
    info(f"  shared blocks: {os.path.join(rel_root, SHARED)}")


SKILLS_GITIGNORE = (
    "# Python's caches beside the installed commands' and skills' scripts are never part of a\n"
    "# change: a command that checks the tree is clean must not see them (#613 finding K-2).\n"
    "__pycache__/\n"
)


def lay_skills_gitignore(skills_root, rel_root, paths, keeper=None):
    """Write <skills_root>/.gitignore so scripts' caches never make the tree unclean. A person's own lines stay
    in it, above Garura's: what they ignored stays ignored."""
    rel = os.path.join(rel_root, ".gitignore")
    theirs = None
    if keeper:
        keeper.aside(rel)
        theirs = keeper.text_of(rel)
    write_text(os.path.join(skills_root, ".gitignore"),
               SKILLS_GITIGNORE if theirs in (None, SKILLS_GITIGNORE) else theirs.rstrip("\n") + "\n\n" + SKILLS_GITIGNORE)
    paths.append(rel)


def skippable(name):
    """Source artifacts starting with `_`/`.` (templates, dotfiles) never deploy."""
    return name.startswith(".") or name.startswith("_") or name.endswith(".bak")


_TRUTHY = {"true", "yes", "1", "on"}


def _flag(fm_text, key):
    v = frontmatter_value(fm_text, key)
    return v is not None and str(v).strip().lower() in _TRUTHY


def is_deprecated(fm_text):
    """True if frontmatter carries `deprecated: true` (or yes/1/on)."""
    return _flag(fm_text, "deprecated")


def is_skipped(fm_text):
    """True if frontmatter carries `deprecated: true` or `stale: true` (or yes/1/on)."""
    return _flag(fm_text, "deprecated") or _flag(fm_text, "stale")


def file_is_skipped(md_path):
    """Read a SKILL.md/agent.md and report whether the install skips it.

    A part is skipped when it is deprecated (retired) or stale (it waits for a rebuild):
    neither ships to a project. Missing file / no frontmatter -> not skipped.
    """
    if not os.path.isfile(md_path):
        return False
    parts = split_frontmatter(read_text(md_path))
    return is_skipped(parts[1]) if parts else False


# --- filesystem helpers -------------------------------------------------------

def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write_text(path, text):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def copy_tree_fresh(src, dest):
    """Replace dest with a fresh copy of src (idempotent, no stale files)."""
    if os.path.isdir(dest):
        shutil.rmtree(dest)
    shutil.copytree(src, dest)


def copy_tree_merge(src, dest):
    """Merge src into dest, overwriting overlapping files (for shared context)."""
    os.makedirs(dest, exist_ok=True)
    shutil.copytree(src, dest, dirs_exist_ok=True)


# --- frontmatter --------------------------------------------------------------

_FM_RE = re.compile(r"(?s)^(---\n)(.*?)(\n---\n?)(.*)$")


def split_frontmatter(text):
    """Return (head, fm, tail, body) for a `---`-fenced doc, else None.

    head is the opening fence ('---\\n'), fm is the inner frontmatter text
    (no surrounding newlines), tail is the closing fence ('\\n---\\n'), body is
    everything after. Reassembling head + fm + tail + body is a round-trip.
    """
    m = _FM_RE.match(text)
    if not m:
        return None
    return m.groups()


def frontmatter_value(fm, key):
    """Read a single top-level scalar from frontmatter text. None if absent.

    Deliberately small: handles `key: value` on one line, which is the shape
    garura's name/description/model fields use. Quotes are stripped AND
    unescaped: a single-quoted YAML scalar escapes ' as '' — strip-only would
    leave the doubled quotes in, and re-quoting on emit would double them again.
    """
    if not fm:
        return None
    for line in fm.splitlines():
        m = re.match(rf"^{re.escape(key)}:\s*(.*)$", line)
        if m:
            v = m.group(1).strip()
            if len(v) >= 2 and v[0] == v[-1] == "'":
                return v[1:-1].replace("''", "'")
            if len(v) >= 2 and v[0] == v[-1] == '"':
                return v[1:-1]
            return v
    return None


def yaml_scalar(value):
    """Render a scalar safely as a single-line YAML value.

    Descriptions carry colons, quotes, and apostrophes. Single-quoted YAML is
    the robust single-line choice: everything inside is literal and the only
    escape is `'` -> `''`.
    """
    if value is None:
        return "''"
    special = any(c in value for c in (":", "#", "'", '"', "{", "}", "[", "]",
                                       ",", "&", "*", "!", "|", ">", "%", "@", "`"))
    if special or value.strip() != value or value == "":
        return "'" + value.replace("'", "''") + "'"
    return value


def retitle(md_text, new_h1):
    """Replace the document's first H1 with new_h1; prepend one if none exists."""
    if re.search(r"^# .*$", md_text, flags=re.MULTILINE):
        return re.sub(r"^# .*$", new_h1, md_text, count=1, flags=re.MULTILINE)
    return new_h1 + "\n\n" + md_text
