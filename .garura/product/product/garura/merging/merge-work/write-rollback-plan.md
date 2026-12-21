# Feature: Write the plan to roll the merge back

Serves: bi-19   ·   Stage: confirmed - 2026-12-21

## Intent
Each merge has a plan to take it back, made only from what the repository says.

## Context
- Who: the product, a script; a developer or a tech lead reads it [1].
- Depends on: none.
- Read first: bi-19.
- Out of scope: a release: Garura deploys nothing [1].

## Expectation
- What the person sees and enters: on the page, about 130 words; after the merge, the whole plan [2] (proven by [3]).
- When it is refused:
  - Keep the rollback plan > comment refused
- What the product keeps: the rollback plan, as DATA.md names it [4] [5].
- What it sends: the whole plan as one comment on the pull request, once [5] (proven by [6]).
- Rules:
  - When: two to four signs, from how the design says the running product is watched, else the planned features' "Must never" lines, then a failing test or build on the base [1] (proven by [7] [8]).
  - Not undone: a migration, deleted data, a published interface, packages, settings, infrastructure, each with what else to do or "not known: decide before you merge" [1] (proven by [9]).
  - The command fits how it landed: squash, merge commit or rebase [10] (proven by [11]).
  - How long: a line of the repository that says so, else "not measured" [1] (proven by [12]).
  - It is kept at every setting of the records, naming the real merge commit [5] (proven by [13]).
- Acceptance criteria:
  - Given a change with a migration, when planned, then the page names it as not undone [1] (proven by [3])
  - Given a squash merge, when it lands, then the plan names its merge commit [5] (proven by [13])
  - Must never: a time is invented [1] (proven by [8])
  - Must never: a change that could not be read is called clean [1] (proven by [14])
- Example: #42 adds a migration; the plan flags it, "not known: decide before you merge", and the time is "not measured".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/rollback.py:14-24
- [2] code: garura:core/components/commands/_shared/rollback.py:335-357
- [3] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:716-733
- [4] code: garura:core/components/commands/_shared/rollback.py:311-332
- [5] code: garura:core/components/commands/merge-work/scripts/merge_run.py:277-298
- [6] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:781-798
- [7] test: garura:core/components/commands/_shared/test_rollback.py:82-100
- [8] test: garura:core/components/commands/_shared/test_rollback.py:110-116
- [9] test: garura:core/components/commands/_shared/test_rollback.py:117-143
- [10] code: garura:core/components/commands/_shared/rollback.py:274-281
- [11] test: garura:core/components/commands/_shared/test_rollback.py:160-165
- [12] test: garura:core/components/commands/_shared/test_rollback.py:177-183
- [13] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:758-780
- [14] test: garura:core/components/commands/_shared/test_rollback.py:148-152
