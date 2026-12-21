# Feature: Write the run record the evidence setting asks for

Serves: bi-33   ·   Stage: confirmed - 2026-12-21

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
  - Check the run > no summary or too long
  - Check the run > a summary at full
- What the product keeps: a run record [2] [3].
- What it sends: nothing.
- Rules:
  - At summary the command gives at most 100 words, and the record, with the depth, what was turned off, the check and what each role was told, at most 150, cut short past that [2] [4].
  - At full the check adds the depth, the practice pages or what each role was told, the decisions recorded and the run check, each once however often it runs [3].
  - A run has one short record however often it is checked [5].
- Acceptance criteria:
  - Given a run at full checked twice, when the record is read, then it holds "## Run check" once [3] (proven by [6])
  - Given a run at full, when the record is read, then it holds "## Depth" once [3] (proven by [7])
  - Given a summary of 101 words, when the run is checked, then nothing is checked yet [4] (not proven by a test)
  - Must never: a short record holds more than 150 words [2] (not proven by a test)
  - Must never: a command writes a run record by hand at light [1] (proven by [8])
- Example: /merge-work at standard writes a record of 46 words: what landed, the depth and "Check: every step was done, in order."

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/config.yaml:58-66
- [2] code: garura:core/components/commands/_shared/run_check.py:1166-1187
- [3] code: garura:core/components/commands/_shared/run_check.py:1148-1157
- [4] code: garura:core/components/commands/_shared/run_check.py:1196-1203
- [5] code: garura:core/components/commands/_shared/run_check.py:1160-1163
- [6] test: garura:core/components/commands/_shared/test_run_check.py:86-96
- [7] test: garura:core/components/commands/_shared/test_run_check.py:249-256
- [8] test: garura:core/components/commands/_shared/test_count_calls.py:104-111
