# Feature: Prove the person was shown the page and typed the answer

Serves: bi-33   ·   Stage: confirmed - 2026-12-21

## Intent
At the close, the command's stop is shown to have been answered in words the person really typed, against the page they were shown word for word and unchanged since, or skipped because its switch is off.

## Context
- Who: the command's check, at the close, reading the session's record (A8) [1].
- Depends on: A8.
- Read first: bi-33; C18, Record the answer in the person's own words.
- Out of scope: asking the person and recording the answer (C18).

## Expectation
- What the person sees and enters: nothing until the close [1].
- When it is refused:
  - Check the run > something missing
- What the product keeps: for the stop, its switch and value, whether it was answered or skipped, and whether the words were found in the session, in the run check's result [2].
- What it sends: nothing beyond the close.
- Rules:
  - Words an agent wrote, or a line the coding agent added, are never the person's answer [3].
  - A stop whose switch is off needs no record at the lighter evidence settings; at full a skip must be recorded [2].
  - A stop skipped while its switch is on is not answered [2].
- Acceptance criteria:
  - Given an answer the person never typed, when the run is checked, then the stop is named: "the person typed no such words in this run; record the reply exactly as they typed it" [2] (proven by [4])
  - Given a page the person was not shown word for word, when the run is checked, then the stop is not answered [2] (proven by [5])
  - Given a page changed after the answer, when the run is checked, then the stop is not answered [2] (proven by [6])
  - Must never: words of an agent count as the person's answer [3] (proven by [7])
  - Must never: a page of an earlier run stands for the page of this one [2] (proven by [8])
- Example: the product owner typed "yes, confirm C19" at 11:02 on the page shown at 11:00; the close finds those words and that page unchanged.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/run_check.py:65-67
- [2] code: garura:core/components/commands/_shared/run_check.py:938-974
- [3] code: garura:core/components/commands/_shared/session_reads.py:95-119
- [4] test: garura:core/components/commands/_shared/test_run_check.py:187-195
- [5] test: garura:core/components/commands/_shared/test_run_check.py:217-226
- [6] test: garura:core/components/commands/_shared/test_run_check.py:227-233
- [7] test: garura:core/components/commands/_shared/test_run_check.py:197-202
- [8] test: garura:core/components/commands/_shared/test_run_check.py:234-237
