# Feature: Doubt the approach to risky work before its code

Serves: bi-13   ·   Stage: proposed

## Intent
Before any test of a risky task, its builder writes the approach, fresh eyes doubt it and the person says yes, asked again only when it no longer counts.

## Context
- Who: the builder; a fresh-eyes reviewer; the person [1].
- Depends on: A74, A75, Q52.
- Read first: DATA.md, The approach to risky work: when a yes counts.
- Out of scope: fixes.

## Expectation
- What the person sees and enters: the approach, what cannot be undone, the findings; after a change, the old yes's date and what differs [8]; an explicit yes [1].
- When it is refused:
  - Doubt the approach > wrong shape
  - End the task > no yes
  - End the task > changed since the yes
- What the product keeps: the approach to risky work [1].
- What it sends: nothing.
- Rules:
  - Risky words: sign-in, permissions, secrets, money, deletion, migrations, deploys, releases [3].
  - The approach: 3-5 sentences, and every line covered [2] (proven by [4]).
  - The doubt-check setting decides the looks [2]; off, the page says nobody doubted it [1] (Q52).
- Acceptance criteria:
  - Given the check on, no yes, no reason the words mean no risk, when the task ends, then nothing is committed [2] (proven by [6])
  - Given an approach claiming to be right, when doubt is asked, then it is refused [2] (proven by [4])
  - Given deep, when doubted, then two new reviewers look [2] (proven by [4])
  - Given the check off, when a risky task ends, then a yes given is recorded [8]; with none it is committed [2] (proven by [6])
  - Given a yes that still counts, when a later run starts, then it says "You approved this on <date>" and writes the tests [8]
  - Must never: a test or code comes before the yes [1] (proven by [7])
  - Must never: the second reviewer hears what the first found [2] (proven by [4])
  - Must never: a yes to another risk, or from another computer, counts [8]
  - Must never: a changed approach goes on or ends on the old yes, check on or off [8]
- Example: "You said yes on 25 Dec. Then: its row stays. Now: its row is deleted for good." [8]

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/doubt-check.md:9-35
- [2] code: garura:core/components/commands/_shared/doubt.py:9-27
- [3] code: garura:core/components/commands/_shared/depth.py:53-68
- [4] test: garura:core/components/commands/_shared/test_doubt.py:64-128
- [6] test: garura:core/components/commands/build-work/scripts/test_task_step.py:271-296
- [7] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:261-284
- [8] person: statement-2026-12-25-approved-risk.md:6-23
