# Feature: Start each run on record

Serves: bi-51   ·   Stage: proposed

## Intent
Each run of a command begins with one call that notes when it began, so the close can tell what this run made from what an earlier run left.

## Context
- Who: the command, at its first step, for the person who typed it [1].
- Depends on: A8.
- Read first: bi-51; the capability's rules.
- Out of scope: which product the run is on (C1); the depth (C20); copying practice pages.

## Expectation
- What the person sees and enters: the command they typed, and a depth when they typed one [1].
- When it is refused:
- What the product keeps: a run of a command, as DATA.md names it [2].
- What it sends: nothing.
- Rules:
  - A run that never closed is gone on with at the next start, unless a new one is asked for; at evidence off only a run that waits for the person, or whose judged lessons wait for their page [11] (proven by [12]), is gone on with [3].
  - A new run takes away the page and the answers of the run before [4]; only a yes to a risky approach still counts, for as long as DATA.md says (fn-get-yes-before-risky-work, fn-fix-defect-test-first) [10].
  - A result counts only when it is not older than the start; what the command makes just before it starts counts from the end of the run before [5].
- Acceptance criteria:
  - Given a run that never closed, when the command starts again, then that run goes on [3] (proven by [6])
  - Given a run that closed, when the command starts again, then a new run begins [3] (proven by [6])
  - Given a file left by an earlier run, when the run is checked, then it does not count [5] (proven by [7])
  - Must never: an answer given in an earlier run counts in a new one [4] (proven by [8]), but for that yes [10]
  - Must never: a run starts unrecorded at any evidence setting [1] (proven by [9])
- Example: the tech lead types /design-tech at 09:00; it stops for a question, and at 09:20 /design-tech goes on with the same run.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/_shared/run_check.py:16-26
- [2] code: garura:core/components/commands/_shared/run_check.py:474-476
- [3] code: garura:core/components/commands/_shared/run_check.py:469-473
- [4] code: garura:core/components/commands/_shared/run_check.py:474-494
- [5] code: garura:core/components/commands/_shared/run_check.py:834-841
- [6] test: garura:core/components/commands/_shared/test_run_check.py:222-226
- [7] test: garura:core/components/commands/_shared/test_run_check.py:170-175
- [8] test: garura:core/components/commands/_shared/test_run_check.py:281-284
- [9] test: garura:core/components/commands/_shared/test_count_calls.py:104-111
- [10] person: statement-2026-12-25-approved-risk.md:6, 13-16
- [11] person: statement-2026-12-28.md:9
- [12] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:709-726
