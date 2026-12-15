# Feature: Undo the last swipe

Serves: bi-1   ·   Stage: confirmed - 2026-12-15

## Intent
The product owner takes back a mistaken swipe with one click while its countdown runs, never held up on the next card.

## Context
- Who: the product owner (A1).
- Depends on: A1, A3
- Read first: rule 4 of cap-catch-up
- Out of scope: taking back a typed change, a rejection (A3), or an answer a command already read.

## Expectation
- What the person sees and enters: rule 4 of cap-catch-up: an undo button counting down, beside the next card.
- When it is refused:
  - Undo the last swipe > the undo time has passed
- What the product keeps: the Answer withdrawn, or the Card back from left for later, unread in its place (DATA.md).
- What it sends: nothing.
- Rules: a command reads a swipe only after its undo time (A3).
- Acceptance criteria:
  - Given the product owner swiped a card right 10 seconds ago, when she clicks undo once, then the card is in front of her again, unread, and no approval counts.
  - Given she swiped a card left, when she clicks undo, then the card is back in its place, not at the end.
  - Given she swiped right, when the countdown runs, then the next card is already in front of her and she can answer it.
  - Given the countdown has ended, when she looks for undo, then it is gone.
  - Must never: a command reads an answer that was undone.
  - Must never: undo takes back anything but the last swipe.
  - Must never: the countdown stops her answering the next card.
- Example: A shop's owner swipes right on a decision record by mistake, answers the next card, then clicks undo before the countdown ends; the record is back, unapproved.

## Sources
- statement-2026-12-15-b.md:1
- issue-1087.md:12
