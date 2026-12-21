# Feature: Set when an agent that stopped is woken again

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
A team sets one number of tokens under which an agent that stopped in the middle of its job to get an answer is woken again, and over which a new one goes on from its handoff.

## Context
- Who: a team lead, who edits the project's settings of Garura; no sign-in [1].
- Depends on: A9.
- Read first: bi-34.
- Out of scope: writing the handoff and going on from it (C19); an agent that finished its job, which always gets a new one [2] [5].

## Expectation
- What the person sees and enters: one number of tokens, or default, which keeps each agent's own [1].
- When it is refused: never.
- What the product keeps: the number, in the project's settings of Garura [1].
- What it sends: nothing.
- Rules:
  - Each agent's own file says it is woken always, never, or at a number of tokens [1] [3].
  - The project's number replaces only the number of the agents that say "at"; always and never stay; a value that is not a whole number above 0 keeps each agent's own [3].
  - An agent's own file that says nothing means it is never woken [3].
- Acceptance criteria:
  - Given no number set, when the tech lead stops in the middle of its job, then it is woken under 600000 tokens, its own number [3] (proven by [4])
  - Given the project's number 1000, when the tech lead's rule is read, then it is woken under 1000 tokens [3] (proven by [4])
  - Given the project's number 1000, when the fresh-eyes reviewer's rule is read, then it is never woken [3] (proven by [4])
  - Must never: an agent that says never is woken because of the project's number [3] (proven by [4])
  - Must never: an agent that handed in its finished job is woken [2] [5] (not proven by a test)
- Example: a team whose sessions grow slow on long contexts sets the number to 300000; a product manager that holds more than that hands over to a new one with its handoff.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/config.yaml:156-160
- [2] document: garura:README.md:87-90
- [3] code: garura:core/components/commands/_shared/handoff.py:475-489
- [4] test: garura:core/components/commands/_shared/test_handoff.py:556-561
- [5] code: garura:core/components/commands/_shared/handoff.py:508-509
