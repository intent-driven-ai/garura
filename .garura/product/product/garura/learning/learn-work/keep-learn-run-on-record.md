# Feature: Keep the learning run on record as the evidence setting says

Serves: bi-47   ·   Stage: proposed

## Intent
A run writes down about itself what the evidence setting asks, and commits what it wrote on the issue's branch.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the lessons themselves.

## Expectation
- What the person sees and enters: a plain reply: the strongest lesson first, what the context now holds, what waits for them, the changelog, the sign-off, what is owed [2].
- When it is refused:
  - Close the learning run > its check fails
- What the product keeps: the record of a learning run, as DATA.md names it [3]; the approval at every setting [4].
- What it sends: nothing.
- Rules:
  - Evidence off: no record; summary: one short record, with no limit of words [11], and one check; full: a status after each step and a full record [1] [3].
  - A run that skipped a step, or whose stop the person neither answered nor turned off, closes as incomplete and names it; a sign-off not given is recorded as skipped [5] [9] [10] (proven by [6]).
  - On the issue's branch, what the run wrote is committed by name; on the default branch nothing is, and the reply says so [7].
- Acceptance criteria:
  - Given a full run, when it is recorded, then the record holds each lesson, where it went and the evidence it rests on [3] (proven by [8])
  - Given a run that skipped any step but the sign-off, when checked, then it closes as incomplete and names that step [5] [9] (proven by [6])
  - Given a run on the default branch, when it ends, then nothing is committed [7] (not proven by a test)
  - Must never: the run's working files or its status are committed [7] (not proven by a test)
  - Must never: a run with a step missing closes as done [5] [9] (proven by [6])
- Example: at standard, #42's run commits one short record and L1's page.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:98-108
- [2] code: garura:core/components/commands/learn-work/SKILL.md:114-116
- [3] code: garura:core/components/commands/learn-work/scripts/lessons.py:458-507
- [4] document: garura:core/components/commands/learn-work/reference/ice.md:51
- [5] document: garura:core/components/commands/learn-work/reference/ice.md:54
- [6] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:120-132
- [7] code: garura:core/components/commands/learn-work/SKILL.md:110-112
- [8] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:323-350
- [9] code: garura:core/components/commands/learn-work/reference/run.yaml:1-3
- [10] code: garura:core/components/commands/learn-work/reference/run.yaml:60-64
- [11] person: statement-2026-12-28.md:4
