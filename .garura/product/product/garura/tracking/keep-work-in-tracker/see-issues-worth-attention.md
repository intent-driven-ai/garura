# Feature: See the issues worth attention now

Recommended: R70, from a document

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A fixed view cuts the open issues to at most ten worth attention now, each with a reason, so a person sees where to start [1].

## Context
- Who: a developer or a team lead at the project (A10) [1].
- Depends on: A10.
- Read first: bi-35; fn-read-issues.
- Out of scope: the next command for one issue (C11).

## Expectation
- What the person sees and enters: one of the fixed views; back, at most ten open issues, each with its kind and why it is listed [1].
- When it is refused:
  - Reach the tracker > the host could not say or refused
- What the product keeps: nothing; the view is printed (DATA.md, An issue on the tracker) [1].
- What it sends: nothing.
- Rules:
  - Never more than ten issues [1].
  - Each issue listed says why [1].
  - Garura did this once and dropped it [2].
- Acceptance criteria:
  - Given twenty open issues, when the view runs, then at most ten are shown, each with a reason [1]
  - Given no open issue, when the view runs, then it says there is none [1]
  - Must never: an issue is listed with no reason [1]
  - Must never: the view changes an issue [1]
- Example: a team lead asks for the issues worth attention; seven of thirty open issues are shown, two marked as blocked work.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:31
- [2] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:67
- [3] person: statement-2026-12-21-c21-recs.md:1
