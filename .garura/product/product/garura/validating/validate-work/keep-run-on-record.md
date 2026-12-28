# Feature: Keep the run on record as the evidence setting says

Serves: bi-21   ·   Stage: proposed

## Intent
A run writes down about itself what the project's evidence setting asks, and commits its records alone on the issue's branch.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the verdict, which stays in its comment.

## Expectation
- What the person sees and enters: a reply in plain words: what was checked and whether it passed, what was not and why, what failed, and the next step, /fix-work #n for each failure or else /learn-work [2].
- When it is refused:
  - Close the run > a secret
  - Close the run > run check fails
- What the product keeps: the record of a QA run, as DATA.md names it [3]; the approval, when one was asked, at every setting [4].
- What it sends: nothing.
- Rules:
  - Evidence off: no record; summary: one short record, with no limit of words [12], that holds the overall verdict and what was not checked, and one check [1]; full: a status after each step and a full record [1] [4].
  - A run that skipped a step, or whose agent was given what it must never see, closes as incomplete and says what is missing [5] [6] (proven by [7] [8]).
  - On the issue's branch, the records are committed alone in one commit; on the base, nothing is committed and the reply says so [9] (proven by [10]).
- Acceptance criteria:
  - Given a full run, when it is recorded, then the record holds the overall verdict, each lens and where the verdict went [3] (proven by [11])
  - Given a run on the base, when kept, then nothing is committed [9] (proven by [10])
  - Must never: the records are committed with a file that looks like a secret [9] (not proven by a test)
  - Must never: a commit of the records holds anything outside the issue's evidence [9] (proven by [10])
- Example: at standard, #42's run writes one short record and commits it on feature/42-booking.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/validate-work/SKILL.md:118-125
- [2] code: garura:core/components/commands/validate-work/SKILL.md:129-131
- [3] code: garura:core/components/commands/validate-work/scripts/verdict.py:312-336
- [4] document: garura:core/components/commands/validate-work/reference/ice.md:53
- [5] document: garura:core/components/commands/validate-work/reference/ice.md:55
- [6] code: garura:core/components/commands/validate-work/reference/run.yaml:1-5
- [7] test: garura:core/components/commands/validate-work/scripts/test_run_manifest.py:27-34
- [8] test: garura:core/components/commands/validate-work/scripts/test_run_manifest.py:37-50
- [9] code: garura:core/components/commands/validate-work/scripts/lens_run.py:136-149
- [10] test: garura:core/components/commands/validate-work/scripts/test_lens_run.py:105-119
- [11] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:283-302
- [12] person: statement-2026-12-28.md:4
