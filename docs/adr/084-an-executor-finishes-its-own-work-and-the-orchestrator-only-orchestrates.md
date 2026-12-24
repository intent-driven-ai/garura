# ADR 084 — An Executor Finishes Its Own Work, and the Orchestrator Only Orchestrates

**Status:** Accepted
**Date:** 2026-12-25
**Level:** framework
**Decided by:** the product owner, who approved the design · **Decided in:** #1216
**Amends:** ADR 081 — §5, "the merge stays with the session that started it": the session that does the work checks it, has it reviewed and lands it; §4, what the session that runs the work does, is now orchestrating alone
**Affects:** `/view-orchestrator` (its brief, its way of working, `check_work.py`, which goes); `core/components/panels/`; `commands/_shared/pick_tests.py`, which reads the project's setting outside a command's run; the glossary
**ICE impact:** `/view-orchestrator` S12, S17, S18 and S19 say it, and S27 is new; the executor panel gains X30. None for the 11 commands.
**Business intent check:** instance — business intent 36 (one person runs a project's work in several sessions), still proposed; its pages change with this.
**Related:** ADR 079, ADR 080, ADR 081, #1199, #1206

## Context

`/view-orchestrator` told its session to check, review and land the work of the others. Every piece of work then waited for that one session, and the checks ran twice: once where the work was made, and once where it was handed out. The order of the work became a turn, so ready work waited behind work whose question nobody had answered.

The product owner's words: "They have to finish their entire work. You are only orchestrating." And on the order: "1 is just waiting on my input and I am not giving the answer, 2, 3, 4, 5 shouldn't be a blocker."

## Decision

### 1. An executor does its work to its end

The session that has an issue designs, builds, tests, has the work reviewed, puts right what was found, opens the pull request, merges, does what follows a merge and closes the issue. It uses Garura's command for each step.

It runs the tests its change touches. The whole suite belongs to a release, or to a project whose settings ask for it.

### 2. The orchestrator only orchestrates

It says what comes next, starts executors, sees where running work overlaps, tells what waits on the person, and keeps the list and the panel. It tests, reviews and merges nothing.

### 3. A reviewer is an executor of its own kind

An executor never reviews its own work. It starts reviewers inside its session, each in a fresh context that holds the change and what it must meet, never the executor's reasoning. The roles are those that exist: code, security, test coverage and fresh eyes. Both panels show a review while it runs, under its work.

### 4. The order is a recommendation

Work that is ready lands, also when work before it waits. Only work built on code that has not landed waits, and the panel names that work and the reason. Two that change the same files may run at once: whoever lands second brings the other's work in, resolves the conflicts, has a fresh reviewer read what was resolved, and runs the tests again that the change touches.

### 5. The yes to a merge is given where the work is

It is typed in the executor's session, or it is a standing yes in the notes, which the brief quotes. A message from the orchestrator is never a yes. A standing yes does not skip the page of `/merge-work`, which has its own setting, `human.merge-work`.

## Consequences

### Positive

- No work waits for one session, and no check runs twice.
- The person answers a question where the work is, and sees a review while it runs.
- One script less that has to know where a copy of the code is.

### Negative / Risks

- No script proves any more that the project's checks passed on the newest base. In its place stand the executor's own test run and the reviewers, who run the tests themselves. Where a project's host runs checks, `/merge-work` still waits for them.
- Two pieces of work on the same files cost whoever lands second a conflict and one more review.
- A running review is read from Claude Code's own record of a session, which may change. Then the panel shows no review, and the work goes on.
- `/review-work` cannot take a fix with no plan yet (#1155). Until it can, the executor starts the same reviewers itself.

## Alternatives Considered

- **The orchestrator goes on checking**: it is one more pair of eyes, and the one place all work waits for.
- **A session of its own for each reviewer**: the person would read more sessions, and a reviewer starts with no memory of the work either way.
- **The executor runs `check_work.py`**: it runs every check again each time the base moves, where the tests of what the change touches are enough.
- **No start while running work changes the same files**: it holds work back for a conflict that may be one line.

## References

- `.garura/project/issues/1216/specs/design.md`, the design the product owner approved
