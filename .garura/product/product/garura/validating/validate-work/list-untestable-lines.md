# Feature: List what the eval could not run, never as a pass

Serves: bi-10, bi-21   ·   Stage: confirmed - 2026-12-21

## Intent
Each line of a feature page that the eval marks untestable is listed with its reason, and the lens never passes while one stands.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: Run the hidden eval by script.
- Out of scope: making a line testable; /shape-work adds scenarios later.

## Expectation
- What the person sees and enters: under "Not checked: these criteria could not be run", each line's id and its reason [2].
- When it is refused: never.
- What the product keeps: each untestable line, with its id and reason, in the eval result [1].
- What it sends: nothing.
- Rules:
  - A scenario tagged untestable is listed and never run [1] (proven by [3]).
  - An untestable line with no scenario at all is listed too [4] (proven by [5]).
  - With no failure and one untestable line, the lens is incomplete, never pass [6] (proven by [3]).
- Acceptance criteria:
  - Given a scenario marked untestable, when the eval runs, then it is listed with its reason and no scenario counts as passed [1] (proven by [3])
  - Given an untestable line with no scenario, when the eval runs, then it is listed [4] (proven by [5])
  - Must never: an untestable line is counted as a pass [6] (proven by [3])
  - Must never: an untestable line is listed with no reason; one that gives none reads "no reason given" [4] (not proven by a test)
- Example: the line "greets in the person's language" waits on a translation service; it is listed with that reason, and the lens reads incomplete.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/scripts/run_eval.py:361-367
- [2] code: garura:core/components/commands/validate-work/scripts/verdict.py:164-167
- [3] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:189-197
- [4] code: garura:core/components/commands/validate-work/scripts/run_eval.py:390-397
- [5] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:199-204
- [6] code: garura:core/components/commands/validate-work/scripts/run_eval.py:401-402
