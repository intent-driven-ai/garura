# Feature: Name the person's approval a decision rests on

Serves: bi-31   ·   Stage: confirmed - 2026-12-21

## Intent
A decision that rests on an answer a person approved names that approval, even when the agent did not, so the link from the decision to the person's yes is never lost.

## Context
- Who: a command's script, for an agent of its run; a person at a terminal [1].
- Depends on: A6.
- Read first: bi-31; the capability's rules; fn-write-approved-update (C15).
- Out of scope: approving or writing the update (C15).

## Expectation
- What the person sees and enters: the decision as in fn-record-decision-trace, and, when the agent names it, the context update the answer came from [2].
- When it is refused:
  - Record a decision > no such update
  - Record a decision > the update not written
  - Record a decision > its file named by no step
- What the product keeps: the decision record, with the context update it rests on, or none [3].
- What it sends: the record's id [3].
- Rules:
  - An update the agent names must be written, and its written file must be the source of one of the steps [2].
  - When the agent names none and a step's source is the written file of an update of the same issue, the record names the first such update by id [4].
  - Only the issue's own updates are looked at, and one that cannot be read never stops the decision being kept [4] [5].
- Acceptance criteria:
  - Given an update still waiting, when a decision names it, then it is refused as not approved [2] (proven by [5])
  - Given a written update whose file no step names, when a decision names it, then it is refused [2] (proven by [5])
  - Given a step on a written update's file and no update named, when recorded, then the record names that update [4] (proven by [5])
  - Must never: a decision of issue 8 is linked to an update of issue 7 [4] (proven by [5])
  - Must never: an unreadable update stops a decision being kept [4] (proven by [5])
- Example: the product owner approved "thirty minutes" in issue 7; an agent decides from that answer's file without naming it, and the record names the update anyway.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/citations.py:128-132
- [2] code: garura:core/tools/context/citations.py:166-176
- [3] code: garura:core/tools/context/citations.py:177-182
- [4] code: garura:core/tools/context/citations.py:133-147
- [5] test: garura:core/tools/context/test_context.py:879-905
