# Feature: Answer cards by keyboard and screen reader

Serves: bi-1   ·   Stage: confirmed - 2026-12-15

## Intent
On a laptop the product owner does everything a swipe does with the keyboard, and a screen reader reads each card correctly.

## Context
- Who: the product owner (A1).
- Depends on: A1
- Read first: rule 6 of cap-catch-up
- Out of scope: the accessibility of the products Garura builds (Review 2).

## Expectation
- What the person sees and enters: a key for each action: approve, leave for later, reject with comments, type a change, undo, and the next card (issue-1087.md:15, 21).
- When it is refused:
  - Approve a card > the card changed since it was shown
- What the product keeps: the same Answer as the swipe or the typed change it stands for.
- What it sends: nothing.
- Rules: a refusal message is read out by the screen reader when it shows (issue-1087.md:15). Once the undo time has passed, the undo key does nothing and says nothing, as the swipe's undo button is gone (rule 4 of cap-catch-up).
- Acceptance criteria:
  - Given a card on a laptop, when the product owner uses the approve key, then the same approval is kept as a swipe right keeps.
  - Given a card, when she uses the key for later, then it moves to the end, as a swipe left does.
  - Given a screen reader is on, when a card shows, then its project, its step and its whole content are read in order.
  - Must never: an action is possible by swipe and not by keyboard.
  - Must never: a refusal message shows without being read by the screen reader.
- Example: A product owner on a laptop goes through a dozen cards of Review 3 with the keyboard alone, then types an answer to the question on where the data is kept.

## Sources
- issue-1087.md:15, 21
