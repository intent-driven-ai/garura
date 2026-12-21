# Feature: Hand each reviewer only what it may see

Serves: bi-16   ·   Stage: confirmed - 2026-12-21

## Intent
Each reviewer judges the change from the change, the feature pages and the design alone, never from the author's reasoning, another reviewer's findings or the hidden eval.

## Context
- Who: the product, before the reviewers start [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: what each reviewer concludes.

## Expectation
- What the person sees and enters: the feature pages the index lacks, and the count of install files not reviewed [1].
- When it is refused:
  - Hand over the change > empty
  - Hand over the change > nothing new
- What the product keeps: what a reviewer receives: the diff with no commit message, the files it touches, the feature pages its criteria name with their capability pages, the design and the quality bar when there, and the criteria [2].
- What it sends: nothing.
- Rules:
  - Of Garura's own folder, only the product model, the screens' sources and the technical design are reviewed, so a change to the project's own settings of Garura reaches no reviewer: suspected defect D15 [2] [9] (proven by [3]).
  - Each reviewer asks the context tool for its standards, those the capability's rules list [10] [11].
  - A path that names an eval folder, a run record, a reviewer's findings, the self-review or the pull request's text is refused [2] (proven by [4] [5]).
  - At light, the reviewers added for risky tasks get only those tasks' files and criteria; when the plan names none of their files, they get every file [2] (proven by [6]).
- Acceptance criteria:
  - Given a change, when handed over, then each reviewer gets the diff, the touched files, the pages and the design [2] (proven by [7])
  - Given a criterion whose feature the index lacks, when handed over, then that feature is named as missing [2] (proven by [8])
  - Must never: a reviewer gets the hidden eval, a run record or the plan [2] (proven by [4])
  - Must never: a reviewer gets another reviewer's findings [2] (proven by [5])
- Example: a refund change gives its diff, the page "Refund a paid order" and the design, never the eval.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/review-work/SKILL.md:56-64
- [2] code: garura:core/components/commands/review-work/scripts/reviewer_inputs.py:12-59
- [3] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:215-224
- [4] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:79-91
- [5] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:92-102
- [6] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:108-150
- [7] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:67-78
- [8] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:103-107
- [9] code: garura:core/components/commands/review-work/scripts/reviewer_inputs.py:83-86
- [10] document: statement-2026-12-17-c7.md:1
- [11] code: garura:core/components/commands/review-work/SKILL.md:82-83
