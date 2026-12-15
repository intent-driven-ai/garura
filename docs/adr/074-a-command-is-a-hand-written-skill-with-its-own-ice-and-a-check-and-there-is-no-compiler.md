# ADR 074 — A Command Is a Hand-Written Skill With Its Own ICE and a Check, and There Is No Compiler

**Status:** Accepted — amended in part by [ADR 078](078-how-much-a-run-checks-and-writes-down-is-a-setting.md): §4, whether the test writer and the builder are apart is the setting `checks.test-writer`; and amended in part by [ADR 079](079-a-command-holds-the-workflow-and-a-sub-agent-does-the-work-of-its-role.md): §4, a command holds the workflow and a sub-agent does the work of its role
**Date:** 2026-12-14
**Level:** framework
**Decided by:** the product owner, who accepted the proposal · **Decided in:** #1084 (rewrite of Garura into 11 commands)
**Supersedes:** ADR 013 (in full) · ADR 025 (in part — the compiled, hash-locked skeleton and "the ICE pipeline: plays are still compiled"; its determinism rule for scripts and its boundary of self-checking stand) · ADR 001 (in part — the layers: a command is not a play that must call agents, and the call limits go) · ADR 016 (in part — every play step dispatching an agent through the JSON contract)
**Amends:** ADR 039 — §9, the Standard Play Close as the first shared block: it goes with the plays · ADR 027 — the Garura row of "The layers": commands, personas, scripts and context replace "plays, agents, skills, memory, checkers"
**Affects:** `core/components/plays/build-play/`, `fix-play/`, `core/components/plays/build-loop/`, `fix-loop/` (deleted); `core/components/plays/_shared/play-close.md`; `core/tools/lint-play/`, `core/tools/lint-components/` (anchor-pair rule, source-only list); `docs/standards/harness-standard.md` (principles 2 and 4); `CLAUDE.md` (Behavioral Rules 2 and 4, Play Pipeline Rules); the agents in `core/components/agents/`
**ICE impact:** Each of the 11 commands gets its own `reference/ice.md` (intent, constraints, failure conditions, scenarios). The ICE of the four compiler plays goes with them.
**Business intent check:** none — how commands are written; no business intent and no kind changes.
**Related:** ADR 072, ADR 073, ADR 077, ADR 055, #1084

## Context

Garura's plays are compiled from their ICE by `/build-play` and `/fix-play` (loops by `/build-loop` and `/fix-loop`). A compiled play runs to 600 to 1,160 lines, holds a hash-locked step skeleton, and points to a shared close block. In the bake-off of 2026-12-12 the compiled specify plays cost two to three times more than the hand-written skills and wrote less; each winning skill was written in minutes and tuned in four rounds (`docs/evals/bakeoff/findings-2026-12-12.md`, §4 "Change"). Each play also read about 1.6 to 1.9 million cached tokens across up to 37 turns to write about 10,000 (findings §4, defect 6).

The winning IDSD v4 skill (`docs/evals/bakeoff/drafts/specify-v4/SKILL.md`, 231 lines) is hand-written, runs a check script, and hands one sub-agent only the output for a fresh-eyes review. That shape is what this ADR keeps.

## Decision

### 1. A command is a hand-written skill

Each command is a `SKILL.md` of at most 150 lines that orchestrates the work, and the practice it uses sits in worker skills of at most 250 lines each (`docs/standards/command-standard.md`); both are written and edited by hand. There is no compiler: `build-play`, `fix-play`, `build-loop` and `fix-loop` are removed, and so are the hash lock, the step skeleton and the shared play close.

### 2. Each command keeps its own ICE

Each command has `reference/ice.md` beside it: its intent, its constraints, its failure conditions and its scenarios. A change to what the command guarantees is made in `ice.md` and the `SKILL.md` together, in one commit.

### 3. A check confirms the skill still meets its ICE

Each command has a check script that confirms the skill still meets its `ice.md`, and fails the change when it does not. It proves that each scenario is named in a step and in a test; that the command keeps it is proved by the tests and the full runs. How the check reads the two files is set in the command standard (Work This Creates).

### 4. Sub-agents gather context, or must not see something

A command does its own work. It starts a sub-agent for one of two reasons:

- **To gather context.** One agent of a run, the `context-gatherer`, finds the pages the work needs through the context tool and puts copies in the issue's short-term context. Every skill, and every other agent, reads only those copies. This is the rule of ADR 039 §3, and it stands.
- **To keep something unseen.** The fresh-eyes reviewer, the test writer, the builder, the reviewers and the auditors must not see something the command has seen. Whether the test writer and the builder are apart is a setting (ADR 078).

Each agent is written as a persona with a "never receives" list that names what it is never given.

### 5. Mechanical work stays in scripts

A fixed sequence (checking a file, counting, cutting a branch, running tests) is a script the command calls. A model is used only where judgment is needed.

## Consequences

### Positive

- A person can read a whole command in one sitting and change it in minutes.
- Token cost drops: no skeleton, no per-step agent hand-off, no shared close read on every run.
- The ICE still states what each command guarantees, and the check keeps the two together.

### Negative / Risks

- Without a compiler, nothing writes a new command's structure for its author; consistency rests on a short standard and the check.
- A check that reads two text files can pass while the command's behaviour drifts; the scenario tests of each command (`tasks/plan.md`, Tests) carry that load.
- The JSON contract and STM hand-off between agents go for most work, so less of a run is on disk.

## Alternatives Considered

- **Keep the compiler and cut the plays' size** — the size and cost come from the compiled shape itself (skeleton, close, agent per step).
- **No ICE at all, as the reference commands have none** — the ICE is what a reviewer checks a command against; the bake-off did not test its removal.
- **Agents for every domain step (Agent-First)** — each agent hand-off re-reads context; the winning skills used one sub-agent, for fresh eyes only.

## For the Person Who Accepts This

### Harness standard principle 4 is replaced, not just reworded

- **What and where:** `docs/standards/harness-standard.md`, principle 4 "Every part is built from its intent", and principle 2 "Plays orchestrate, agents gather context, skills do the work".
- **What is wrong, or worth knowing:** principle 4 says a part is compiled from its ICE and records its fingerprint; that stops holding. Principle 2 says agents gather context for skills; that stands (ADR 039 §3), with one gatherer for each run.
- **Why it matters:** the standard is written for teams to copy; left as it is, it teaches the removed design.
- **What this decision does:** principle 4 becomes "every command keeps its ICE beside it and a check holds them together"; principle 2 becomes "a command does its own work; a sub-agent gathers the context, or must not see something".
- **What you decide:** nothing beyond accepting the rewrite.

## Work This Creates

- Write the command standard and the check tool (task 3 of `tasks/todo.md`).
- Remove the four compiler plays, `play-close.md` and the linter's anchor-pair rule.
- Rewrite the remaining agents as personas with a "never receives" list.

## References

- `docs/evals/bakeoff/findings-2026-12-12.md` §4
- `docs/evals/bakeoff/drafts/specify-v4/SKILL.md`, `docs/evals/bakeoff/drafts/design-v1/SKILL.md`
- `tasks/plan.md` ("What we are building")
