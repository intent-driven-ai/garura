# Feature: Get a yes before risky work

Serves: bi-42   ·   Stage: confirmed - 2026-12-28

## Intent
Before any test or code of a risky task, its builder writes the approach with what a revert would leave behind, fresh eyes doubt it and the person says yes, asked again only when that yes no longer counts [1].

## Context
- Who: the product names what a revert leaves behind; the builder writes the approach; a fresh-eyes reviewer; the person [2] [3].
- Depends on: A74, A75, Q52.
- Read first: bi-42; DATA.md, The approach to risky work: when a yes counts.
- Out of scope: fixes, which Fix the defect with a test that fails first covers; the rollback plan of a merge.

## Expectation
- What the person sees and enters: the approach, what cannot be undone, with one line for each thing a revert leaves behind [4], and the findings; after a change, the old yes's date and what differs [5]; an explicit yes [3].
- When it is refused:
  - Doubt the approach > wrong shape
  - End the task > no yes
  - End the task > changed since the yes
- What the product keeps: the approach to risky work [3]; what a revert leaves behind goes with the task's start, and nothing of it is kept apart [2].
- What it sends: nothing.
- Rules:

  **What a revert leaves behind**
  - The kinds: a data migration, data deleted or rewritten, a published interface or schema, the packages used, settings, and infrastructure or deployment [6].
  - Each says what else must be done, or "not known: decide before you merge" [6].
  - Tests, documents and Garura's own files never raise one [6].

  **The approach and the yes**
  - Risky words: sign-in, permissions, secrets, money, deletion, migrations, deploys, releases [7].
  - The approach: 3-5 sentences, and every line covered [8] (proven by [9]).
  - The doubt-check setting decides the looks [8]; off, the page says nobody doubted it [3] (Q52).
- Acceptance criteria:

  **What a revert leaves behind**
  - Given a task whose files name a data migration, when it begins, then one flag names that migration [2] (proven by [10])
  - Given a task with no such file, when it begins, then no flag is named [2] (proven by [10])
  - Must never: a flag says a revert brings back what a migration changed [6] (not proven by a test)
  - Must never: a test file raises a flag [6] (not proven by a test)

  **The approach and the yes**
  - Given the check on, no yes, no reason the words mean no risk, when the task ends, then nothing is committed [8] (proven by [11])
  - Given an approach claiming to be right, when doubt is asked, then it is refused [8] (proven by [9])
  - Given deep, when doubted, then two new reviewers look [8] (proven by [9])
  - Given the check off, when a risky task ends, then a yes given is recorded [5]; with none it is committed [8] (proven by [11])
  - Given a yes that still counts, when a later run starts, then it says "You approved this on <date>" and writes the tests [5]
  - Must never: a test or code comes before the yes [3] (proven by [12])
  - Must never: the second reviewer hears what the first found [8] (proven by [9])
  - Must never: a yes to another risk, or from another computer, counts [5]
  - Must never: a changed approach goes on or ends on the old yes, check on or off [5]
- Example: a task lists a migration of visits; the flag says the data stays as the migration made it, and the person says yes to the approach. When the approach changes: "You said yes on 25 Dec. Then: its row stays. Now: its row is deleted for good." [5]

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:9
- [2] code: garura:core/components/commands/build-work/scripts/task_step.py:144-145
- [3] code: garura:core/components/commands/_shared/doubt-check.md:17-43
- [4] code: garura:core/components/commands/_shared/doubt-check.md:17-20
- [5] person: statement-2026-12-25-approved-risk.md:6-23
- [6] code: garura:core/components/commands/_shared/rollback.py:18-70
- [7] code: garura:core/components/commands/_shared/depth.py:55-70
- [8] code: garura:core/components/commands/_shared/doubt.py:9-27
- [9] test: garura:core/components/commands/_shared/test_doubt.py:55-119
- [10] test: garura:core/components/commands/build-work/scripts/test_task_step.py:304-309
- [11] test: garura:core/components/commands/build-work/scripts/test_task_step.py:274-303
- [12] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:285-308
