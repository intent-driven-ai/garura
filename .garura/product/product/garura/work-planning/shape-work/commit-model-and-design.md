# Feature: Commit what the earlier commands left

Serves: bi-41   ·   Stage: confirmed - 2026-12-21

## Intent
The product model, the screens, the design and the earlier commands' records that were left uncommitted land as one commit on the issue's branch before the plan, so building starts from a clean tree and nothing else rides along.

## Context
- Who: the product, on its own, once the work is on its branch [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the plan's own commit, made at the end of the run.

## Expectation
- What the person sees and enters: nothing when it commits; when it stops, the files it names, and they commit them or set them aside [1].
- When it is refused:
  - Commit the model and the design > off the issue's branch
  - Commit the model and the design > another file
  - Commit the model and the design > a secret
- What the product keeps: one commit, "docs: the product model and the design for #<n>", with no attribution line [2] [3].
- What it sends: nothing.
- Rules:
  - What it commits: the files of every product's model, screens and design (the quality bar and the decision records too), the project's notes for Garura, and the earlier commands' run records and questions [2].
  - A file git ignores is never in the way [2].
- Acceptance criteria:
  - Given the model and the design left uncommitted, when the run commits them, then they land as one commit and the tree is clean [2] (proven by [3])
  - Given the earlier commands' run records, when the run commits, then they go in the same commit [2] (proven by [4])
  - Given nothing uncommitted, when the run commits, then nothing is committed [2] (proven by [5])
  - Must never: a file outside those places is committed; the run stops and names it [2] (proven by [6])
  - Must never: a file that looks like a secret is committed, or its secret printed [2] (proven by [7])
- Example: the screens and the design of the clinic's bookings sit uncommitted beside a changed source file; nothing is committed and the source file is named.

## Sources
- Checked against: garura 2c76a8c12f72305da4a7c860f47f53089bc6295c
- [1] code: garura:core/components/commands/shape-work/SKILL.md:50-52
- [2] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:200-260
- [3] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:188-200
- [4] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:202-211
- [5] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:251-254
- [6] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:224-233
- [7] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:243-249
