# Feature: Send a stop's cards to Argus

Serves: bi-2   ·   Stage: confirmed - 2026-12-15

## Intent
Every Garura command that stops for a person sends its stop page to Argus as cards too, so Argus can show the stop without knowing anything about the command.

## Context
- Who: a Garura command that stops; no person acts here.
- Depends on: nothing beyond the sources.
- Read first: rules 1, 2 and 5 of cap-cards-and-answers
- Out of scope: what each review's cards show (cap-reviews).

## Expectation
- What the person sees and enters: nothing here.
- When it is refused:
  - Send the cards of a stop > a card and the page say different things
- What the product keeps: a Stop and its Cards, each with its content and fingerprint.
- What it sends: the cards of the stop, to the Argus at the address Garura's settings name, or to the one installed on the person's machine (statement-2026-12-15.md:8, 10).
- Rules: the cards hold the same content as the page (issue-1086.md:9), each with a fingerprint of its content (issue-1086.md:10).
- Acceptance criteria:
  - Given a command stops with 2 things to approve, 1 change, 1 assumption and 1 open question, when it sends its cards, then Argus holds 5 cards, one for each.
  - Given an open question on the page, when its card is written, then it holds the proposed answer, what it rests on, why it matters and the examples.
  - Given the page is written again with one changed part, when the cards are sent again, then only that card has a new fingerprint.
  - Must never: a command that stops for a person sends no cards.
  - Must never: the command's check passes when a card and the page say different things.
- Example: After Review 1 of a clinic booking product, the command writes its page and sends its cards; the owner's correction changes one assumption, and the rewrite gives only that card a new fingerprint.

## Sources
- issue-1086.md:9-10, 17
- statement-2026-12-15.md:8, 10
