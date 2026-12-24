# Feature: Name the next command from the fixed table

Serves: bi-25   ·   Stage: proposed

## Intent
The view names the one command to type next and why, from the first row of one fixed table that holds.

## Context
- Who: the product, for the person who typed /view-work [1].
- Depends on: A63.
- Read first: the capability's rules.
- Out of scope: running it; choosing the next issue (R37).

## Expectation
- What the person sees and enters: "Next: /build-work #42, because tasks in the task list are still open.", or "Next: nothing, because ..." [2].
- When it is refused: nothing is refused.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - Rows, top first: no plan, /shape-work; open tasks, /build-work; no pull request, closed unmerged, no verdict for the latest commit, or findings fixed since, /merge-work; changes requested, /fix-work --finding with the ids left, or accept them, or /build-work for a task never built; all must-fix accepted, or approved, /merge-work; merged, no QA verdict, /validate-work; QA ran no check, /learn-work; QA not a pass, /fix-work, suspected defect D17; validated, /learn-work; learned, nothing [3] [4] [5] (proven by [6] [7]).
  - A committed fix with no plan skips the first row, so it is reviewed first (A63).
  - Learned means a learn-work run record, or a yes given at /learn-work [8] (proven by [9]).
  - The reply adds one line, the command and why as the table gave it; asked why, it quotes the row [10] [11].
- Acceptance criteria:
  - Given an open task and an approved pull request, when viewed, then /build-work [3] (proven by [12])
  - Given two must-fix findings and a commit naming F1, when viewed, then /fix-work --finding F2 [3] (proven by [7])
  - Given a merged change with no QA verdict, when viewed, then /validate-work [3] (proven by [6])
  - Given a committed fix with no plan or verdict, when viewed, then /merge-work, which reviews it (A63)
  - Must never: a command other than the first row that holds is named [5] (proven by [6])
  - Must never: the reply rewords the table's reason [10] (not proven by a test)
- Example: #42 has every task ticked and #9 has no verdict; the view names /merge-work.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/view-work/SKILL.md:46
- [2] code: garura:core/components/commands/view-work/scripts/view.py:437-440
- [3] code: garura:core/components/commands/view-work/scripts/view.py:71-110
- [4] document: garura:core/components/commands/view-work/reference/ice.md:12-16
- [5] code: garura:core/components/commands/view-work/SKILL.md:46-49
- [6] test: garura:core/components/commands/view-work/scripts/test_view.py:171-195
- [7] test: garura:core/components/commands/view-work/scripts/test_view.py:266-284
- [8] code: garura:core/components/commands/view-work/scripts/view.py:348-352
- [9] test: garura:core/components/commands/view-work/scripts/test_view.py:370-388
- [10] code: garura:core/components/commands/view-work/SKILL.md:49-51
- [11] code: garura:core/components/commands/view-work/SKILL.md:64-65
- [12] test: garura:core/components/commands/view-work/scripts/test_view.py:193-195
