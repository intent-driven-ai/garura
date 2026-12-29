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
model they share is the IDSD v4 model (ADR 075). One repository may hold the models of several products, each in its own
folder: `.garura/product/product/<name>/`, with its screens in `.garura/product/ux/<name>/` and its design in
`.garura/product/arch/<name>/`; the issues stay shared. A command is told the product as its first word (`/design-tech argus`),
else takes the one its issue keeps, else the only one (`_shared/places.py`). How a command is built is in
`docs/standards/command-standard.md`.

## Architecture

```
core/components/           # the source: edit here
├── commands/              # the 11 commands and view-orchestrator: SKILL.md, reference/ice.md, scripts/
│   └── _shared/           # check_command.py, tracker.py, tasks.py, floor_guard.py
├── panels/                # the side panels of Claude Code: /view-executor, and what /view-orchestrator draws (ADR 081)
├── skills/                # worker skills (not user-invocable); _shared/asking-a-person.md
├── agents/                # 16 role agents, each with its model, its `wake:` line and a "Never receives" list
└── plays/                 # only the admin tools install-garura and uninstall-garura

core/tools/
├── context/               # the context tool, its guide (GUIDE.md) and its tests
└── lint-components/       # the component linter, and naming.yaml, the data of its naming rules

core/config.yaml           # the settings source; installed as .garura/core/config.yaml. Their values and what
                           # each depth gives them are in commands/_shared/settings.py: change both together
core/grounding/glossary.md # what each Garura word means
tasks/                     # plan.md and todo.md of the change on this branch
installer/install.sh       # the public installer
```

The install lays commands and skills in a target's `.claude/skills/`, agents in
`.claude/agents/`, the shared files in `.claude/skills/_shared/`, the tools in
`.garura/core/tools/<name>/`, and the context guide in `.claude/rules/garura-context.md`.
None of that is tracked here. The install brings no practice pages: they live only in Phoenix context,
which the context tool downloads to `~/.phoenix/core/context` the first time a command needs it. When
Phoenix context cannot be reached, a lookup that needs it fails with `tier_missing`; nothing stands in
for it. A folder an older install laid at `~/.garura/core/context/` is left alone and never read.

## Behavioral Rules

### 1. Source of Truth

Edit only `core/components/`, `core/tools/` and `installer/`. Never edit an installed copy under
a target's `.claude/` or `.garura/core/`; in this repository `.garura/` is an installed copy too
(see `.garura/CLAUDE.md`), and it changes only when a person asks for an install.

**Installed parts never touch the source.** An installed command, skill, agent, script or tool
reads, runs and names only installed files (`.claude/skills/`, `.claude/agents/`, the installed
`_shared/`, `.garura/core/tools/<name>/`), never `core/components/`, `core/tools/` or Garura's
own `docs/`, which the install never copies. It gets practice only by asking the context tool in its role (rule 6). The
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

Show a design, its options and the question for the person's yes in the chat reply itself. Never put them in a side pane or only
in a file, also when a hook or a tool says to write the plan to a file that opens in one.

### 5. User-Facing Voice (hard rule)

Lead every reply with what the person works on: the product, the feature, the outcome. File
paths, function names, line numbers, field names and agent or skill names go after, never in the
first sentence. A status update says the outcome before it lists what changed. When a command or
an agent's output breaks this, rewrite it before showing it. The full rule is
`standards/rules/user-facing-voice.md` in Phoenix context.

### 6. Each role asks for the context it needs

No command lists practice pages, and nothing is copied before a run. Each sub-agent asks the context tool
for what its role needs (`.garura/core/tools/context/`; its guide is `core/tools/context/GUIDE.md`,
installed as `.claude/rules/garura-context.md`): it says its role, the work and the project, sees what the
issue already holds, and asks once for what is missing. The tool looks in the issue's short-term context,
then the project's, then Phoenix context, and gives back sections in the words they were written in.
Commands and skills never read a page; skills use what their sub-agent hands them
(`skills/_shared/collecting-context.md`).

Practice pages live only in Phoenix context, outside this repository. A page says at its top when it
applies, so the tool can find it. What a role learns goes to the issue's short-term context. A lesson of merged work reaches
project context only on a person's yes in `/learn-work`; `/learn-work --promote-to-phx` submits it to Phoenix context as a
draft, and letting it in is the reviewer's act.

## How to run every test

Run each from the repository root unless it says otherwise. While a change is built and before it lands, run the test files it
touches, by name; the full run belongs to a release.

**Run the test files in parallel, adding one only while the machine has room** (#1187), with the
same runner the commands use. It starts one file, and every 5 seconds starts one more only while the
1-minute load is under 70% of the cores and at least 30% of memory is free. It never stops a running
file to make room. A file that fails only beside others is run again on its own before it counts as
a failure. macOS has no `timeout` command.

```bash
# every Python test under core/ and installer/, each file its own process (or name the files)
python3 core/components/commands/_shared/ramp_tests.py --log /tmp/garura-tests.log

# one command's intent coverage
python3 core/components/commands/_shared/check_command.py core/components/commands/<command>

# the side panels' own tests (they need Claude Code; the runner above starts them too, through view-orchestrator's test_panel.py)
claude plugin test core/components/panels/garura-panels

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
`standards/rules/naming.md` in Phoenix context; `core/tools/lint-components/naming.yaml` holds the
verbs, and the linter enforces them.

## No names in this repository

This repository is public. No commit, file or message names a person, a client or a company.
Model pages use personas, never real names.

## Work tracking

Each change is one GitHub issue, one branch (`feature/<n>-<slug>`, or `fix/<n>-<slug>` for a
defect) and one pull request. The issue stays short; the plan of the change is in `tasks/plan.md`
and its checklist in `tasks/todo.md` on the branch, ticked as each task is done. Work found along
the way that is outside the issue becomes its own issue. Read
`.garura/core/context/managing-work.md` before filing or working an issue.

## Reference

- `docs/standards/command-standard.md` — how a command is built and checked
- `docs/standards/harness-standard.md` — the principles
- `core/grounding/glossary.md` — what each word means
- `docs/components/` — commands, skills, agents and context
- `docs/adr/_index.md` — decision records (ADR 072 to 080 and 085 for the 11 commands, ADR 081 for the side panels)
<!-- garura:start — written by the Garura install; a re-install replaces this part, uninstall removes it -->
## Garura

This project uses Garura. When a person asks for work in plain words, use the command that fits, and say which one.
Answer a plain question yourself.

- A new idea, a requirement, a changed decision: `/specify-product`
- Screens: `/design-ux`. Technology and quality limits: `/design-tech`
- Plan it: `/shape-work`. Build the plan: `/build-work`. Something is broken: `/fix-work`
- Review it: `/review-work`. Land it: `/merge-work`. Test the result: `/validate-work`
- What we learned, or the sign-off: `/learn-work`. Where it stands: `/view-work`
- Beside the work, typed by the person: `/view-executor` shows this session's issue as phases and tasks; `/view-orchestrator`
  makes this session run the project's work, with a panel of all of it
- Only an opinion on code, security, speed or accessibility: the reviewer or auditor in `.claude/agents/`

Where things are kept:

- `.garura/product/`: what the product must do, its screens and its design. The commands above change it.
- `.garura/project/issues/<n>/`: the plan, notes, proofs and review of one issue.
- `.garura/core/context/`: what this project has learned.

Work on an issue always leaves notes in its folder. A command keeps its own. When no command fits, or the person
wants another way, work their way. Whoever does the work, you or a sub-agent, then keeps a note before the commit:
`python3 .claude/skills/_shared/keep_note.py --issue <n>` with `--asked` and `--answered`, `--decided`, `--corrected`
or `--left-open`, each in plain words.

Never open `evidence/eval/` in an issue's folder, and never give one sub-agent another's notes.

@.garura/CLAUDE.md
<!-- garura:end -->
