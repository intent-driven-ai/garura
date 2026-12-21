# Feature: Give each agent one brief that holds nothing it must never receive

Serves: bi-33, bi-10, bi-11   ·   Stage: confirmed - 2026-12-21

## Intent
Each agent starts from one brief a script wrote, which refuses anything that agent must never receive, so what it was given can be proved later.

## Context
- Who: the command, before it starts each agent [1].
- Depends on: none.
- Read first: bi-33.
- Out of scope: what the context tool gives a role (C14); which agents a depth starts (C20).

## Expectation
- What the person sees and enters: nothing; the agent is started with "Read <brief> and do what it says." alone [1].
- When it is refused:
  - Write an agent's brief > an input it never receives
  - Write an agent's brief > a folder holding one
  - Write an agent's brief > words naming one
  - Write an agent's brief > an input not there
- What the product keeps: an agent's brief and its label [2].
- What it sends: the sentence to start the agent with [1].
- Rules:
  - An agent never receives the hidden eval, the run records, the command's working files, the conversation or the author's words; a builder never the tests [3].
  - A builder's task reaches it with each test path replaced; a test writer is kept from code written since the tests were asked for [4].
  - A brief or label changed by hand is found by its fingerprint [2].
- Acceptance criteria:
  - Given a builder and a folder that holds a test, when its brief is asked for, then none is written [5] (proven by [6])
  - Given the hidden eval as an input, when any agent's brief is asked for, then it is refused [3] (proven by [7])
  - Given a brief edited after it was written, when it is read again, then that is named [2] (proven by [8])
  - Must never: a reviewer is given another reviewer's findings [3] (proven by [9])
  - Must never: words naming a forbidden path reach a brief [5] (proven by [10])
- Example: /build-work asks for the builder's brief with the folder tests/; nothing is written, and the reply names tests/test_book.py.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/agent_brief.py:11-14
- [2] code: garura:core/components/commands/_shared/agent_brief.py:39-43
- [3] code: garura:core/components/commands/_shared/agent_limits.yaml:23-57
- [4] code: garura:core/components/commands/_shared/agent_brief.py:20-29
- [5] code: garura:core/components/commands/_shared/agent_brief.py:344-363
- [6] test: garura:core/components/commands/_shared/test_agent_brief.py:84-90
- [7] test: garura:core/components/commands/_shared/test_agent_brief.py:74-83
- [8] test: garura:core/components/commands/_shared/test_agent_brief.py:187-208
- [9] test: garura:core/components/commands/_shared/test_agent_brief.py:150-160
- [10] test: garura:core/components/commands/_shared/test_agent_brief.py:161-166
