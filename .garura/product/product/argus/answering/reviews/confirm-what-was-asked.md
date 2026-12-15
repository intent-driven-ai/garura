# Feature: Confirm the product record is what was asked (Review 1)

Serves: bi-1   ·   Stage: confirmed - 2026-12-15

## Intent
The product owner confirms, rejects or corrects every goal, feature and guess of the product model on cards, before design starts.

## Context
- Who: the product owner who asked for the product (A1).
- Depends on: A1, A9, A16
- Read first: bi-1
- Out of scope: marking anything confirmed (issue-1085.md:30).

## Expectation
- What the person sees and enters: a card for each goal and how it is proven; each new or changed feature in one or two sentences; each replaced rule, old and new side by side; each assumption that matters; each open question with its proposed answer (issue-1088.md:13-17).
- When it is refused:
  - Type a change > it sends back or drops with no reason
  - Reject a card > there are no comments
- What the product keeps: an Answer for each card.
- What it sends: nothing.
- Rules: a swipe right puts the recommended change into the product model, open bug and all (statement-2026-12-15.md:2); a rejection keeps it out, with the comments (statement-2026-12-15-b.md:1). Approving an assumption turns the guess into a decision (issue-1088.md:16). Approved goals and features are marked confirmed; a dropped one is taken out, its reason kept (issue-1088.md:23-24).
- Acceptance criteria:
  - Given a change replaces a rule, when its card shows, then the old rule and the new one stand side by side.
  - Given a feature card, when the product owner types "drop" with a reason, then the answer holds the reason.
  - Given she corrected one assumption, when the stop is written again, then only the changed cards come back unread.
  - Must never: a replaced rule is shown without the rule that replaces it.
  - Must never: confirming, dropping or correcting a goal or feature needs a file.
- Example: A clinic reads "Three late cancellations end online booking" beside the old fee rule, and swipes right (issue-1088.md:29).

## Sources
- statement-2026-12-15.md:2
- statement-2026-12-15-b.md:1
- issue-1088.md:1-35
- issue-1085.md:15
