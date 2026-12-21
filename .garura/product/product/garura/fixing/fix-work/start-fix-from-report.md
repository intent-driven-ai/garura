# Feature: Start a fix from a reported defect

Serves: bi-14   ·   Stage: confirmed - 2026-12-21

## Intent
A defect in words, or its issue, starts a run on its own fix branch from a clean tree, with the issue read or filed as a Bug, so the fix is tracked apart from other work.

## Context
- Who: a developer or a tester types /fix-work [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: a finding of the open review [2] (proven by [3]).

## Expectation
- What the person sees and enters: the product, the depth, an issue number and the defect in words, each optional [4].
- When it is refused:
  - Fix a defect > no such issue
  - Fix a defect > branch taken
  - Fix a defect > uncommitted changes
- What the product keeps: the issue's text, or the typed words, word for word as the report; the start commit [5].
- What it sends: with no issue named, a new Bug issue saying what the person did, saw and expected [5] [6].
- Rules:
  - The issue is a number typed first, else the branch's number, else none [7] (proven by [8]); one typed after the product or the depth is not read: suspected defect D14 [4] [7].
  - The branch is fix/<n>-<slug>, from the title's first five words, never pushed; one that exists is never reused, reset or deleted [7] (proven by [9] [10]).
- Acceptance criteria:
  - Given "#12 the total is wrong", when the run starts, then it works on issue 12 [7] (proven by [8])
  - Given no issue and no numbered branch, when it starts, then one Bug issue is filed [5] (proven by [11])
  - Given issue 12, "Discount code taken off twice", when the branch is cut, then it is fix/12-discount-code-taken-off-twice [7] (proven by [9])
  - Must never: a branch that exists is reused [7] (proven by [10])
  - Must never: the run goes on while files outside the issue's folder hold uncommitted changes [5] (not proven by a test)
- Example: a tester types "/fix-work a code entered twice comes off twice"; issue 40 is filed and the work goes on fix/40-a-code-entered-twice-comes.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:core/components/commands/fix-work/reference/ice.md:30
- [2] code: garura:core/components/commands/fix-work/SKILL.md:37-41
- [3] test: garura:core/components/commands/fix-work/scripts/test_findings.py:128-131
- [4] code: garura:core/components/commands/fix-work/SKILL.md:6
- [5] code: garura:core/components/commands/fix-work/SKILL.md:43-52
- [6] code: garura:core/components/commands/fix-work/scripts/fix_run.py:83-85
- [7] code: garura:core/components/commands/fix-work/scripts/fix_run.py:61-100
- [8] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:481-487
- [9] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:504-508
- [10] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:548-558
- [11] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:495-503
