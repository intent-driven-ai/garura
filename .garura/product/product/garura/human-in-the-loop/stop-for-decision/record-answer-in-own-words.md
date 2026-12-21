# Feature: Record the answer in the person's own words

Serves: bi-32   ·   Stage: confirmed - 2026-12-21

## Intent
A person's answer at a stop is kept as they typed it, with who and when, in the issue, and only against the checked page of this run.

## Context
- Who: the person who answers a stop; their name is the one the machine's git settings give, else "the person at the keyboard" [1].
- Depends on: A7.
- Read first: bi-32; fn-check-stop-page.
- Out of scope: what a yes confirms or settles for each command (C1 to C13); the yes to a merge, written on the branch it lands on (C8).

## Expectation
- What the person sees and enters: their reply, as typed [2].
- When it is refused:
  - Record the answer at a stop > it decides nothing
  - Record the answer at a stop > no checked page
- What the product keeps: an approval kept for the issue, one line each; the answer at a stop, in the run [2] [3].
- What it sends: nothing.
- Rules:
  - Kept at every evidence setting, in one file of the issue that is committed [3].
  - The same approval is written once [4].
  - At the lighter evidence settings the page shown is checked when the answer comes; one that fails approves nothing [5].
- Acceptance criteria:
  - Given a checked page and the reply yes, "as it is", when it is recorded, then the issue's approvals hold the command, who, when and the words on one line, at each evidence setting [3] (proven by [6])
  - Given no checked page of this run, when a reply is recorded, then nothing is kept [2] (proven by [7])
  - Must never: an answer is recorded against a page of an earlier run [8] (proven by [9])
  - Must never: a page that breaks its check approves anything [5] (proven by [10])
- Example: at 10:04 the product owner types "yes, confirm C18"; the issue's approvals gain that line with their name and the time.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/approvals.py:31-33
- [2] code: garura:core/components/commands/_shared/run_check.py:513-531
- [3] code: garura:core/components/commands/_shared/approvals.py:1-10
- [4] code: garura:core/components/commands/_shared/approvals.py:46-51
- [5] code: garura:core/components/commands/_shared/stop_page.py:63-65
- [6] test: garura:core/components/commands/_shared/test_settings.py:291-302
- [7] test: garura:core/components/commands/_shared/test_run_check.py:212-215
- [8] code: garura:core/components/commands/_shared/run_check.py:390-392
- [9] test: garura:core/components/commands/_shared/test_run_check.py:234-237
- [10] test: garura:core/components/commands/_shared/test_settings.py:304-311
