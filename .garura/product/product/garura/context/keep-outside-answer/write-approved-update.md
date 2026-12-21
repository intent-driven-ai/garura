# Feature: Write an approved update to its place

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
An update a person approved is written once to the place it names, and never over a page that changed since it was raised.

## Context
- Who: a command's script after the person's approval, such as /learn-work's, or the tool on an approved answer from outside [1] [2].
- Depends on: A6.
- Read first: bi-30; the capability's rules.
- Out of scope: deciding (fn-decide-context-update); what a lookup finds (C14).

## Expectation
- What the person sees and enters: the update's id [3].
- When it is refused:
  - Write an approved update > written already
  - Write an approved update > not approved
  - Write an approved update > its place changed
- What the product keeps: the draft at its place; the update's state "applied" [3].
- What it sends: the update, and the tier, place and fingerprint written [3].
- Rules:
  - A waiting or rejected update writes nothing [3].
  - A changed place is not written over; the update is raised again from the current text [3].
  - Written to short-term context it is found in its issue only; to the project's context, by later issues too [4] [5].
  - The update itself stays in the issue's short-term context [6].
- Acceptance criteria:
  - Given an approved update for issue 7, when written, then issue 7's search finds it and issue 8's does not [4] (proven by [7])
  - Given an approved lesson to the project, when written, then a later issue finds it [5] (proven by [6])
  - Given a page changed since it was raised, when written, then it is refused [3] (proven by [8])
  - Must never: a waiting or rejected update is written [3] (proven by [9])
  - Must never: an update is written twice [3] (proven by [10])
- Example: The tech lead approved "compare dates as dates"; /learn-work writes it to the project's technology shelf, and issue 32's builder finds it.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/updates.py:5-8
- [2] code: garura:core/tools/context/learning.py:90-91
- [3] code: garura:core/tools/context/updates.py:153-173
- [4] code: garura:core/tools/context/library.py:323-328
- [5] code: garura:core/tools/context/updates.py:79-82
- [6] test: garura:core/tools/context/test_context.py:776-788
- [7] test: garura:core/tools/context/test_context.py:682-694
- [8] test: garura:core/tools/context/test_context.py:721-725
- [9] test: garura:core/tools/context/test_context.py:704-712
- [10] test: garura:core/tools/context/test_context.py:714-719
