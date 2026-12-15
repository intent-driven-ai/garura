# Feature: Approve a decision record (Review 3)

Serves: bi-1   ·   Stage: confirmed - 2026-12-15

## Intent
After Garura designs how it is built, the product owner approves or rejects the decision record of each choice that is hard to undo.

## Context
- Who: the product owner (A1), who need not be a developer (issue-1090.md:9).
- Depends on: A1, A16
- Read first: issue-1090.md
- Out of scope: choices that are easy to undo; the cost card and the quality bar cards, which come later, one card type at a time (statement-2026-12-15-b.md:1).

## Expectation
- What the person sees and enters: a decision record card for each hard-to-undo choice: what is chosen, why, what else was considered and why it lost, and what undoing it would cost; the assumptions and open questions (issue-1090.md:13-16).
- When it is refused:
  - Approve a decision record > the card changed since it was shown
  - Reject a card > there are no comments
- What the product keeps: an Answer for each card.
- What it sends: nothing.
- Rules: a swipe right approves the choice's decision record, with who and when (statement-2026-12-15.md:2); a rejected record keeps the comments, and the choice is worked out again (statement-2026-12-15-b.md:1, issue-1090.md:13, 22).
- Acceptance criteria:
  - Given a hard-to-undo choice, when its card shows, then it says what is chosen, why, the alternatives and why each lost, and what undoing it would cost.
  - Given a decision record card, when she swipes right, then the record is approved with her name and the time.
  - Given a decision record card, when she rejects it with comments, then the comments are kept with the rejection.
  - Must never: two hard-to-undo choices share one card.
  - Must never: a decision record is approved by a swipe left or with no name and time.
- Example: A clinic approves the record of a booking store that cannot hold two visits at the same time; a bank rejects a service whose data leaves the country, with that comment (issue-1090.md:27-28).

## Sources
- statement-2026-12-15.md:2
- statement-2026-12-15-b.md:1
- issue-1090.md:1-33
