# Feature: File a defect under the story that brought it in

Recommended: R71, from a document

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A defect is recorded as a Bug under the story whose work brought it in, with its severity, so the team sees which work it came from and how bad it is [1].

## Context
- Who: the product, for /fix-work, for the developer who reported the defect (A10) [1].
- Depends on: A10.
- Read first: bi-35; fn-open-issue-with-kind.
- Out of scope: finding the defect's cause (C6).

## Expectation
- What the person sees and enters: the defect in their words; the story is the one whose work brought it in [1].
- When it is refused:
  - Reach the tracker > the host could not say or refused
- What the product keeps: the filed defect issue, with its parent and its severity (DATA.md, A filed defect issue) [1].
- What it sends: the Bug to the tracker [1].
- Rules:
  - The parent is a real link of the tracker, never a label [1].
  - Each defect has one severity [1] [2].
  - Today a defect is filed with no parent and no severity [3].
- Acceptance criteria:
  - Given a defect brought in by the story "Book a visit", when it is filed, then it is a Bug under that story [1]
  - Given a filed defect, when it is read, then it shows one severity [1]
  - Must never: a defect is filed with no severity [1]
  - Must never: a defect hangs under a story by a label only [1]
- Example: a double booking found after "Book a visit" merged is filed as a Bug under that story, severity P2.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:32
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:41
- [3] code: garura:core/components/commands/_shared/tracker.py:375-402
- [4] person: statement-2026-12-21-c21-recs.md:1
