# Feature: Decide a context update once

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
A person's approval or refusal of a waiting context update is recorded once, with who, their words, when and where, and deciding writes nothing.

## Context
- Who: a command that asked the person, such as /learn-work for its lessons; the person is named [1] [2].
- Depends on: A6.
- Read first: bi-30; the capability's rules.
- Out of scope: answers from outside (fn-decide-outside-answer); writing (fn-write-approved-update).

## Expectation
- What the person sees and enters: the update's id, approve or reject, who, their words, and where: a session or a review tool [3].
- When it is refused:
  - Decide a context update > no such update
  - Decide a context update > decided already
- What the product keeps: on the context update, its state, who, their words, when and where [3].
- What it sends: the context update, approved or rejected [3].
- Rules:
  - Only a waiting update is decided [3].
  - A person decides by typing in a session; a review tool is accepted as the place, and none is built yet (fn-decide-in-review-tool, R53) [3] [4].
  - An approved update is written only by its own step [5].
- Acceptance criteria:
  - Given a waiting update, when approved in a session, then it is approved, decided in a session [3] (proven by [4])
  - Given a place other than a session or a review tool, when decided, then it is refused [3] (proven by [4])
  - Given an approved update, when decided again, then it is refused as decided already [3] (proven by [6])
  - Must never: deciding writes the draft [5] (proven by [7])
  - Must never: an update is decided twice [3] (proven by [6])
- Example: The tech lead types "yes" to two lessons of issue 31; both updates are approved in a session, and nothing is written yet.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/scripts/lessons.py:264
- [2] code: garura:core/tools/context/context.py:589-590
- [3] code: garura:core/tools/context/updates.py:141-151
- [4] test: garura:core/tools/context/test_context.py:672-680
- [5] code: garura:core/tools/context/updates.py:153-160
- [6] test: garura:core/tools/context/test_context.py:714-719
- [7] test: garura:core/tools/context/test_context.py:710-712
