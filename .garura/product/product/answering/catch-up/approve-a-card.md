# Feature: Approve a card by swiping right

Serves: bi-1   ·   Stage: confirmed - 2026-12-15

## Intent
The product owner approves what a card shows with one swipe, and that swipe counts exactly like a typed "yes".

## Context
- Who: the product owner (A1).
- Depends on: A1, A6
- Read first: rules 1 and 3 of cap-catch-up; the swipe rule of README
- Out of scope: changing what the card says, which is typed.

## Expectation
- What the person sees and enters: one swipe to the right; the card says what that swipe accepts (statement-2026-12-15.md:2). On a question card the proposed answer is on the card, and the swipe accepts it (issue-1087.md:11).
- When it is refused:
  - Approve a card > the card changed since it was shown
  - Approve a card > the stop was already answered at the terminal
- What the product keeps: an Answer of kind approval, with who, when and the fingerprint of the card seen (issue-1085.md:31), kept the moment it is given (issue-1087.md:20).
- What it sends: nothing.
- Rules: undo counts down 30 seconds after the swipe, while the next card already shows (statement-2026-12-15-b.md:1).
- Acceptance criteria:
  - Given a card is in front of the product owner, when she swipes right, then an approval is kept with her name, the time and the card's fingerprint, and the next card shows.
  - Given a question card, when she swipes right, then its proposed answer is kept as her answer.
  - Given she swipes right and closes the page at once, when she opens Argus again, then the approval is still there.
  - Must never: a swipe changes the words of a card or of the answer it accepts.
  - Must never: an approval is kept without who, when and the fingerprint of what they saw.
- Example: A clinic's product owner reads the assumption card "a patient books at most one visit a day" and swipes right at breakfast; Argus keeps her approval and shows the next card.

## Sources
- statement-2026-12-15.md:2
- statement-2026-12-15-b.md:1
- issue-1087.md:9, 11-12, 20
- issue-1085.md:31
