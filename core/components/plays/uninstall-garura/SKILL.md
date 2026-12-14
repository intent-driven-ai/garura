---
name: uninstall-garura
description: 'Remove Garura from a target project or repository — the reverse of install-garura. Reads the target''s install manifest and deletes exactly the commands, skills and agents (.claude for Claude Code) and the .garura files that install-garura created, while keeping the person''s own work (the issue folders) unless told to purge. Use when the user wants to uninstall, remove, tear down, disable, or clean up Garura from a folder or repo — "uninstall garura from X", "remove garura", "undo the garura install". Takes the target path. For the forward direction, see install-garura.'
user-invocable: true
---

# uninstall-garura

Remove Garura from a **target** project, which undoes what `install-garura` did there. You run
this from the garura repo; the target is the folder or repo the user names.

This is an admin tool, not one of the eleven commands. It is never installed into a target.

## How this tool is built

It is hand-written and harness-led: the tool decides and reports, and a bundled script does
the file work. The removal lives in [`scripts/uninstall.py`](scripts/uninstall.py). Do not redo
the deletions in prose. Run the script and report what it says.

## What makes this safe: the manifest

`install-garura` writes `.garura/install-manifest.json` in the target. It records the exact
set of commands, skills, agents, shared files, tools, config, CLAUDE.md and the shared-context
path it created. `uninstall-garura` reads that manifest and removes **only that set**. It never
guesses and never removes a file it cannot prove the installer placed. No manifest means
nothing was installed here, so the script says so and exits cleanly.

A manifest written before the rename from memory to context (ADR 076) is read too: it names the
memory tool, the memory guide and the shared memory folder, and the script removes those.

## The one thing it keeps: your work

A default uninstall does **not** delete the folders under `.garura/project/`. They hold the
issue notes, specs and evidence a person produced, which the installer never created. The
script keeps them, and the `.garura/` shell around them, and says so. Empty folders the removal
leaves behind are pruned; a folder that still holds work is left alone.

What the person had in a place the install needed is put back: the install kept it as `<name>.before-garura`. When
something else is in that place by now, it stays where it is and the script names it. Nothing outside the target is
touched, whatever the manifest says.

## What a default uninstall removes

Each only if the manifest recorded it:

- every `.claude/skills/<id>` the manifest lists (commands and skills both live here),
- every `.claude/agents/<id>.md` the manifest lists,
- the shared files in `.claude/skills/_shared/` the manifest lists,
- the target's `.garura/core/config.yaml`,
- `CLAUDE.md.new` (only the variant the installer wrote, never the user's own `CLAUDE.md`),
- the context tool (`.garura/core/tools/context/`, or the memory tool an older install laid,
  with its settings) and the context guide: the file `.claude/rules/garura-context.md` (or
  `garura-memory.md` from an older install), or the marked block in `AGENTS.md`. Only the
  block goes; the rest of the user's `AGENTS.md` stays,
- every laid tool in the manifest's `tools` record (`.garura/core/tools/<name>/`) and the tools
  ignore file `.garura/core/tools/.gitignore`,
- `.garura/install-manifest.json`,
- then any folders left empty by the above. Short-term context's folder
  (`.garura/project/issues/`) and the project's context folder (`.garura/core/context/`) go
  only when they are empty.

Phoenix context's place on the machine (`~/.phoenix/core/context`, or `~/.phoenix/core/memory` from before its rename) is never removed: the install
did not put it there, and other projects use it.

The **shared context** (machine-wide, recorded in the manifest) is kept by default, because
other projects on the machine share it. It is removed only on an explicit, confirmed `--purge`,
and only the files the install laid there, by its list `.garura-shipped.json`; anything else in the folder stays.

## Before running

1. **A target is named.** The user must say which folder to uninstall from. If they did not,
   ask. The target must be an existing folder.
2. **Purge or not.** The default keeps the shared context. Use `--purge` only when the user
   clearly wants the machine-wide copy gone too, and confirm first.
3. **Python 3 is available.** The script is Python 3 with no third-party packages.

## Run it

```
python3 core/components/plays/uninstall-garura/scripts/uninstall.py --target <path-to-target>
```

Options:
- `--dry-run` prints what would be removed and changes nothing. Use it to show the user the
  reach of the removal first.
- `--purge` also removes the shared context recorded in the manifest (confirm first).
- `--quiet` prints less.

Running it a second time finds no manifest and reports nothing to do.

## Report back

Tell the user in plain words:

- which target it cleaned,
- how many items were removed,
- whether the shared context was kept (and where) or, with `--purge`, removed,
- if there was no manifest: that nothing Garura installed was found, so nothing changed.

Keep it short.

## Boundaries

- **Manifest only.** Remove exactly what the manifest records. Never delete a `.claude/` skill
  or `.garura/` file the installer did not create, including the user's own files beside the
  installed ones.
- **Keep work by default.** The issue and evidence folders and the shared context stay. The
  shared context goes only on an explicit, confirmed `--purge`.
- **Prefer `--dry-run` when unsure.**
