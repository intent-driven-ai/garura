# Feature: Reject a card with comments

Serves: bi-1   ·   Stage: confirmed - 2026-12-15

## Intent
The product owner says no to what a card proposes, with her comments, never confused with leaving it for later.

## Context
- Who: the product owner (A1).
- Depends on: A1, A3, A5, A6, A16
- Read first: rules 1 and 2 of cap-catch-up
- Out of scope: leaving for later (fn-leave-a-card-for-later); sending back or editing (fn-type-a-change); what the command does next (issue-1085.md:30).

## Expectation
- What the person sees and enters: a reject choice on every card, then her comments as text (statement-2026-12-15-b.md:1). A swipe never rejects.
- When it is refused:
  - Reject a card > there are no comments
  - Reject a card > the card changed since it was shown
  - Reject a card > the stop was already answered at the terminal
- What the product keeps: an Answer of kind rejection, with the comments, who, when and the card's fingerprint; read at once, with no undo (A3).
- What it sends: nothing.
- Rules: on a product model card, a rejection keeps the recommended change out of the model; on a decision record card, the record is not approved (statement-2026-12-15.md:2, statement-2026-12-15-b.md:1).
- Acceptance criteria:
  - Given a decision record card, when she rejects it with a comment, then the rejection is kept with it, her name, the time and the fingerprint.
  - Given she picks reject and types nothing, when she sends it, then it is refused and nothing is kept.
  - Given a rejection, when the command asks for the answers, then it reads the rejection and its comments at once, with no undo time.
  - Must never: a rejection is kept without comments.
  - Must never: a swipe left is kept or read as a rejection.
- Example: A bank's owner rejects "store payments with a provider abroad", commenting "payment data stays in the country".

## Sources
- statement-2026-12-15-b.md:1
- statement-2026-12-15.md:2
- issue-1085.md:30
