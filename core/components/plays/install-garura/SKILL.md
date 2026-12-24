---
name: install-garura
description: 'Install Garura into a target project or repository so its eleven commands, skills and agents become discoverable by Claude Code (the Codex installer is deprecated, #863: --tool codex stops with a plain message and changes nothing). Reads this garura checkout''s core/components and runs a per-tool adapter that lays them down in the host''s native shape: for claude, .claude/ skills (commands and skills) and agents with model tiers resolved to Claude models. Also writes a .garura/ tree (config, short-term folders, the context tool and its folders), lays no practice pages (Phoenix context is their only home), and records an install manifest so uninstall-garura can reverse exactly what was placed. Use when the user wants to install, set up, bootstrap, add, or enable Garura in another folder or repo — "install garura into X", "set up garura in this repo". Takes the target path and an optional --tool. For the reverse, see uninstall-garura.'
user-invocable: true
---

# install-garura

Install **this** garura checkout into a **target** project so a host coding tool can find and
run its commands, skills and agents there. You run this from the garura repo, where the source
lives. The target is some other folder or repo the user names. The host tool is chosen with
`--tool`: **claude** (Claude Code, the default). The Codex installer is deprecated (#863):
`--tool codex` stops at once with a plain message that names #863 and changes nothing in the
target.

This is an admin tool, not one of the eleven commands. It is never installed into a target.
`core/components/plays/` holds only this tool and `uninstall-garura`.

## How this tool is built

It is hand-written and harness-led: the tool decides and reports, and a bundled script does the
file work. [`scripts/install.py`](scripts/install.py) walks the source, does the work that is the
same for every host tool (garura's own config, the short-term folders, the
manifest) and **hands the host surface to a per-tool adapter** under
[`scripts/adapters/`](scripts/adapters/). Do not redo that work in prose. Run the script and
report what it says.

**The adapter is the seam.** Garura's components carry a `model:` hint (best, opus, sonnet,
haiku). That value is a tier, not a literal model id. `adapters/common.py` folds it to a neutral
tier (deep, standard, fast), and each adapter maps the tier onto its host's real model choice. A
host's model names or file layout belong in its adapter, never in the orchestrator.

## What "installed" means

`install.py --tool claude` puts these in the target:

- `.claude/agents/<id>.md`: one per agent, with its model tier resolved and kept (`best` becomes
  `opus`; the `opus`, `sonnet` and `haiku` shorthands pass through).
- `.claude/skills/<id>/`: one per skill and one per command. A command comes from
  `core/components/commands/<name>/` and is copied whole: its `SKILL.md`, its `reference/ice.md`
  and its `scripts/`. Claude Code has no separate command type, so a command installs like a
  skill. A command keeps its `model:` line, the cheap model it holds the workflow on (its roles
  carry their own); a skill's is dropped, so it runs on the model of whoever uses it.
- `.claude/skills/_shared/`: the files the commands, skills and agents share, from the
  `_shared/` folders of `commands/`, `skills/` and `agents/`.

**What the person already had is kept.** When one of these places holds an agent, a skill folder, a `_shared/` folder
or a `.claude/skills/.gitignore` that no earlier Garura manifest lists, it is the person's. The install moves it beside,
as `<name>.before-garura`, says so in a line that starts with "KEPT YOURS", and `uninstall-garura` puts it back. A kept
skill's `SKILL.md` gets the same ending, so the host does not load two skills of one name. `scripts/persons_files.py`
does it, for the public installer too. In `CLAUDE.md`, Garura's part stands between two marker lines; every word a person wrote there stays as it is.

`core/components/plays/` is never installed. The linters and tests of the repo are not either.

The install also lays:

- `.garura/core/config.yaml`: garura's config, changed for the target (name, type `Project`,
  the code host read from the git remote). On a re-run it is kept, and only the settings it lacks are added,
  each with its comment and default, unless `--force-config`.
- `.garura/.gitignore`: keeps each issue's status (`project/issues/*/checkpoint/`), each command's
  working folder and the agents' briefs (`project/issues/*/context/briefs/`) out of git.
- **The layout** (#1119), by `scripts/layout_move.py` (the public installer runs it too): everything Garura
  writes sits under `.garura/`, in the places of `places:` in the config. Work an earlier release wrote at
  the root (`product/`, `design/`, `CONSTRAINTS.md`, `docs/adr/`, `tasks/`) or in an issue's `runs/`,
  `status/`, `briefs/` or `eval/` is moved there, with `git mv` in a git repository and a plain move
  otherwise. Nothing is deleted; a place whose new place is there already stays, and so does a `docs/adr/`
  that holds records Garura did not write. The install prints what it moved and what it left.
  Since #1137 each product has its own folder in `<product>`, `<ux>` and `<arch>`: earlier work goes into the folder
  of the repository's one product, else one named after the repository's folder, and a model kept directly in
  `.garura/product/product/` (an `_index.yaml` at its top) moves into `.garura/product/product/<name>/`, with what sits
  loose in `ux/` and `arch/`; with several products, loose `ux/` and `arch/` files stay and are named.
- `.garura/install-manifest.json`: the exact list of what was placed, so `uninstall-garura`
  can reverse precisely that. Its `tools` record lists each laid tool's folder; its `kinds`
  record names the kind of each component (command, skill or agent), because commands and
  skills share `.claude/skills/`.
- **The tools**, laid by `scripts/tools_system.py` (the public installer runs it too): each
  folder under `core/tools/` goes to `.garura/core/tools/<name>/`. Today that is
  `lint-components`. The context tool is laid by the context system (below). A tool the rewrite
  removed (plan, rebuild-eval, lint-play, play-reviewer, naming) is never laid, even if an older
  checkout still holds it. Test files and caches are not laid.
  - **Packages.** A tool with a `package.json` gets its packages in the laid folder: the install
    keeps the source's `node_modules` when it is there, else it runs `npm ci --omit=dev` (or
    `npm install --omit=dev` when there is no lock file).
  - **Smoke checks.** The install runs each tool's smoke check (a short command that exits 0
    when the tool loads). When one fails, the install stops with a message that names the tool.
  - **The tools ignore file.** `.garura/core/tools/.gitignore` keeps the tools' packages and
    caches out of the project's git.
  - A re-install replaces each tool whole and removes a tool that left the source.
- **The context system** (ADR 035 §8, ADR 076), laid by `scripts/context_system.py` (the public
  installer runs it too):
  - `.garura/core/tools/context/`: the context tool (from `core/tools/context/`, without its
    tests and samples) with `settings.json` beside it. The settings name short-term context
    (`.garura/project/issues/`), project context (read inside `.garura/`: `core/context/`, then
    the product model `product/product/{product}/`, the product the work is on), the decision records
    (`.garura/product/arch/{product}/adr/`), Phoenix
    context's place on the machine
    (`~/.phoenix/core/context`) and
    where it is downloaded from. A re-install replaces the tool and keeps settings a person edited; older
    settings lose the `shipped` line that named the pages an older install laid, because the tool no longer reads them.
  - **The names before the rename (#1103).** Phoenix context's folder was `~/.phoenix/core/memory` and its repository
    `phoenix-memory`. A machine that has only the old folder keeps it: the tool uses the copy where it is, with
    nothing to do and no second download. When the address in the settings does not answer, the tool asks the
    repository's other name and says which one it used. A re-install changes settings that hold exactly the old folder
    or the old address to today's, and leaves every other value alone.
  - `.garura/core/context/`: the project's own context folder, made empty.
  - The context guide (`core/tools/context/GUIDE.md`), which says that one agent gathers the pages of a
    run and everyone else reads the copies: for Claude Code,
    `.claude/rules/garura-context.md`, which loads for every session and every sub-agent.
  - **An older install is cleaned up.** When the previous manifest recorded the memory tool (the context tool's old name),
    the guide `.claude/rules/garura-memory.md` or its `AGENTS.md` block, the install removes
    them. A file a person wrote under those names is never touched, because only recorded
    paths are candidates.
  - **The install brings no practice pages.** Phoenix context is their only home: the tool downloads it to
    its place the first time a command needs it. When it cannot be reached, a lookup that needs it fails
    plainly; nothing stands in for it.
  - **The check.** The install runs the tool's `health` command the way an agent does. It fails
    (exit 1, after writing the manifest) when the tool cannot run or when short-term or
    project context cannot be reached. Phoenix context not downloaded yet is reported, not
    failed. The check asks its source whether it answers. When it does not, it says so, and that the first
    command that needs Phoenix context fails until it does.
  - **The practice pages.** When Phoenix context is on the machine, the check also looks for every page the
    installed commands must have (the `must` pages of each `reference/run.yaml`), and names each one that
    is in no tier, the commands that need it, and what to do. It is a warning: a command that needs a
    missing page stops and names it.

**No context on the machine.** The install writes nothing to `~/.garura/core/context`. A folder an older
install laid there is left as it is, and the context tool never reads it. Source folders whose name starts
with `_` or `.`, and folders with no `SKILL.md`, are skipped.

## Before running

1. **A target is named.** The user must say which folder to install into. If they did not, ask.
   The target is created if it does not exist.
2. **The tool is known.** The tool is `claude`. For Codex, say that the installer is deprecated
   (#863) and stop.
3. **You are in, or can point at, the garura checkout.** The script finds the source by walking
   up until it finds `core/components/` and `core/config.yaml`. When run away from the source,
   pass `--source <garura-checkout>`.
4. **Python 3 is available.** The script is Python 3 with no third-party packages.

If one of these fails, say what is missing in plain words and stop.

## Run it

From the garura repo root the source is found for you; normally you pass only `--target`:

```
python3 core/components/plays/install-garura/scripts/install.py --target <path> [--tool claude]
```

Options:
- `--tool claude` picks the host tool (default `claude`). `codex` is deprecated (#863).
- `--source <garura-checkout>` points at the checkout when the script is not beside the source.
- `--force-config` overwrites an existing `.garura/core/config.yaml` instead of keeping it.
- `--phoenix-place <path>` and `--phoenix-source <address>` say where Phoenix context lives on
  this machine (default `~/.phoenix/core/context`) and where the tool downloads it from. Point
  the place at a temp folder for a dry test.
- `--quiet` prints less.

The old `--scope` option is gone. There is one set of components: every command, skill and
agent in the source.

The script is **idempotent**: a re-run lays the components again in place, and keeps an existing config unless forced, adding only the settings it lacks. It never makes duplicates.

A re-run also **retires**: any component the previous manifest recorded that this install did
not place again (renamed or removed in source) is deleted from the target and reported as
`retired:`. Only recorded paths are candidates, so the user's own files are never touched.

## Report back

After the script returns, read its summary and `.garura/install-manifest.json`, then tell the
user in plain words:

- which target it installed into and for which tool,
- how many agents, commands and skills it placed,
- whether a config was written new or an existing one was kept, and which settings were added to it (`config_added`),
- what the context check said: which tiers it reached, that Phoenix context arrives on first use when it is
  not on the machine yet, and every practice page it named as missing, with the commands that will stop; on exit 1, what failed and what to fix,
- the one next step: open the target in the host tool, and the commands and agents are there.

Keep it short. The detail lives in the manifest.

## Boundaries

- **Never edit an installed copy** under a target's `.claude/`. It is generated. Edit the garura
  source and install again.
- **Do not delete the user's own files.** Install writes only the artifacts named above. It
  never changes what a person wrote in `CLAUDE.md` (only Garura's own part, between its two marker lines), and into an
  existing `AGENTS.md` it adds only the context guide's marked block. Removing them is
  `uninstall-garura`'s job, and it reverses only what the manifest records.
- **Leave the machine's context alone.** The install never writes to `~/.garura/core/context` or to
  Phoenix context's place. When testing, point `--phoenix-place` at a temp folder.
