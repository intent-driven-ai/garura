# Feature: Keep an approved answer for the project

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
Whoever runs the context tool writes an approved answer into the project's context, so a later issue is given it with no research and no new yes; an answer nobody approved is never kept.

## Context
- Who: a person at a terminal, or a script, in the project [1].
- Depends on: A6.
- Read first: bi-30; Move an approved answer up to the project's context on a person's yes (C10, R33).
- Out of scope: lessons of merged work (C10); Phoenix context (C17).

## Expectation
- What the person sees and enters: the id of an approved answer [1].
- When it is refused:
  - Keep an answer for the project > not approved
  - Keep an answer for the project > no such update
- What the product keeps: an answer kept for the project, with who approved it, when and its source [2].
- What it sends: the answer and its place in the project's context [2].
- Rules:
  - Keeping asks no yes of its own: it rests on the answer's approval [2] [3].
  - No command keeps an answer; only someone who runs the tool does [1] [4].
  - Keeping it again writes the same page [5].
  - A later issue is given it as a decision of the project [6].
- Acceptance criteria:
  - Given an approved answer of issue 7, when kept, then issue 9 is given it from the project's context, with no new yes [2] [6] (proven by [5])
  - Given an answer kept once, when kept again, then the same place comes back [2] (proven by [5])
  - Given a person's correction, when kept, then it is in the project's context [2] (proven by [7])
  - Must never: a refused or waiting answer is kept [3] (proven by [8])
  - Must never: anything is written to Phoenix context [2] (not proven by a test)
- Example: The product owner approved issue 7's answer on customer data; a tech lead keeps it, and issue 9's builder is given it the next day.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/context.py:25-27
- [2] code: garura:core/tools/context/learning.py:124-129
- [3] code: garura:core/tools/context/learning.py:106-111
- [4] code: garura:core/components/commands/_shared/handoff.py:108
- [5] test: garura:core/tools/context/test_learning.py:353-362
- [6] code: garura:core/tools/context/library.py:359-362
- [7] test: garura:core/tools/context/test_learning.py:230-238
- [8] test: garura:core/tools/context/test_learning.py:321-329
