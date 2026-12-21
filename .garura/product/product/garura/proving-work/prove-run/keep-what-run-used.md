# Feature: Keep what each start of an agent used and cost

Serves: bi-33   ·   Stage: confirmed - 2026-12-21

## Intent
Each run keeps, from the session's record, the tokens, time and estimated cost of the command and of each start of an agent, so a person can see which jobs cost most and which make an agent compact.

## Context
- Who: the product, when the person answers the stop and when the run is checked (A8) [1].
- Depends on: A8.
- Read first: bi-33.
- Out of scope: which model a job runs on (C20); which practice a role used (C16); the effort of a step (R60).

## Expectation
- What the person sees and enters: one line at the close: starts, how many by waking, tokens, about how many US dollars and seconds [2].
- When it is refused:
  - Keep what a run used > the record cannot be read
- What the product keeps: what a run used, and for the project the counts and averages of each agent and command [1] [3].
- What it sends: nothing.
- Rules:
  - Cost is an estimate at list prices, never a bill [1] [4].
  - Only the sessions that did the run count [5].
  - An agent woken for its next brief counts as a start of its own, marked woken [6].
  - Nothing decides by these numbers [1].
- Acceptance criteria:
  - Given one start of an agent, when the run is checked, then its tokens, cost and time are kept [3] (proven by [7])
  - Given a run with starts of agents, when it is kept, then one file holds each start and the command itself [3] (proven by [8])
  - Given a session that did not do the run, when it is kept, then it is not counted [5] (proven by [9])
  - Must never: a run fails because its numbers cannot be read [2] (not proven by a test)
  - Must never: what was copied in from the session that started an agent counts as its work [10] (proven by [11])
- Example: /design-tech at standard closes with "3 starts of an agent, 0 of them by waking it; about 5.39 US dollars and 1062 seconds".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/usage.py:1-27
- [2] code: garura:core/components/commands/_shared/usage.py:173-199
- [3] code: garura:core/components/commands/_shared/usage.py:205-229
- [4] code: garura:core/components/commands/_shared/prices.yaml:1-2
- [5] code: garura:core/components/commands/_shared/usage.py:127-144
- [6] code: garura:core/components/commands/_shared/usage.py:156-164
- [7] test: garura:core/components/commands/_shared/test_handoff.py:861-870
- [8] test: garura:core/components/commands/_shared/test_handoff.py:871-886
- [9] test: garura:core/components/commands/_shared/test_handoff.py:887-899
- [10] code: garura:core/components/commands/_shared/usage.py:69-70
- [11] test: garura:core/components/commands/_shared/test_handoff.py:900-923
