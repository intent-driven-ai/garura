# Feature: Bring a branch that is behind up to date

Serves: bi-18   ·   Stage: confirmed - 2026-12-21

## Intent
When the base moved on, the base is merged into the branch and pushed, and the run waits for the checks before it checks again, so what lands was checked against today's base.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: resolving a conflict, which is the person's.

## Expectation
- What the person sees and enters: nothing when it merges cleanly; on a conflict, which base, and that the person resolves it [1].
- When it is refused:
  - Bring the branch up to date > conflict
  - Bring the branch up to date > fork
  - Bring the branch up to date > push refused
- What the product keeps: the new head of the branch [2].
- What it sends: the updated branch, to the host [2].
- Rules:
  - The base is merged in, never rebased, and the push carries no force [2] (proven by [3]).
  - A conflict stops the merge of the base and pushes nothing [2] (proven by [4]).
  - It runs when the branch is behind and nothing else blocks it, or only must-fix findings do [1].
  - The run waits until no check is running, at most half an hour, then checks again [1] [5].
  - With no remote, the base is merged and nothing is pushed [2] (proven by [6]).
- Acceptance criteria:
  - Given a branch behind its base, when updated, then the base is merged in, pushed, and the checks are waited for [1] (proven by [3])
  - Given a merge of the base that conflicts, when updated, then nothing is pushed [2] (proven by [4])
  - Must never: the branch is rebased or pushed with force [2] (proven by [3])
  - Must never: a branch from a fork is pushed here [2] (not proven by a test)
- Example: main moved on by two commits while #42 waited; main is merged into feature/42-statements, pushed, and the run checks again once the checks pass.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/merge-work/SKILL.md:58-60
- [2] code: garura:core/components/commands/merge-work/scripts/ready_check.py:280-301
- [3] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:270-290
- [4] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:291-301
- [5] code: garura:core/components/commands/merge-work/scripts/ready_check.py:317-329
- [6] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:890-899
