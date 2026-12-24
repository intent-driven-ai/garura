# Feature: Check the lessons by script

Serves: bi-23   ·   Stage: confirmed - 2026-12-21

## Intent
A script checks every lesson against the evidence and its place's shape, and names every problem at once.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: Draft each lesson as a rule with its evidence.
- Out of scope: judging whether a lesson is worth keeping, which is the person's.

## Expectation
- What the person sees and enters: what still fails, when the run stops [1].
- When it is refused:
  - Check the lessons > no evidence
  - Check the lessons > unknown evidence
  - Check the lessons > not a rule
  - Check the lessons > shared context
  - Check the lessons > an email
  - Check the lessons > still failing
- What the product keeps: the check's answer, beside the lessons [2].
- What it sends: nothing.
- Rules:
  - It also refuses an issue not collected, a rule written twice, a draft that is no shelf entry, a superseded page outside the project's context, a record brief with a part missing, and a changelog line not one line in a known part [3] (proven by [4] [5] [6]).
  - Every problem goes to one new lessons analyst, once in a run; when it still fails, the run stops [1] [7] (proven by [8]).
- Acceptance criteria:
  - Given a lesson with no rule shape, one with no evidence and one citing an unknown fact, when checked, then all three are named at once [3] (proven by [9])
  - Given a lesson whose shelf is Phoenix context or Garura's own, when checked, then it is refused [3] (proven by [10])
  - Given a check that fails twice, when the second lessons analyst hands in, then the run stops and shows what fails [1] (proven by [8])
  - Must never: a lesson with a problem reaches the page [7] [1] (proven by [8])
  - Must never: a third lessons analyst starts in one run [1] (proven by [8])
- Example: L3 cites E40 of 31 facts; the check names it, and the second analyst drops L3.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:45-48
- [2] code: garura:core/components/commands/learn-work/scripts/lessons.py:521-531
- [3] code: garura:core/components/commands/learn-work/scripts/lessons.py:121-187
- [4] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:87-92
- [5] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:94-100
- [6] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:110-116
- [7] document: garura:core/components/commands/learn-work/reference/ice.md:51
- [8] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:165-172
- [9] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:76-85
- [10] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:102-108
