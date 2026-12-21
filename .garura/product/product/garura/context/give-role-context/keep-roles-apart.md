# Feature: Keep apart what roles must not share

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
A role is never given what another role was told, nor what a role kept apart from it found out, so the test writer and the builder, and the reviewers among each other, stay apart.

## Context
- Who: an agent at work, naming its role (A5) [1].
- Depends on: A5.
- Read first: the capability's rules.
- Out of scope: proving at the end of a run who opened what (C19).

## Expectation
- What the person sees and enters: nothing more than its request [1].
- When it is refused:
  - Ask for what the role needs > the finder could not run
- What the product keeps: nothing more than what a role was given [1].
- What it sends: of the issue, only its ticket, the questions put to a person with their answers, and each context update a person approved that was applied [2].
- Rules:
  - What one role was given is kept where no lookup and no finder reads it [1].
  - The issue is read from a list of what may be read, so the hidden eval, another issue, a waiting draft, a review's findings, a run's record and another agent's answer are out of reach, whatever they are called [2].
  - The test writer's approved answer never reaches the builder, nor the builder's the test writer, nor one reviewer's or auditor's another; a fresh-eyes reviewer sees only the ticket [3].
- Acceptance criteria:
  - Given what the test writer was given, when anyone looks it up, then nothing is found [1] (proven by [4])
  - Given an answer the test writer had approved, when the builder asks, then it is not given, while the tech lead is given it [3] (proven by [5])
  - Given a ticket and a question of the issue, when the fresh-eyes reviewer asks, then it sees the ticket and not the question [3] (proven by [6])
  - Must never: a role is given what another role was told [1] (proven by [4])
  - Must never: the code reviewer is given what the security auditor found out [3] (proven by [5])
- Example: On issue 22 the builder asks about refunds; the test writer's approved answer on refund amounts is not among its sections.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/asking.py:18-20
- [2] code: garura:core/tools/context/library.py:9-12
- [3] code: garura:core/tools/context/library.py:298-300
- [4] test: garura:core/tools/context/test_finder.py:545-548
- [5] test: garura:core/tools/context/test_learning.py:618-627
- [6] test: garura:core/tools/context/test_learning.py:629-635
