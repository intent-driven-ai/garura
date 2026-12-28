# Feature: Name what a revert leaves behind

Serves: bi-42   ·   Stage: confirmed - 2026-12-21

## Intent
Before any code, the run names what a revert of the task's files would leave behind, judged by their names, so the approach and the person's yes cover it.

## Context
- Who: the product names it; the builder carries it into the approach [1] [2].
- Depends on: none.
- Read first: Doubt the approach to risky work before its code.
- Out of scope: the rollback plan of a merge.

## Expectation
- What the person sees and enters: each flag as one line on the page of a risky task [2].
- When it is refused:
  - End the task > no yes
- What the product keeps: nothing; the flags go with the task's start [1].
- What it sends: nothing.
- Rules:
  - The kinds: a data migration, data deleted or rewritten, a published interface or schema, the packages used, settings, and infrastructure or deployment [3].
  - Each says what else must be done, or "not known: decide before you merge" [3].
  - Tests, documents and Garura's own files never raise one [3].
- Acceptance criteria:
  - Given a task whose files name a data migration, when it begins, then one flag names that migration [1] (proven by [4])
  - Given a task with no such file, when it begins, then no flag is named [1] (proven by [4])
  - Must never: a flag says a revert brings back what a migration changed [3] (not proven by a test)
  - Must never: a test file raises a flag [3] (not proven by a test)
- Example: a task lists a migration of visits; the flag says the data stays as the migration made it.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/build-work/scripts/task_step.py:144-145
- [2] code: garura:core/components/commands/_shared/doubt-check.md:17-20
- [3] code: garura:core/components/commands/_shared/rollback.py:18-70
- [4] test: garura:core/components/commands/build-work/scripts/test_task_step.py:304-309
