# Feature: Confirm the model on one page

Serves: bi-38   ·   Stage: proposed

## Intent
The owner reads one page with every open question and its proposed answer, and only their explicit yes confirms the model.

## Context
- Who: a product owner at the keyboard [1].
- Depends on: none.
- Read first: bi-1; Correct the model at the last page.
- Out of scope: the pages asked from code for each capability, which Write one capability from its code covers.

## Expectation
- What the person sees and enters: one page, whole [8]: what they approve, naming every part their yes confirms [9], what changed, the assumptions that matter most, each open question with its proposed answer and what it rests on, and links to the full files [1] [2]. They type yes, or answer a question otherwise.
- When it is refused:
  - Confirm the model > the reply decides nothing
- What the product keeps: their words, who and when; each proposed part confirmed with the date; each question with a proposed answer settled as one line [1] [3].
- What it sends: nothing.
- Rules:
  - A question with no proposed answer stays open after the yes [3].
  - After the yes only the check runs: no author and no second review [3].
- Acceptance criteria:
  - Given a plain yes, when it is recorded, then every proposed part is confirmed, each proposed answer settled, and the check runs [3] (proven by [4])
  - Given open questions, when the last page is made, then it holds every one [2] (proven by [5])
  - Given the last page turned off, when the run ends, then nothing is confirmed and the reply says the stop was skipped [1] (proven by [6])
  - Must never: a part is confirmed without the owner's explicit yes [1] [3] (proven by [6])
  - Must never: a part that is not proposed, or not in the index, is changed [3] (proven by [7])
- Example: the owner types yes and answers one question otherwise; that question is settled as they said.

## Sources
- Checked against: garura 025280d38acb23c0ac5fc551b6cdb2e9e61ebd1e
- [1] code: garura:core/components/commands/specify-product/SKILL.md:95-110
- [2] code: garura:core/components/commands/_shared/handoff.py:969-981
- [3] code: garura:core/components/commands/specify-product/scripts/set_stage.py:1-24
- [4] test: garura:core/components/commands/specify-product/scripts/test_set_stage.py:43-57
- [5] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:156-168
- [6] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:170-177
- [7] test: garura:core/components/commands/specify-product/scripts/test_set_stage.py:64-68
- [8] person: statement-2026-12-28.md:2
- [9] person: statement-2026-12-28.md:11
