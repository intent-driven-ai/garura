# Feature: Type a change to a card

Serves: bi-1   ·   Stage: confirmed - 2026-12-15

## Intent
The product owner answers, edits, sends back or drops a card in typed words, never by a swipe.

## Context
- Who: the product owner (A1).
- Depends on: A1, A3, A5, A6, A9
- Read first: rule 2 of cap-catch-up
- Out of scope: what the command does with it (issue-1085.md:30); saying no to a card (fn-reject-with-comments).

## Expectation
- What the person sees and enters: a choice the card lists (A9), then text: an answer, an edit, "send it back" with a reason (issue-1087.md:10), or "drop" a feature with a reason (issue-1088.md:24). A question card keeps its proposed answer in sight (issue-1087.md:11).
- When it is refused:
  - Type a change > no choice is picked
  - Type a change > the text is empty
  - Type a change > it sends back or drops with no reason
  - Type a change > the card changed since it was shown
  - Type a change > the stop was already answered at the terminal
- What the product keeps: an Answer of kind typed change, with choice, text, reason, who, when and the card's fingerprint; read at once, with no undo (A3).
- What it sends: nothing.
- Rules: only what changed comes back as new cards (issue-1088.md:25).
- Acceptance criteria:
  - Given a question card, when she types another answer, then her words are kept.
  - Given a card, when she sends it back with a reason, then the reason is kept.
  - Given a typed change, when the command rewrites the stop, then only changed cards return unread.
  - Must never: a swipe changes what a card or answer says.
  - Must never: a card is sent back, or a feature dropped, with no reason kept.
- Example: A shop types "or as store credit" on the guess "refunds go back to the same card" (issue-1088.md:30).

## Sources
- issue-1087.md:10-11
- issue-1088.md:25, 30
