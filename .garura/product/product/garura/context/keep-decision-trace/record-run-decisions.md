# Feature: Record a run's decisions at its end

Serves: bi-31   ·   Stage: confirmed - 2026-12-21

## Intent
When a run closes with the evidence setting at full, each decision its roles rested on context they were given is recorded with its trace, and what could not be is said.

## Context
- Who: the product, when a command closes its run [1] [2].
- Depends on: A6.
- Read first: bi-31; the capability's rules.
- Out of scope: whether the run is whole (C19); a decision on a line of a brief or a file, which the hand-in names and no trace keeps [3].

## Expectation
- What the person sees and enters: nothing; the close lists each decision recorded and, under "Not recorded", each one that was not [1].
- When it is refused:
  - Record a run's decisions > no issue
  - Record a run's decisions > its source changed
- What the product keeps: a decision record for each, whose one step is the section's words, the decision and the section's source [4].
- What it sends: nothing beyond the close [1].
- Rules:
  - A decision is recorded when it rests on a section the role was given, whose source still says it [3] [4].
  - A command that still has its list of pages records what a role wrote against a gathered page's lines [5].
  - Each decision is recorded once, however often the run closes [4].
- Acceptance criteria:
  - Given evidence full and a decision on a section, when the run closes, then it is recorded [4] (proven by [6])
  - Given a decision on a gathered page's lines, one past the end and one on a page not gathered, when the run closes, then one is recorded and two are named [5] (proven by [7])
  - Given a run with no issue, when it closes, then nothing is recorded and the close says once where the decisions stay [5] (proven by [8])
  - Must never: a decision is recorded on a section whose source changed [4] (not proven by a test)
  - Must never: one decision is recorded twice for a run [4] (not proven by a test)
- Example: at deep, /design-tech's tech lead decides "build on Java 21" from the project's record 003; the close lists it as recorded.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/handoff.py:1533-1535
- [2] code: garura:core/components/commands/_shared/run_check.py:1017
- [3] code: garura:core/components/commands/_shared/handoff.py:107
- [4] code: garura:core/components/commands/_shared/handoff.py:1588-1609
- [5] code: garura:core/components/commands/_shared/gather.py:444-490
- [6] test: garura:core/components/commands/_shared/test_handoff.py:846-852
- [7] test: garura:core/components/commands/_shared/test_gather.py:287-300
- [8] test: garura:core/components/commands/_shared/test_gather.py:227-233
