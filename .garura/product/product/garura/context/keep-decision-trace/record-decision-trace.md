# Feature: Record a decision with its trace

Serves: bi-31   ·   Stage: confirmed - 2026-12-21

## Intent
A decision is kept with each step that led to it and the exact lines behind each, only while every line still says what the agent read.

## Context
- Who: a command's script, for an agent of its run; a person at a terminal [1] [2].
- Depends on: A6.
- Read first: bi-31; the capability's rules.
- Out of scope: which decisions a run records (fn-record-run-decisions); the approval behind one (fn-name-approval-behind-decision).

## Expectation
- What the person sees and enters: the issue, question, answer, who decided, the command, and one or more steps, each with what was looked for, what was found, and its source [3].
- When it is refused:
  - Record a decision > a source is gone
  - Record a decision > its lines are gone
  - Record a decision > a source changed
  - Record a decision > outside its issue
  - Record a decision > a line not whole
- What the product keeps: a decision record [4].
- What it sends: the record's id and where it is kept [4].
- Rules:
  - Every source is read first; one bad step keeps nothing [5].
  - The id is the day and a number counted across every issue, so no two decisions share one [6].
- Acceptance criteria:
  - Given a step whose lines still match, when recorded, then the record is kept and listed [4] (proven by [7])
  - Given two steps, when recorded, then each keeps what was looked for and found, its exact text, its version and up to three lines around it [4] (proven by [8])
  - Given a step whose text changed, when recorded, then it is refused as changed [5] (proven by [9])
  - Must never: a decision is kept when one of its sources is gone [5] (proven by [9])
  - Must never: a step rests on a waiting draft or another decision [10] (proven by [11])
- Example: an agent of issue 7 decides "a reset link lasts one hour" from line 5 of the sign-in page; the record keeps that line, lines 2 to 5 around it, and the page's version.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/handoff.py:1603-1604
- [2] code: garura:core/tools/context/context.py:15
- [3] code: garura:core/tools/context/contract/v5.json:357-400
- [4] code: garura:core/tools/context/citations.py:162-187
- [5] code: garura:core/tools/context/citations.py:153-161
- [6] code: garura:core/tools/context/citations.py:99-109
- [7] test: garura:core/tools/context/test_context.py:823-827
- [8] test: garura:core/tools/context/test_context.py:856-868
- [9] test: garura:core/tools/context/test_context.py:829-837
- [10] code: garura:core/tools/context/context.py:336-348
- [11] test: garura:core/tools/context/test_context.py:1006-1012
