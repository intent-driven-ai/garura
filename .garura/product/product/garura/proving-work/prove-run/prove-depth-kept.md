# Feature: Prove the run worked at the depth its settings or the person gave

Serves: bi-33   ·   Stage: confirmed - 2026-12-21

## Intent
At the close, the depth the run worked by is shown to be the one the settings give now, and a level the person did not type is caught, so no agent can lower the checks on its own.

## Context
- Who: the command's check, at the close [1].
- Depends on: A8.
- Read first: bi-33; the capability's rules.
- Out of scope: what each depth and setting does (C20).

## Expectation
- What the person sees and enters: nothing until the close; the run record names the depth and where it came from [2].
- When it is refused:
  - Check the run > something missing
- What the product keeps: the depth and what it comes to in plain words, in the run check's result and the run record [2].
- What it sends: nothing beyond the close.
- Rules:
  - The settings kept for the run must say what the depth script says now; a file written or changed by hand is named [1].
  - A level the run worked at must be one the person typed in the session [1].
- Acceptance criteria:
  - Given a settings file written by hand, when the run is checked, then it is named: "does not say what depth.py says now" [1] (proven by [3])
  - Given a run at deep that the person never typed, when the run is checked, then it is named: "the person typed no such level" [1] (proven by [4])
  - Given the person typed "--depth deep", when the run is checked, then the depth reads "Depth: deep, from what the person typed." [2] (proven by [4])
  - Must never: a level nobody chose changes what the run checks [1] (proven by [4])
  - Must never: the run record names the depth more than once [2] (proven by [5])
- Example: a builder sets the depth to light in the run's settings to skip the test writer; the close names that the file does not say what the settings give.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/run_check.py:978-988
- [2] code: garura:core/components/commands/_shared/run_check.py:1148-1152
- [3] test: garura:core/components/commands/_shared/test_run_check.py:273-276
- [4] test: garura:core/components/commands/_shared/test_run_check.py:258-271
- [5] test: garura:core/components/commands/_shared/test_run_check.py:249-256
