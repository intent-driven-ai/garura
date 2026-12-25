# Feature: Doubt the approach to a risky fix before its test

Serves: bi-13   ·   Stage: proposed

## Intent
Before any test of a risky fix, the analyst writes the approach, fresh eyes doubt it and the person says yes, asked again only when it no longer counts.

## Context
- Who: the analyst; a fresh-eyes reviewer; the person [1].
- Depends on: A74, A75, Q52.
- Read first: DATA.md, The approach to risky work: when a yes counts.
- Out of scope: a plan's risky task.

## Expectation
- What the person sees and enters: one page: cause, scope, approach, findings or that nobody looked; after a change, the old yes's date and what differs [8]; an explicit yes [1].
- When it is refused:
  - Check the fix > no yes
  - Check the fix > changed since the yes
- What the product keeps: the risky words, the approach to risky work [2].
- What it sends: nothing.
- Rules:
  - Risky words: from the report, builder's part, scope's files [2] (proven by [4]).
  - The doubt-check setting decides the looks [7]; off, only the fix's own stop asks [1] (Q52).
  - With it on, the page is the only stop, also with that stop off [1] (proven by [6]).
- Acceptance criteria:
  - Given a report of a refund, when the analysis is checked, then it is risky [2] (proven by [4])
  - Given the check on, no yes, no reason the words mean no risk, when the fix is checked, then it is refused [3] (proven by [4])
  - Given deep, when doubted, then two new reviewers look [7] (proven by [6])
  - Given a yes that still counts, when a later run starts, then it says "You approved this on <date>" and writes the test [8]
  - Given the check off, when a risky fix is checked, then a yes given is recorded [8]; with none it passes [3]
  - Must never: the yes is recorded before the doubt [1] (proven by [6])
  - Must never: the second reviewer hears what the first found [7] (proven by [9])
  - Must never: a yes to another risk, or from another computer, counts [8]
  - Must never: a changed approach goes on or ends on the old yes, check on or off [8]
- Example: deleting duplicate refunds, approved once, is not asked again.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/fix-work/SKILL.md:69-75
- [2] code: garura:core/components/commands/fix-work/scripts/check_analysis.py:11-14
- [3] code: garura:core/components/commands/fix-work/scripts/check_scope.py:28-29
- [4] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:291-311
- [6] test: garura:core/components/commands/fix-work/scripts/test_run_manifest.py:159-181
- [7] code: garura:core/components/commands/_shared/doubt.py:9-21
- [8] person: statement-2026-12-25-approved-risk.md:6-23
- [9] test: garura:core/components/commands/_shared/test_doubt.py:117-188
