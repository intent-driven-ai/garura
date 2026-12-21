# Feature: Answer a stop's page as cards in a review tool

Recommended: R59, from a document

Serves: bi-32   ·   Stage: confirmed - 2026-12-21

## Intent
A person answers each stop's page as cards in a review tool, on a phone or a laptop, rather than in the terminal [1].

## Context
- Who: a person who approves, on a phone or a laptop [1].
- Depends on: A7.
- Read first: bi-32; fn-check-stop-page; fn-record-answer-in-own-words.
- Out of scope: what the page holds (fn-check-stop-page); proving at the end of a run that the page was shown (C19).

## Expectation
- What the person sees and enters: the page as cards: what is being approved, what changed, the guesses that matter and each open question; the person answers on the cards [1] [2].
- When it is refused:
  - Record the answer at a stop > it decides nothing
  - Record the answer at a stop > no checked page
- What the product keeps: the answer, with who and when [3].
- What it sends: nothing.
- Rules:
  - The page is the same checked page of at most 600 words; the cards change how it is shown, not what it holds [1] [2].
  - Today the page is shown in the terminal [1].
- Acceptance criteria:
  - Given a checked page with two open questions, when the person opens it in the review tool, then each part and each question shows as a card [1] [2]
  - Given an answer given on a card, when it is kept, then it holds the person's words, who and when [3]
  - Must never: an answer given on a card is kept with no checked page of this run [4]
- Example: In a delivery firm's routing app, a product owner on a train answers the plan's open question on her phone, and the work goes on.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:README.md:112-116
- [2] code: garura:core/components/commands/_shared/stop_page.py:8-45
- [3] code: garura:core/components/commands/_shared/approvals.py:1-10
- [4] code: garura:core/components/commands/_shared/run_check.py:513-525
