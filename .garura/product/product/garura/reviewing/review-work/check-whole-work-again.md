# Feature: Check the whole work again as the product changes

Recommended: R21, from a document

Serves: bi-16, bi-8   ·   Stage: confirmed - 2026-12-21

## Intent
The whole built work is checked once all its tasks are finished, and again when more work is finished, a standard changes or an approved decision raises a level, so a pass stays true without slowing each task [1] [2].

## Context
- Who: a reviewer that did not build the work; a developer or a tech lead starts it [2].
- Depends on: Check the whole built work against its standards.
- Read first: bi-16; Review again only what changed since the last verdict.
- Out of scope: the second review of one change after a fix.

## Expectation
- What the person sees and enters: each standard that passed before and fails now, named [3].
- When it is refused: never.
- What the product keeps: each verdict beside the earlier ones, never written over [3].
- What it sends: nothing of its own.
- Rules:
  - The whole work is checked once, when every task is finished, never after each task, because checking after each task slows the work [1].
  - It is checked again when more work is finished, when a standard changes by its owner's update, and when an approved decision raises a level [2] [4].
  - Each run answers every standard as it is now [3].
  - Today the review starts only when every task of the task list is ticked, or the person names a part [5].
- Acceptance criteria:
  - Given every task of the work finished, when the review runs, then the whole work is checked once [1]
  - Given a standard that changed, when the whole work is checked again, then each standard that passed before and fails now is named [2] [3]
  - Given an approved decision that raises the maintainability level, when the work is checked again, then it is checked against the new level [4]
  - Must never: the whole work is checked again after each task [1]
  - Must never: an earlier verdict is written over [3]
- Example: a payments product moves maintainability from medium to high; the next check names two parts that passed at medium and fail now.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: statement-2026-12-17-c7.md:5
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:10
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-recheck-code/feature.md:11
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-recheck-code/feature.md:5-10
- [5] code: garura:core/components/commands/review-work/SKILL.md:3
