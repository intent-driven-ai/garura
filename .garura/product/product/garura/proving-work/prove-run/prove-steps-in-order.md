# Feature: Prove every step left its result, in this run and in order

Serves: bi-33   ·   Stage: confirmed - 2026-12-21

## Intent
At the close, every step of the run is shown to have left its result, made in this run and in order, so a skipped or reused step cannot pass.

## Context
- Who: the command's check, at the close [1].
- Depends on: none.
- Read first: bi-33; fn-start-run-on-record.
- Out of scope: the stop; what agents opened.

## Expectation
- What the person sees and enters: nothing until the close [1].
- When it is refused:
  - Leave out an optional step > not optional
  - Leave out an optional step > no reason
  - Check the run > something missing
- What the product keeps: each optional step left out, with why, in the run; what is missing or out of order, in the run check's result [2] [3].
- What it sends: nothing beyond the close.
- Rules:
  - A result counts when it is there, made in this run, holds the value asked for, and is not older than the brief it answers [4].
  - An agent's step counts only from a brief an agent was started from [5].
  - In a build each task has a commit of its own [6].
  - Only an optional step may be left out, with its reason; at the lighter settings one left undone is named as left out [2] [7].
- Acceptance criteria:
  - Given every step done in order, when the run is checked, then it closes as done and names what was left out [4] (proven by [8])
  - Given a result older than its brief, when the run is checked, then that step is named out of order [4] (proven by [9])
  - Given any one step left out, when the run is checked, then it is named and the run is incomplete [3] (proven by [10])
  - Must never: a check that failed counts as a step done [4] (proven by [11])
  - Must never: an optional step is left out without a word at full evidence [2] (proven by [12])
- Example: two tasks ticked in one commit are named at the close.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/_shared/run_check.py:63-65
- [2] code: garura:core/components/commands/_shared/run_check.py:746-756
- [3] code: garura:core/components/commands/_shared/run_check.py:1312-1339
- [4] code: garura:core/components/commands/_shared/run_check.py:879-933
- [5] code: garura:core/components/commands/_shared/run_check.py:967-1005
- [6] code: garura:core/components/commands/_shared/run_check.py:858-877
- [7] code: garura:core/components/commands/_shared/run_check.py:1272-1281
- [8] test: garura:core/components/commands/_shared/test_run_check.py:88-93
- [9] test: garura:core/components/commands/_shared/test_run_check.py:122-128
- [10] test: garura:core/components/commands/_shared/test_manifest_support.py:735-757
- [11] test: garura:core/components/commands/_shared/test_run_check.py:177-181
- [12] test: garura:core/components/commands/_shared/test_run_check.py:183-214
