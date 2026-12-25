#!/usr/bin/env python3
"""
adapters/claude.py — the Claude Code adapter.

Lays garura's components into a target's `.claude/` tree:
  - agents -> .claude/agents/<id>.md
  - skills -> .claude/skills/<id>/   (whole folder, self-contained)
  - commands -> .claude/skills/<id>/ (a command installs like a skill; its folder holds SKILL.md,
                reference/ and scripts/)

Frontmatter transform (this is the part the old flat copier got wrong — it
stripped every `model:` line, so deployed agents lost their tier):
  - agents:       RESOLVE the model and KEEP it, so the agent runs on the
                  intended tier. `best` -> `opus`; the `opus`/`sonnet`/`haiku`
                  shorthands Claude Code accepts are passed through unchanged.
  - commands:     RESOLVE and KEEP the model line. Claude Code uses it for the turn in
                  which a person types the command; a command only holds the workflow, so
                  it names a cheap model, and its roles carry their own (ADR 079).
  - skills:       DROP the model line: a skill runs on the model of whoever uses it.
Everything else in the frontmatter (tools, allowed-tools, user-invocable, …) is
left byte-for-byte; this is a faithful copy with one resolved field.
"""

import json
import os
import re
import shutil

import persons_files
import project_instructions

from . import common

NAME = "claude"

# garura tier-ish sentinels that Claude Code does NOT accept verbatim.
# Claude takes the bare shorthands opus/sonnet/haiku, so only `best`/`deep`
# need resolving. Anything already a shorthand or a literal id passes through.
_RESOLVE = {"best": "opus", "deep": "opus"}


def _resolve_model(value):
    if not value:
        return value
    v = value.strip()
    return _RESOLVE.get(v.lower(), v)


def _rewrite_md(path, *, drop_model):
    """Rewrite a SKILL.md/agent.md frontmatter in place: drop or resolve model."""
    parts = common.split_frontmatter(common.read_text(path))
    if not parts:
        return
    head, fm, tail, body = parts
    out = []
    for line in fm.splitlines():
        m = re.match(r"^model:\s*(.*)$", line)
        if m:
            if drop_model:
                continue
            out.append(f"model: {_resolve_model(m.group(1).strip())}")
            continue
        out.append(line)
    common.write_text(path, head + "\n".join(out) + tail + body)


def _no_panel_leftovers(folder, names):
    """A panel's tests, and what running it left beside it, are not laid."""
    return [n for n in names if ".test." in n or n.startswith("test_") or n == "__pycache__" or n == "types" and os.path.basename(folder) == ".claude-plugin"]


def lay_components(components, target, info):
    """Lay the commands, skills and agents of the source into the target's .claude/ tree."""
    claude = os.path.join(target, ".claude")
    skills_dest = os.path.join(claude, "skills")
    agents_dest = os.path.join(claude, "agents")
    os.makedirs(skills_dest, exist_ok=True)
    os.makedirs(agents_dest, exist_ok=True)

    paths = []
    counts = {"agents": 0, "skills": 0, "commands": 0}
    skipped, keeper = 0, persons_files.Keeper(target, info)

    # agents — single .md files; resolve + keep model
    src = os.path.join(components, "agents")
    if os.path.isdir(src):
        for name in sorted(os.listdir(src)):
            if common.skippable(name) or not name.endswith(".md"):
                continue
            if common.file_is_skipped(os.path.join(src, name)):
                skipped += 1
                continue
            dest = os.path.join(agents_dest, name)
            keeper.aside(os.path.join(".claude", "agents", name))
            shutil.copy2(os.path.join(src, name), dest)
            _rewrite_md(dest, drop_model=False)
            paths.append(os.path.join(".claude", "agents", name))
            counts["agents"] += 1
        info(f"  agents: {counts['agents']}")

    # commands and skills — folders under .claude/skills; a command keeps its model, a skill drops it
    for kind in common.SKILL_KINDS:
        src = os.path.join(components, kind)
        if not os.path.isdir(src):
            continue
        for name in sorted(os.listdir(src)):
            if common.skippable(name) or name in common.EXCLUDED_SKILLS:
                continue
            sp = os.path.join(src, name)
            # a folder without a SKILL.md is not an installable artifact
            # (dev/iteration leftovers); skip it rather than deploy a broken one
            if not os.path.isdir(sp) or not os.path.isfile(os.path.join(sp, "SKILL.md")):
                continue
            if common.file_is_skipped(os.path.join(sp, "SKILL.md")):
                skipped += 1
                continue
            dest = os.path.join(skills_dest, name)
            keeper.aside(os.path.join(".claude", "skills", name))
            common.copy_tree_fresh(sp, dest)
            _rewrite_md(os.path.join(dest, "SKILL.md"), drop_model=kind != "commands")
            paths.append(os.path.join(".claude", "skills", name))
            counts[kind] += 1
        info(f"  {kind}: {counts[kind]}")
    # the side panels: a Claude Code plugin has no SKILL.md, and Claude Code loads it from the same folder. Only Claude Code
    # draws them, so no other adapter lays this kind (#1199)
    src = os.path.join(components, "panels")
    for name in sorted(os.listdir(src)) if os.path.isdir(src) else []:
        sp = os.path.join(src, name)
        if common.skippable(name) or not os.path.isfile(os.path.join(sp, ".claude-plugin", "plugin.json")):
            continue
        dest = os.path.join(skills_dest, name)
        keeper.aside(os.path.join(".claude", "skills", name))
        shutil.rmtree(dest, ignore_errors=True)
        shutil.copytree(sp, dest, ignore=_no_panel_leftovers)
        paths.append(os.path.join(".claude", "skills", name))
        counts["panels"] = counts.get("panels", 0) + 1
        info(f"  panels: {counts['panels']}")
    common.lay_skills_gitignore(skills_dest, os.path.join(".claude", "skills"), paths, keeper)
    if counts["commands"] or counts["skills"]:
        common.lay_shared(components, skills_dest, os.path.join(".claude", "skills"), paths, info, keeper)

    if skipped:
        info(f"  (skipped {skipped} deprecated or stale component(s))")
    return paths, counts, keeper.settle()


def write_instruction_surface(md_text, project_name, target, info):
    """Claude reads CLAUDE.md. Garura's part goes in between two marker lines; what a person wrote stays as it is (#1196)."""
    return project_instructions.lay(target, md_text, info)


LOCAL_SETTINGS = os.path.join(".claude", "settings.local.json")


def let_executors_write(target, info):
    """Where the home's config names repositories of the code, several background sessions work from this one folder, and Claude Code
    refuses them its files unless worktree.bgIsolation is none (#1206, agreed by the product owner). Said in one line, never asked; a value
    a person set stays; it goes into the settings of this machine alone. Returns the path written, or None."""
    for name in ("settings.json", "settings.local.json"):
        path = os.path.join(target, ".claude", name)
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except FileNotFoundError:
            data = {}
        except (OSError, ValueError):
            info("  background sessions: .claude/%s cannot be read, so set worktree.bgIsolation to none there yourself; without it they cannot write here" % name)
            return None
        if not isinstance(data, dict) or (data.get("worktree") or {}).get("bgIsolation"):
            return None
    data.setdefault("worktree", {})["bgIsolation"] = "none"
    if os.path.islink(path):
        info("  background sessions: .claude/settings.local.json is a link, so it was left alone; set worktree.bgIsolation to none there yourself")
        return None
    common.write_text(path, json.dumps(data, indent=2) + "\n")
    info("  background sessions: they may now write in this folder, because your code is in repositories of its own "
         "(worktree.bgIsolation is none in .claude/settings.local.json, on this machine only)")
    return LOCAL_SETTINGS


def write_global_config(info):
    """Claude Code has no machine-global model/sandbox config to write."""
    return []
