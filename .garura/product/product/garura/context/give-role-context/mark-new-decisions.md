# Feature: Mark what the project has not decided

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
What a role is given never decides for the project: a section that takes on something not chosen is marked as a new decision, and a choice comes back as its options, for a person to settle.

## Context
- Who: an agent at work, naming its role; a person settles what is marked (A5) [1].
- Depends on: A5.
- Read first: the capability's rules; fn-ask-for-role-context.
- Out of scope: asking the person [1].

## Expectation
- What the person sees and enters: a question that asks what to choose, for options to come back [2].
- When it is refused:
  - Ask for what the role needs > the finder could not run
- What the product keeps: each mark, in what a role was given [3].
- What it sends: each section's mark and the decision it follows from; each choice with its options, each saying when it fits; each conflict with its sides [3].
- Rules:
  - A section follows only from a decision the project accepted: an accepted record, or an answer approved for the project or this issue [3] [4].
  - Two pages that are two ways to do the same both come back as a conflict, each section holding only if its way is chosen [2].
  - The finder never chooses; what an accepted decision fixed is no choice any more [2] (proven by [5]).
- Acceptance criteria:
  - Given a question of what to choose and no decision, when a role asks, then the options come back as one open choice, marked new [3] (proven by [6])
  - Given the record of that choice only proposed, when a role asks, then nothing follows from it; once accepted, its sections do [3] (proven by [7])
  - Given one of two ways to do the same, when a role asks, then both come back as a conflict [2] (proven by [8])
  - Must never: a section follows from a decision the project did not accept [3] (proven by [9])
  - Must never: the finder picks one option for the role [2] (proven by [6])
- Example: The tech lead of issue 18 asks which back end to use; two options come back as one open choice, for the person.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/asking.py:22-25
- [2] code: garura:core/tools/context/local_finder.py:21-25
- [3] code: garura:core/tools/context/asking.py:125-143
- [4] code: garura:core/tools/context/asking.py:102-105
- [5] test: garura:core/tools/context/test_finder.py:448-454
- [6] test: garura:core/tools/context/test_finder.py:316-323
- [7] test: garura:core/tools/context/test_finder.py:361-371
- [8] test: garura:core/tools/context/test_finder.py:260-266
- [9] test: garura:core/tools/context/test_finder.py:373-378
