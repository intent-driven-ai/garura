# Feature: Show what each run used and cost

Serves: bi-51   ·   Stage: confirmed - 2026-12-28

## Intent
Each run keeps, from the session's record, the tokens, time and estimated cost of the command and of each start of an agent, and shows them at its close, so a person can see which jobs cost most and which make an agent compact [1] [2].

## Context
- Who: the product, when the person answers the stop and when the run is checked (A8) [2]; a person who compares runs reads it.
- Depends on: A8.
- Read first: bi-51; the capability's rules.
- Out of scope: which model a job runs on (C20); which practice a role used; the effort of a step (R60).

## Expectation
- What the person sees and enters:
  - One line at the close: starts, how many by waking, tokens, about how many US dollars and seconds [3].
- When it is refused:
  - Keep what a run used > the record cannot be read
- What the product keeps:
  - What a run used, and for the project the counts and averages of each agent and command [2] [4].
- What it sends: nothing.
- Rules:

  **What is counted, and what it is for**
  - Cost is an estimate at list prices, never a bill [2] [5].
  - Only the sessions that did the run count [6].
  - An agent woken for its next brief counts as a start of its own, marked woken [7].
  - Nothing decides by these numbers [2].
- Acceptance criteria:

  **What is counted, and what it is for**
  - Given one start of an agent, when the run is checked, then its tokens, cost and time are kept [4] (proven by [8])
  - Given a run with starts of agents, when it is kept, then one file holds each start and the command itself [4] (proven by [9])
  - Given a session that did not do the run, when it is kept, then it is not counted [6] (proven by [10])
  - Must never: a run fails because its numbers cannot be read [3] (not proven by a test)
  - Must never: what was copied in from the session that started an agent counts as its work [11] (proven by [12])
- Example: /design-tech at standard closes with "3 starts of an agent, 0 of them by waking it; about 5.39 US dollars and 1062 seconds".

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-19-to-26.md:5
- [2] code: garura:core/components/commands/_shared/usage.py:1-27
- [3] code: garura:core/components/commands/_shared/usage.py:173-199
- [4] code: garura:core/components/commands/_shared/usage.py:205-229
- [5] code: garura:core/components/commands/_shared/prices.yaml:1-2
- [6] code: garura:core/components/commands/_shared/usage.py:127-144
- [7] code: garura:core/components/commands/_shared/usage.py:156-164
- [8] test: garura:core/components/commands/_shared/test_handoff.py:1021-1030
- [9] test: garura:core/components/commands/_shared/test_handoff.py:1031-1046
- [10] test: garura:core/components/commands/_shared/test_handoff.py:1047-1059
- [11] code: garura:core/components/commands/_shared/usage.py:69-70
- [12] test: garura:core/components/commands/_shared/test_handoff.py:1060-1078
