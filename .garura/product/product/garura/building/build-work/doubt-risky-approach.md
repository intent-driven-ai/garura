# Feature: Doubt the approach to risky work before its code

Serves: bi-13   ·   Stage: confirmed - 2026-12-21

## Intent
Before any test of a risky task, its builder writes the approach, fresh eyes doubt it, and the person says yes, so work a revert may not undo never starts unseen.

## Context
- Who: the builder writes; a fresh-eyes reviewer doubts; the person says yes [1].
- Depends on: none.
- Read first: Name what a revert leaves behind.
- Out of scope: fixing a defect.

## Expectation
- What the person sees and enters: one page with the approach, what cannot be undone, and what each look found, or that nobody looked; an explicit yes [1].
- When it is refused:
  - Doubt the approach > wrong shape
  - End the task > no yes
- What the product keeps: the approach, each look's findings, and the yes, or why the words do not mean risk [1] [2].
- What it sends: nothing.
- Rules:
  - Risky words: sign-in, permissions, secrets, money, deletion, migrations, deploys, releases [3].
  - The approach is three to five sentences, with a contract of every line the task covers, and never claims to be right [2] (proven by [4]).
  - Looks: none at light, one at standard, two at deep, each a new reviewer [2] [5] (proven by [6]).
  - Words that do not mean risk are cleared with a reason [2] (proven by [7]).
- Acceptance criteria:
  - Given a risky task with no yes and no reason, when it ends, then nothing is committed [2] (proven by [10])
  - Given an approach that claims to be right, when doubt is asked, then it is refused [2] (proven by [4])
  - Given deep, when the approach is doubted, then two new reviewers look in turn [2] (proven by [6])
  - Given the check off, as at light, when a risky task ends, then it is committed with no yes [8] [13] (proven by [9])
  - Must never: a test or code comes before the yes [1] (proven by [11])
  - Must never: the second reviewer is told what the first found [2] (proven by [12])
- Example: a task deletes old visits; asked about today's, the approach keeps them.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/doubt-check.md:9-35
- [2] code: garura:core/components/commands/_shared/doubt.py:9-27
- [3] code: garura:core/components/commands/_shared/depth.py:53-68
- [4] test: garura:core/components/commands/_shared/test_doubt.py:64-76
- [5] code: garura:core/config.yaml:101-106
- [6] test: garura:core/components/commands/_shared/test_doubt.py:104-116
- [7] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:280-284
- [8] code: garura:core/components/commands/build-work/scripts/task_step.py:19-20
- [9] test: garura:core/components/commands/build-work/scripts/test_task_step.py:284-296
- [10] test: garura:core/components/commands/build-work/scripts/test_task_step.py:271-283
- [11] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:261-271
- [12] test: garura:core/components/commands/_shared/test_doubt.py:117-128
- [13] document: answers-c5-2026-12-17.md:1
