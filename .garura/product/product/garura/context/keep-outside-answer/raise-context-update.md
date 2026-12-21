# Feature: Raise a context update when no tier answers

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
What the context lacks is drafted as a context update that waits for a person, aimed at its own issue or a page of the project's context.

## Context
- Who: a command's script, such as /learn-work's, or the tool for an answer from outside [1] [2].
- Depends on: A6.
- Read first: bi-30; the capability's rules.
- Out of scope: what a lesson holds (C10).

## Expectation
- What the person sees and enters: the issue, what is missing, the target tier and place, the draft, its source (a person, the web, the model or the context), who asks, whether it blocks [3].
- When it is refused:
  - Raise a context update > outside its issue
  - Raise a context update > where updates are kept
  - Raise a context update > not a page a lookup reads
  - Raise a context update > research to the project
- What the product keeps: a context update, waiting, and the fingerprint its place has now [3].
- What it sends: the context update [3].
- Rules:
  - To short-term context it goes inside its own issue, never into the folder of updates [4].
  - To the project's context it is a page in the project's own context folder that a lookup reads, drawn from the context or said by a person [5].
  - Phoenix context is never a target [6].
- Acceptance criteria:
  - Given a draft for issue 7, when raised, then it waits and no search finds it [3] (proven by [7])
  - Given a target in issue 8, when issue 7 raises it, then it is refused [4] (proven by [8])
  - Given a lesson, when raised to the project, then it waits [5] (proven by [9])
  - Must never: an update targets Phoenix context or a place no lookup reads [5] [6] (proven by [10])
  - Must never: research a person has not seen is raised to the project [5] (proven by [11])
- Example: /learn-work raises the lesson "compare dates as dates" for the project; it waits for the tech lead.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/updates.py:5-8
- [2] code: garura:core/tools/context/learning.py:70-72
- [3] code: garura:core/tools/context/updates.py:112-136
- [4] code: garura:core/tools/context/updates.py:120-125
- [5] code: garura:core/tools/context/updates.py:84-96
- [6] code: garura:core/tools/context/updates.py:29
- [7] test: garura:core/tools/context/test_context.py:696-702
- [8] test: garura:core/tools/context/test_context.py:727-737
- [9] test: garura:core/tools/context/test_context.py:776-788
- [10] test: garura:core/tools/context/test_context.py:739-746
- [11] test: garura:core/tools/context/test_context.py:797-799
