# Feature: Set how many tries a builder gets

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
A team sets how many rounds a builder gets on a task or a fix before it comes back to a person, one number for building and one for fixing.

## Context
- Who: a team lead, who edits the project's settings of Garura; no sign-in [1].
- Depends on: A9.
- Read first: bi-34.
- Out of scope: what a build or a fix does when the tries run out (C5, C6).

## Expectation
- What the person sees and enters: a whole number for /build-work and one for /fix-work [1] [2].
- When it is refused: never.
- What the product keeps: the two numbers, in the project's settings of Garura [1].
- What it sends: nothing; the run takes the number with its other settings [3].
- Rules:
  - With no number, or one that is not a whole number above 0, the builder gets 3 tries [1] [2] [3] [4].
  - A task whose tests still fail, or whose build still breaks, after the last try stops and asks the person; a fix does the same [5] [6] [9] [10].
- Acceptance criteria:
  - Given /fix-work's tries set to 2, when a fix starts, then the builder gets 2 rounds [4] (proven by [7])
  - Given no settings, when a fix starts, then the builder gets 3 rounds [4] (proven by [7])
  - Given 3 tries, when the third round of a task still fails, then the task stops and asks [5] [9] (proven by [8])
  - Must never: a builder gets a round more than the number set [9] [10] (proven by [8])
  - Must never: a value of 0 leaves a builder with no round at all [3] [4] (not proven by a test)
- Example: a team whose tests run for an hour sets /build-work's tries to 2, so a task that cannot pass reaches a person sooner.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/config.yaml:162-166
- [2] document: garura:README.md:248-249
- [3] code: garura:core/components/commands/_shared/run_check.py:473-475
- [4] code: garura:core/components/commands/fix-work/scripts/fix_run.py:137-139
- [5] document: garura:core/components/commands/build-work/reference/ice.md:48
- [6] document: garura:core/components/commands/fix-work/reference/ice.md:49
- [7] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:509-516
- [8] test: garura:core/components/commands/build-work/scripts/test_run_checks.py:172-179
- [9] code: garura:core/components/commands/build-work/scripts/run_checks.py:453
- [10] code: garura:core/components/commands/fix-work/SKILL.md:128
