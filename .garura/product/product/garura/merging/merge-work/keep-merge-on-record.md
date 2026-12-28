# Feature: Keep the merge on record

Serves: bi-45   ·   Stage: proposed

## Intent
The merge, its commit, the person's yes and the rollback plan stay on record on the base, and the run writes about itself only what the project's records setting asks.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: bi-18.
- Out of scope: the review's own record.

## Expectation
- What the person sees and enters: the reply: what landed and where, that the branch is gone and the issue closed, what is owed, the rollback command and where the plan is, and that /validate-work is next [2].
- When it is refused:
  - Keep the record > a secret
  - Keep the record > no branch
  - Keep the record > push refused
- What the product keeps: the approval of a merge and the rollback plan at every setting; the record of a merge run at "summary" and "full", as DATA.md names them [1] [3].
- What it sends: one commit on the base, "docs(runs): merge-work run for #<n>", pushed without force [4].
- Rules:
  - At "off" the yes and the plan are committed alone [3] (proven by [5]).
  - At "summary" the record holds the command's own words, with no limit [8]; at "full" a status follows each step [1] (proven by [6]).
  - At "summary" and "full", a run whose check fails is incomplete, and the reply says so [1].
  - A refused push, or no remote, leaves the record committed here, and the reply says so [2].
- Acceptance criteria:
  - Given the setting "off", when it lands, then the yes and the plan are committed on the base [3] (proven by [5])
  - Given "full", when the run ends, then the status and the record are there [1] (proven by [6])
  - Must never: a record that holds a secret is committed [4] (proven by [7])
  - Must never: a failed run check is called done [1] (not proven by a test)
- Example: at "summary", #42's record says what landed, merge commit 9c1e4d2 and that F2 is owed, and is pushed to main.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/merge-work/SKILL.md:122-135
- [2] code: garura:core/components/commands/merge-work/SKILL.md:134-141
- [3] code: garura:core/components/commands/merge-work/scripts/merge_run.py:611-628
- [4] code: garura:core/components/commands/merge-work/scripts/merge_run.py:586-608
- [5] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:604-627
- [6] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:984-1001
- [7] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:1002-1010
- [8] person: statement-2026-12-28.md:4
