# Feature: Decide each waiting context update in a review tool

Recommended: R53, from a document

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
A person decides each waiting context update in a review tool, one card per change, accepting it or leaving it for later, so no update is decided by anyone but a person [1].

## Context
- Who: a person who reviews the waiting context updates [1].
- Depends on: A6.
- Read first: bi-30; the capability's rules; fn-decide-context-update.
- Out of scope: the review of decision records; typing a decision in a session (fn-decide-context-update); writing an approved update (fn-write-approved-update) [1] [2].

## Expectation
- What the person sees and enters: one card for each waiting context update; on each, accept, or leave it for later [1].
- When it is refused:
  - Decide a context update > no such update
  - Decide a context update > decided already
- What the product keeps: on an accepted update, its state, who, when, and that it was decided in the review tool [1] [3].
- What it sends: nothing.
- Rules:
  - Every review of a waiting context update happens in the review tool, one card per change [1].
  - An update left for later stays waiting [1].
  - Until the review tool is there, a person decides by typing, as today [2].
  - Today no review tool is built; deciding accepts it only as the place a decision was made [3].
- Acceptance criteria:
  - Given two waiting context updates, when the person opens the review tool, then each shows as its own card [1]
  - Given a card, when the person accepts it, then its update is approved, decided in the review tool, and nothing is written yet [1] [3]
  - Given a card, when the person leaves it for later, then its update is still waiting [1]
  - Must never: an update is decided without a person's act on its card [1]
  - Must never: one card decides more than one update [1]
- Example: In a clinic's booking app, the product owner opens the review tool, accepts the card for issue 12's answer on how long a reset link lasts, and leaves the card on customer data for later; only the first is approved.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:docs/adr/036-approved-answer-lands-in-short-term-memory.md:78
- [2] document: garura:docs/adr/036-approved-answer-lands-in-short-term-memory.md:79
- [3] code: garura:core/tools/context/updates.py:141-151
