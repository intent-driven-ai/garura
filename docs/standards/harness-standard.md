# The Harness Standard

How Garura builds its agentic harness, and why. Garura follows this standard in full, and it is
written so that a team can take it and build its own harness the same way. Each principle names
the decision record (ADR) it comes from, in `docs/adr/`. How one command is built and checked, rule
by rule, is in the [command standard](command-standard.md).

A **harness** is the set of parts that let coding agents do a team's work to a known standard: the
commands people type, the skills that hold the practice, the agents that work where something must
stay unseen, the scripts that do the mechanical parts, and the context they all read.

## The parts

| Part | What it is | Who uses it |
|------|------------|-------------|
| Command | One step of the work that a person types, written by hand with its intent beside it | a person |
| Skill | The practice for one piece of work, such as writing failing tests or cutting tasks | a command or an agent |
| Agent | A persona that works in a fresh context and never receives what it must not see | a command |
| Script | The mechanical part of a step: a fixed sequence with no judgment, with a test | a command or a skill |
| Context | What every agent decides from: the issue's notes, the project's context, the global context | one agent, the context-gatherer, and the commands' scripts; everyone else reads the copies they make |

## The principles

### 1. One command for each step of doneness

There are 11 commands, from a scoped requirement to accepted work, and each finishes one step a
team can name (ADR 072, ADR 073). A person learns the list once and always knows what to type
next; `/view-work` tells them when they forget, and the side panels keep it in sight (ADR 081).

*Why:* a bake-off on 2026-12-12 showed the heavier chain of plays, loops and plans cost the most
and delivered the least. A small set of steps a person can see is easier to learn, test and trust.

### 2. A command does its own work; a sub-agent gathers the context, or must not see something

A command runs its steps itself and uses skills for practice. It starts an agent for one of two
reasons. One agent of a run gathers the pages the work needs into the issue's short-term context,
and every skill and other agent reads only those copies (ADR 039 §3). Every other agent is there
because it must not see something the command has seen: the fresh-eyes reviewer never sees the
author's reasoning, the test writer never sees the code, the builder never sees the tests, and the
reviewers and auditors never see each other's findings. Every agent has a **Never receives** list,
and an agent never starts another agent (ADR 074). Sub-agents keep the context clean and let work run side by side: one
that stops in the middle of its job is woken or replaced as its `wake:` setting says, a finished job always gets a new
agent, and only JSON and files pass between steps, never the chat with the person.

*Why:* each hand-off to an agent re-reads context and costs tokens. An agent earns its cost only
when its fresh eyes are the point.

### 3. Mechanical work is a script, judgment is a model

A fixed sequence, such as cutting a branch, checking a file, counting criteria or calling the
tracker, runs as a script with a test. A model is used only where judgment is needed (ADR 025,
ADR 074).

*Why:* a script gives the same answer every time and costs nothing to run again. A model asked to
do mechanical work drifts, and it costs tokens on every run.

### 4. Every command keeps its intent beside it, and a check holds them together

Each command has `reference/ice.md`: its goal, limits, failure conditions and scenarios. A change
to what the command guarantees is made there first and in the command's `SKILL.md` in the same
commit. A shared check confirms each scenario is named in a step and in a test. There is no
compiler (ADR 074).

*Why:* the intent is what the team agreed. A command edited away from its intent stops doing what
was agreed, and the check makes that drift visible.

### 5. The check comes from someone other than the builder

Tests are written, and seen to fail, before the code exists, by an agent that never sees the code
(where a team sets `checks.test-writer` to `same`, or works at light, one builder writes both, the test first).
The hidden eval of each feature is written from the feature page and run by a script with no
agent and no score (off at light, and the verdict then says that nobody ran one). From standard up, fresh eyes read the product
model, the screens, the design and the plan against their sources. The approach to risky work is
doubted by fresh eyes before its code, at deep twice and each time by a new agent, and a person says yes to it knowing what they found. The verdict on a pull request comes from reviewers who did not write it
(ADR 077, `builder-isolation.md`).

*Why:* anything a builder can read, it ends up writing to. A check the builder never saw is one it
could not game.

### 6. The quality bar is written down and never lowered to pass

`<arch>/CONSTRAINTS.md` holds the project's quality bar with numbers and the tool that checks each one. A
floor guard stops any change that skips or deletes a test, adds a suppression comment, leaves a
stub, lowers a threshold or adds an exception (ADR 077). A team can turn the guard off; every later view of the change
then says that nobody looked, so it stays owed (ADR 078).

*Why:* agents write more code than a person reads, so "good enough" has to live in checks, not in
someone's head.

### 7. The product model is the record of what was asked

The product model holds business intents and one page per feature with its Intent, Context and
Expectation, the data the product keeps and an Actions table per capability. Every rule and number
cites its source line, what no source says is a question, and a stated decision supersedes every page
that said the old rule (ADR 075).

*Why:* in the bake-off this light model was what a product owner trusted and what a builder could
start from without asking.

### 8. One issue, one branch, one pull request

Every change has one issue, one branch and one pull request. The plan of the change lives in
`<specs>/plan.md` and `<specs>/todo.md` on the branch, and every command keeps them current (ADR 072,
ADR 073).

*Why:* one thread per change is what a reviewer can review and what a person can follow.

### 9. Agents decide only from context, and every decision names its source

An agent answers from context and from what the command gives it. One agent of the run gathers the
context through the context tool, as copies in the run's own folder; every other part reads those copies
and looks nowhere else (ADR 039, section 3). When no tier answers, a context update is drafted for a
person to approve. Every decision
cites the source line, the assumption tag or the context it rests on (ADR 035, ADR 037, ADR 076).

*Why:* an answer with no source cannot be checked, and it repeats the model's guesses as if they
were the team's knowledge. And a page each part looks up for itself can fail to arrive with nobody
noticing; a list that is gathered once can be checked.

### 10. Ask once, and a stop for a person is a setting

A command gathers every question it cannot answer and asks them together, each with a proposed
answer and what it rests on. Each stop has an `on`/`off` key under `human:` in the config; with it
off, the command says it skipped the stop and goes on. "Sounds good" is never a yes.

*Why:* every stop costs a person's time. Asking once, with a proposal, respects it; a setting lets
each team choose where it wants to look.

### 11. How much a run checks and writes down is the team's choice, and what it leaves out is said

One preset, the depth, and a setting for each check beside it say how much a run does. A run can leave a
full record with every step proved, one short record with one check, or none (ADR 078). At every setting
the approvals, the verdicts, the accepted findings and the rollback plans are kept, and a check a person turned off is named.

*Why:* keeping a record of every step cost as much at light as at deep, and a team pays for it on each run.
What a person approved and what nobody checked are the two things no one can work out later.

### 12. One name, one meaning

Commands and skills are `<verb>-<object>`, agents are `<domain>-<role>`, each verb has one meaning,
five roles own the command verbs, and no name is exactly a built-in command of the coding tool
(ADR 046, ADR 066, ADR 073).

*Why:* people learn the words once and type them every day.

### 13. Installed parts never touch the source

Once installed, every command, skill, agent, script and tool reads, runs and names only installed
files (`.claude/skills/`, `.claude/agents/`, the installed `_shared/`, `.garura/core/tools/<name>/`),
never Garura's `core/` or `docs/`, and reads a practice page only as the copy gathered for its run. The admin tools
`install-garura` and `uninstall-garura` and the dev tests are the only exceptions; the linter rule
`installed-paths/source-path` checks it (ADR 055).

*Why:* a project that installs Garura has no `core/` folder. A part that reaches into the source
works only inside Garura's own repository.

## Naming, in short

| Kind | Shape | Examples |
|------|-------|----------|
| Command | `<verb>-<object>` | `specify-product`, `build-work`, `view-work` |
| Skill | `<verb>-<object>` | `author-task-plan`, `commit-files`, `cut-branch` |
| Agent | `<domain>-<role>` | `code-reviewer`, `test-engineer` |

| Role | Verbs | Commands |
|------|-------|----------|
| Specifier | `specify`, `learn` | `specify-product`, `learn-work` |
| Designer | `design` | `design-ux`, `design-tech` |
| Builder | `build`, `fix` | `build-work`, `fix-work` |
| Validator | `validate` | `validate-work` |
| Orchestrator | `shape`, `view` | `shape-work`, `view-work` |

`review-work` and `merge-work` have no role, and neither do the admin tools.

## How the standard is kept

- **The rule files:** `standards/rules/naming.md` in Phoenix context (for people) and
  `core/tools/lint-components/naming.yaml` (for the linter); the [command standard](command-standard.md).
- **The checks:** run `node core/tools/lint-components/index.js --target core/components` from the
  repository root, and `python3 core/components/commands/_shared/check_command.py
  core/components/commands/<command>` for each command. In an installed project, run
  `node .garura/core/tools/lint-components/index.js --layout installed --target .claude`.
- **A change to the standard** is a decision: it is recorded as an ADR in `docs/adr/`, and the rule
  files and this page change with it.
