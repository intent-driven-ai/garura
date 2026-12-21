# Feature: Hand over what a person says is right

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
When a person answers otherwise than proposed, the command that heard them hands their words over, and they count at once in their project, with what they replace.

## Context
- Who: the command that asked the person, on the words typed at its page; the person is named as the command was told [1] [2].
- Depends on: A6.
- Read first: bi-30; the capability's rules.
- Out of scope: a rule drafted from it for Phoenix context (C17); the page itself (C18).

## Expectation
- What the person sees and enters: their own words at a command's page; the command adds who said them and what was proposed before [2].
- When it is refused:
  - Hand over an answer from outside > who said it, or what it replaces, wrongly given
- What the product keeps: an answer from outside from a person, approved at once, its page saying a person of this project said it and what it replaces [3] [4].
- What it sends: the answer, approved, with who and what it replaces [3].
- Rules:
  - A person's own words need no further yes in their project [1].
  - Only the command that heard the person hands their words over; the run's check names an agent that hands over its own words as a person's [1] [5].
  - What a person says about how the questions were asked is handed over the same way [6].
- Acceptance criteria:
  - Given a person who answers otherwise, when handed over, then it is approved at once, with who and what it replaces [3] (proven by [7])
  - Given that correction, when a role of the issue asks again, then it is given, saying a person of this project said it [4] (proven by [7])
  - Must never: a person's words are kept with no one named [8] (proven by [9])
  - Must never: a correction waits for a second yes in its own project [1] (proven by [7])
- Example: The product owner of issue 7 answers "say modular monolith or microservices, and how many deployables"; the tech lead is given it at once.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/learning.py:7-8
- [2] code: garura:core/components/commands/_shared/handoff.py:1319-1321
- [3] code: garura:core/tools/context/learning.py:73-74
- [4] code: garura:core/tools/context/learning.py:43-44
- [5] code: garura:core/components/commands/_shared/handoff.py:1515-1516
- [6] code: garura:core/components/commands/_shared/handoff.py:1348-1349
- [7] test: garura:core/tools/context/test_learning.py:230-238
- [8] code: garura:core/tools/context/learning.py:65-66
- [9] test: garura:core/tools/context/test_learning.py:240-243
