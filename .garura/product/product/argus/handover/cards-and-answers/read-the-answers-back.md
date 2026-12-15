# Feature: Read the answers back like a typed reply

Serves: bi-2   ·   Stage: confirmed - 2026-12-15

## Intent
A waiting command asks Argus for the person's answers and reads them as if typed at the terminal, goes on only when every current card is answered, and never counts an answer to an older card.

## Context
- Who: a Garura command that waits; each answer names the product owner who gave it (A1).
- Depends on: A1, A3, A6
- Read first: rules 2 to 7 of cap-cards-and-answers
- Out of scope: what the command does with each answer.

## Expectation
- What the person sees and enters: nothing here.
- When it is refused:
  - Ask for the answers > Argus cannot be reached
  - Ask for the answers > a card has no answer
  - Ask for the answers > an answer was given to an older fingerprint
- What the product keeps: nothing new; it reads each Answer with who and when.
- What it sends: nothing.
- Rules: an answer from Argus passes the run check the way a typed answer does, with who and when (issue-1086.md:18).
- Acceptance criteria:
  - Given every current card of a stop is answered, when the command asks for the answers, then it carries on, and its run check records who answered and when.
  - Given one card is left for later, when the command reads the answers, then it keeps waiting.
  - Given a card's fingerprint changed after it was answered, when the command reads the answers, then that answer does not count and the card is unread again.
  - Must never: a changed page accepts an answer to its older version.
  - Must never: an answer from Argus passes the run check without who and when.
- Example: The shop's owner swipes right on the last decision record card in the evening. After the 30-second undo time, the waiting command reads her approval as it would a typed "yes", and goes on.

## Sources
- issue-1086.md:10-12, 18-19
- issue-1085.md:31-32, 37
- statement-2026-12-15.md:8
- statement-2026-12-15-b.md:1
