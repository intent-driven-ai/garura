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
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/_shared/handoff.py:1779-1780
- [2] code: garura:core/tools/context/context.py:15
- [3] code: garura:core/tools/context/contract/v5.json:357-400
- [4] code: garura:core/tools/context/citations.py:163-188
- [5] code: garura:core/tools/context/citations.py:154-162
- [6] code: garura:core/tools/context/citations.py:100-110
- [7] test: garura:core/tools/context/test_context.py:865-869
- [8] test: garura:core/tools/context/test_context.py:898-910
- [9] test: garura:core/tools/context/test_context.py:871-879
- [10] code: garura:core/tools/context/context.py:340-352
- [11] test: garura:core/tools/context/test_context.py:1048-1054
