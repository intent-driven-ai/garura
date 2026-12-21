# Feature: Review a head that has no verdict

Serves: bi-16, bi-18   ·   Stage: confirmed - 2026-12-21

## Intent
A head commit with no approving verdict is reviewed before it can land, by /review-work's own steps, and one already approved or accepted is not reviewed again.

## Context
- Who: the product, a script that decides; then /review-work's steps as a run of their own [1].
- Depends on: none.
- Read first: bi-16; the capability's rules.
- Out of scope: how the review is done, which is /review-work's.

## Expectation
- What the person sees and enters: why it is or is not reviewed, in one line [1] [2].
- When it is refused: never.
- What the product keeps: whether this head must be reviewed, and why [2].
- What it sends: nothing of this run into the review's briefs [1].
- Rules:
  - The review is a run of its own, with its own start, depth, briefs, stop and record; when it stops, this run stops with its words [1] [3].
  - A head is not reviewed again when its verdict approves it, every must-fix finding of its verdict was accepted, or a person approved this exact commit on the host [2] (proven by [4]).
  - A head whose verdict asks for changes is not reviewed again until it changes [2] (proven by [5]).
  - Run records committed after a verdict leave it standing; any other later commit needs a new review [2] [6] (proven by [4]).
  - A change that has landed already needs no review [2] (proven by [7]).
- Acceptance criteria:
  - Given no pull request or no verdict, when decided, then the head is reviewed [2] (proven by [8])
  - Given an approved head and then a new commit of code, when decided, then it is reviewed again [2] (proven by [4])
  - Given a verdict that asks for changes on this head, when decided, then it is not reviewed again [2] (proven by [5])
  - Must never: one commit is reviewed twice [2] (proven by [4])
  - Must never: anything of this run goes into a reviewer's brief [1] (not proven by a test)
- Example: #42's head has no verdict; /review-work's steps post one, and the merge goes on from it.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/merge-work/SKILL.md:38-45
- [2] code: garura:core/components/commands/merge-work/scripts/ready_check.py:11-15
- [3] document: garura:core/components/commands/merge-work/reference/ice.md:12-13
- [4] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:308-321
- [5] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:322-332
- [6] document: garura:core/components/commands/merge-work/reference/ice.md:52
- [7] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:333-343
- [8] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:302-307
