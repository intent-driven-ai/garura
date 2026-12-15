# Feature: Leave a card for later

Serves: bi-1   ·   Stage: confirmed - 2026-12-15

## Intent
The product owner puts a card aside without answering it, and it comes back at the end of the stack; leaving it is never read as a "no".

## Context
- Who: the product owner (A1).
- Depends on: A1, A12
- Read first: rule 1 of cap-catch-up; rule 4 of cap-cards-and-answers
- Out of scope: saying no (fn-reject-with-comments).

## Expectation
- What the person sees and enters: one swipe to the left on the card in front of them (issue-1087.md:9) on any card (statement-2026-12-15-b.md:1).
- When it is refused:
  - Leave a card for later > the stop was already answered at the terminal
- What the product keeps: no Answer. The Card moves to left for later, at the end of the stack (issue-1087.md:9; DATA.md, Card).
- What it sends: nothing. The command keeps waiting (issue-1088.md:19, issue-1086.md:12).
- Rules: leaving a card for later is not a "no" (issue-1086.md:12). A card left for later comes back once, after every other card; left again, it is listed under "All caught up" (issue-1087.md:13) until she picks it there or opens Argus again (A12).
- Acceptance criteria:
  - Given three cards wait, when the product owner swipes the first one left, then it shows again after the other two.
  - Given a card left for later came back and she swipes it left again, when no other card waits, then "All caught up" shows and lists that card.
  - Given a stop has one card left for later, when its command checks for answers, then it keeps waiting.
  - Must never: a card left for later is kept or read as a refusal.
  - Must never: a command goes on while one of its cards is left for later.
- Example: A shop's owner is unsure about "refunds go back to the same card" and swipes it left; it comes back after the other cards, and the command waits until she answers that evening.

## Sources
- statement-2026-12-15-b.md:1
- issue-1087.md:9, 13
- issue-1086.md:12
- issue-1088.md:19
