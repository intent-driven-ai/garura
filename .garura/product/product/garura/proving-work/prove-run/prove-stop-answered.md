# Feature: Prove the person was shown the page and typed the answer

Serves: bi-33   ·   Stage: proposed

## Intent
At the close, the command's stop is shown to have been answered in words the person really typed, against the page they were shown word for word, or skipped because its switch is off.

## Context
- Who: the command's check, reading the session's record [1].
- Depends on: A8.
- Read first: bi-33; C18.
- Out of scope: asking and recording (C18).

## Expectation
- What the person sees and enters: nothing until the close [1].
- When it is refused:
  - Check the run > something missing
- What the product keeps: for the stop, its switch and value, answered or skipped, and whether the words were found in the session [2].
- What it sends: nothing.
- Rules:
  - Words an agent wrote, or a line the coding agent added, are never the person's answer [3].
  - A stop whose switch is off needs no record at the lighter evidence settings; at full a skip must be recorded [2].
  - A yes to a risky approach answers its stop in later runs while DATA.md says it counts; criteria 1 to 3 then look at the run it was given in [9].
  - A stop skipped while its switch is on is not answered [2].
- Acceptance criteria:
  - Given an answer the person never typed, when the run is checked, then the stop is named: "the person typed no such words in this run; record the reply exactly as they typed it" [2] (proven by [4])
  - Given a page the person was not shown word for word, when the run is checked, then the stop is not answered [2] (proven by [5])
  - Given a page changed after the answer, when the run is checked, then the stop is not answered [2] (proven by [5])
  - Given a risky approach's yes and a page now in other words, when checked, then the stop is answered [9]
  - Must never: words of an agent count as the person's answer [3] (proven by [7])
  - Must never: a page of an earlier run stands for the page of this one [2] (proven by [8]), but for such a yes [9]
- Example: the owner typed "yes, confirm C19"; the close finds it.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/_shared/run_check.py:71-73
- [2] code: garura:core/components/commands/_shared/run_check.py:1175-1211
- [3] code: garura:core/components/commands/_shared/session_reads.py:120-144
- [4] test: garura:core/components/commands/_shared/test_run_check.py:234-242
- [5] test: garura:core/components/commands/_shared/test_run_check.py:264-280
- [7] test: garura:core/components/commands/_shared/test_run_check.py:244-249
- [8] test: garura:core/components/commands/_shared/test_run_check.py:281-284
- [9] person: statement-2026-12-25-approved-risk.md:6, 13-16
