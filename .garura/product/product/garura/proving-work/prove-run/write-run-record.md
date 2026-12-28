# Feature: Write the run record the evidence setting asks for

Serves: bi-33   ·   Stage: proposed

## Intent
Each run leaves the record its evidence setting asks for, short or whole, with the run check in it once, so a person can see later what the run did and whether it was whole.

## Context
- Who: the command, at its last step [1].
- Depends on: none.
- Read first: bi-33; fn-close-run.
- Out of scope: the setting and its default at each depth (C20); approvals, kept at every setting (C18).

## Expectation
- What the person sees and enters: nothing; the record is in the issue's evidence [1].
- When it is refused:
  - Check the run > no summary
  - Check the run > a summary at full
- What the product keeps: a run record [2] [3].
- What it sends: nothing.
- Rules:
  - At summary the record holds the command's words whole, with the depth, what was turned off, the check and what each role was told; it has no limit of words [2] [9].
  - At full the check adds the depth, the practice pages or what each role was told, the decisions recorded and the run check, each once however often it runs [3].
  - A run has one short record however often it is checked [5].
- Acceptance criteria:
  - Given a run at full checked twice, when the record is read, then it holds "## Run check" once [3] (proven by [6])
  - Given a run at full, when the record is read, then it holds "## Depth" once [3] (proven by [7])
  - Given a run at summary with no words from the command, when it is checked, then nothing is checked yet [4] (not proven by a test)
  - Must never: a short record cuts the command's words [9] (proven by [10])
  - Must never: a command writes a run record by hand at light [1] (proven by [8])
- Example: /merge-work at standard writes a record of 46 words: what landed, the depth and "Check: every step was done, in order."

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/config.yaml:81-89
- [2] code: garura:core/components/commands/_shared/run_check.py:1417-1433
- [3] code: garura:core/components/commands/_shared/run_check.py:1399-1408
- [4] code: garura:core/components/commands/_shared/run_check.py:1442-1447
- [5] code: garura:core/components/commands/_shared/run_check.py:1411-1414
- [6] test: garura:core/components/commands/_shared/test_run_check.py:110-120
- [7] test: garura:core/components/commands/_shared/test_run_check.py:296-303
- [8] test: garura:core/components/commands/_shared/test_count_calls.py:104-111
- [9] person: statement-2026-12-28.md:4
- [10] test: garura:core/components/commands/_shared/test_settings.py:375-384
