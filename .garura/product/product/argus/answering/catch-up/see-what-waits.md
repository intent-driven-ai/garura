# Feature: See what waits

Serves: bi-1   ·   Stage: confirmed - 2026-12-15

## Intent
The product owner sees every card that waits for her, across projects, in one stack.

## Context
- Who: the product owner (A1).
- Depends on: A1, A8, A12
- Read first: bi-1
- Out of scope: answering a card.

## Expectation
- What the person sees and enters: one card at a time, newest stop first, each saying its project and step, and a bar at the top with how many cards are left (issue-1087.md:13-14).
- When it is refused:
  - See what waits > nothing waits
- What the product keeps: nothing new; it shows Stop and Card.
- What it sends: nothing.
- Rules: cards left for later come after every unread card (issue-1087.md:9). A changed card is unread again (issue-1086.md:10). Only product model and decision record cards show for now (statement-2026-12-15-b.md:1).
- Acceptance criteria:
  - Given stops wait in two projects, when the product owner opens Argus, then one stack shows the cards of both, newest stop first, each naming its project and step.
  - Given 7 cards wait and 2 are answered, when she looks at the bar, then it shows 5 left.
  - Given every card is answered or left for later a second time, when the last one is done, then "All caught up" shows with the cards left for later listed.
  - Must never: a card asks the person to open a file to know what they approve.
  - Must never: a card of a stop that no longer waits is shown as waiting.
- Example: On the train, a product owner opens Argus; a shop's decision record cards come first, as the newest stop, then a clinic's Review 1 cards.

## Sources
- issue-1087.md:5, 9, 13-14
- issue-1085.md:5, 36
- issue-1086.md:10
- statement-2026-12-15-b.md:1
