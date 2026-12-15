# CLAUDE.md

This file tells Claude Code how to work on Garura itself.

## Overview

Garura is 11 commands that take software from a written need to merged, checked and accepted
code, one command for each step of doneness (ADR 072, ADR 073). Each command is a hand-written
skill with its own intent file and a check that holds the two together (ADR 074). A command holds
only the workflow, on a cheap model: which sub-agent does each step, where it stops for the person
and which script checks the result. A sub-agent in a role (product manager, tech lead, builder,
reviewer and the rest) does the whole job of that role on its own model: it asks the context tool
for what the role needs, uses the worker skills, and hands back one thin JSON (ADR 079). The product
model they share is the IDSD v4 model (ADR 075). How a command is built is in `docs/standards/command-standard.md`.

## Architecture

```
core/components/           # the source: edit here
├── commands/              # the 11 commands: SKILL.md, reference/ice.md, scripts/
│   └── _shared/           # check_command.py, tracker.py, tasks.py, floor_guard.py
├── skills/                # worker skills (not user-invocable); _shared/asking-a-person.md
├── agents/                # 16 role agents, each with its model, its `wake:` line and a "Never receives" list
├── context/               # Garura's engineering context: knowledge/ and standards/
└── plays/                 # only the admin tools install-garura and uninstall-garura

core/tools/
├── context/               # the context tool, its guide (GUIDE.md) and its tests
└── lint-components/       # the component linter

core/config.yaml           # the settings source; installed as .garura/core/config.yaml. Their values and what
                           # each depth gives them are in commands/_shared/settings.py: change both together
core/grounding/glossary.md # what each Garura word means
tasks/                     # plan.md and todo.md of the change on this branch
installer/install.sh       # the public installer
```

The install lays commands and skills in a target's `.claude/skills/`, agents in
`.claude/agents/`, the shared files in `.claude/skills/_shared/`, the tools in
`.garura/core/tools/<name>/`, and the context guide in `.claude/rules/garura-context.md`.
Garura's context goes to `~/.garura/core/context/` on the machine. None of that is tracked here.

## Behavioral Rules

### 1. Source of Truth

Edit only `core/components/`, `core/tools/` and `installer/`. Never edit an installed copy under
a target's `.claude/` or `.garura/core/`; in this repository `.garura/` is an installed copy too
(see `.garura/CLAUDE.md`), and it changes only when a person asks for an install.

**Installed parts never touch the source.** An installed command, skill, agent, script or tool
reads, runs and names only installed files (`.claude/skills/`, `.claude/agents/`, the installed
`_shared/`, `.garura/core/tools/<name>/`), never `core/components/`, `core/tools/` or Garura's
own `docs/`, which the install never copies. It reads a practice page only as the copy gathered for its run (rule 6). The
two admin tools and dev tests are the only exceptions. The linter rule
`installed-paths/source-path` checks it (command standard, rule 11).

### 2. Execution Model

A person types a command. The command starts a sub-agent for each step, runs a script for anything
mechanical and for each check, and is the only one that talks to the person; it calls no skill and
does no work itself (ADR 079). A sub-agent hands in `done` when its job is finished, and is then never
woken; one that comes back in the middle of its job writes `handoff.md` and hands in `mid-job` or
`needs-person`, and is woken as its `wake:` line allows. Only JSON and files pass between steps, never
the chat with the person. Walls stay: the test writer and the builder never see each other's work, the
reviewers never see each other's findings, and no builder, reviewer or auditor sees the hidden eval. An
agent never calls another agent, and a skill never asks the person anything.

### 3. Changing a command

A command has two files that must agree: `reference/ice.md` says what it must do and never do,
with one `- Scenario: S<n> — ...` line for each thing a test can check; `SKILL.md` says the steps.

1. A change to what the command guarantees goes into `ice.md` first, then into `SKILL.md`, in the
   same commit. A change that alters no guarantee (wording, a path, the reply) is an edit to
   `SKILL.md` alone.
2. Name each scenario's id in the step that covers it and in a test that checks it.
3. Run the command's check, its tests and the linter (below). Never edit a check to make it pass.
4. Keep the size limits: a command's `SKILL.md` at most 150 lines, `ice.md` at most 60, a skill at
   most 250, an agent at most 120.

Write no change history into a `SKILL.md`; the reason for a change goes in the commit message and
the issue.

### 4. Explicit approvals

At a stop, never use `AskUserQuestion`. Show a short brief and wait for the person's typed reply.
"Sounds good" or "whatever you think" is not a yes.

### 5. User-Facing Voice (hard rule)

Lead every reply with what the person works on: the product, the feature, the outcome. File
paths, function names, line numbers, field names and agent or skill names go after, never in the
first sentence. A status update says the outcome before it lists what changed. When a command or
an agent's output breaks this, rewrite it before showing it. The full rule is
`core/components/context/standards/rules/user-facing-voice.md`.

### 6. One agent gathers the context, everyone else reads copies

Each command lists the practice pages it reads under `context` in its `reference/run.yaml`: the ones it
must have, and the ones it may have. When a run starts, `run_check.py start` copies the must pages into
the run's own folder, `.garura/project/issues/<n>/context/<command>/pages/`, and stops the command when a
page is in no tier. The `context-gatherer` agent then adds the pages this work needs. Skills read the
copies, named `<pages>/...` in their text; an agent reads the ones its brief lists. Only the gatherer and
the commands' scripts call the context tool (`.garura/core/tools/context/`; its guide is
`core/tools/context/GUIDE.md`, installed as `.claude/rules/garura-context.md`).

A part that needs a new page gets it in its command's `context` block, with `for:` naming the part, in the
same commit. The linter fails a part that calls the tool, a listed page that does not exist and a practice
page that no list names; the run check, at `evidence` `summary` and `full`, fails a run whose pages are missing. Every context write goes to the issue's short-term
context; moving it up is a person's act.

## How to run every test

Run each from the repository root unless it says otherwise.

```bash
# every Python test: each file runs on its own
for f in $(find core installer -name 'test_*.py' -not -path '*/node_modules/*' -not -path '*/fixtures/*'); do
  python3 "$f" || echo "FAILED: $f"
done

# one command's intent coverage
python3 core/components/commands/_shared/check_command.py core/components/commands/<command>

# the component linter, and its own tests
node core/tools/lint-components/index.js --target core/components
(cd core/tools/lint-components && npm install && npm test)
```

Run the linter from the repository root: run from its own folder it finds nothing and reports
0 errors. It must report 0 errors before a change lands.

## Naming

Commands and skills are `<verb>-<object>`, agents are `<domain>-<role>`. A command's verb comes
from one of five roles, each verb has one meaning, and no name is exactly a built-in command of
Claude Code or Codex (`plan`, `review`, `ship`, `context` and the rest). The rules are
`core/components/context/standards/rules/naming.md`; `naming.yaml` beside it holds the verbs, and
the linter enforces them.

## No names in this repository

This repository is public. No commit, file or message names a person, a client or a company.
Model pages use personas, never real names.

## Work tracking

Each change is one GitHub issue, one branch (`feature/<n>-<slug>`, or `fix/<n>-<slug>` for a
defect) and one pull request. The issue stays short; the plan of the change is in `tasks/plan.md`
and its checklist in `tasks/todo.md` on the branch, ticked as each task is done. Work found along
the way that is outside the issue becomes its own issue. Read
`.garura/user-provided/managing-work.md` before filing or working an issue.

## Reference

- `docs/standards/command-standard.md` — how a command is built and checked
- `docs/standards/harness-standard.md` — the principles
- `core/grounding/glossary.md` — what each word means
- `docs/components/` — commands, skills, agents and context
- `docs/adr/_index.md` — decision records (ADR 072 to 078 for the 11 commands)
