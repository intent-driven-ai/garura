# Feature: Commit the test and the fix together

Serves: bi-14   ·   Stage: confirmed - 2026-12-21

## Intent
One commit holds the defect's test and its fix, names the issue and ticks the issue's task, so the fix and its proof land and are taken back together.

## Context
- Who: the product, when every check passed [1].
- Depends on: none.
- Read first: Fix the cause inside the named scope.
- Out of scope: pushing, review and merge.

## Expectation
- What the person sees and enters: what was wrong, how the test proves it, what changed, and that /merge-work comes next [2].
- When it is refused:
  - Commit the fix > a secret
  - Commit the fix > two commits
  - Commit the fix > no test
- What the product keeps: the commit of the fix; the tick of each open task whose title names the issue [1] [3].
- What it sends: nothing.
- Rules:
  - The subject is "fix(<area>): <what now works>"; the body opens with the cause in one sentence and says the test failed before the fix and passes after; then "Issue: #<n>", with no trailer [1] [3] (proven by [4]).
  - A file that looks like a secret stops the commit and is never printed [3] (proven by [5]).
  - The check wants one commit since the start, a fix naming the issue, at least one test and one scope file, and none left out [3] (proven by [6] [7]).
  - A note that names the issue is never ticked [3] (proven by [8]).
- Acceptance criteria:
  - Given the test and the fix in one commit, when checked, then it passes [3] (proven by [6])
  - Given the fix alone, when checked, then it is refused [3] (proven by [7])
  - Given the task "Fix the double discount (#12)", when the fix of #12 commits, then that task is ticked [3] (proven by [8])
  - Must never: the test and the fix go in two commits [3] (proven by [7])
  - Must never: a file that looks like a secret is committed [3] (proven by [5])
- Example: "fix(checkout): take each code off once" holds the twice test and the discounts file, and ends "Issue: #12".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/fix-work/SKILL.md:115-123
- [2] code: garura:core/components/commands/fix-work/SKILL.md:144
- [3] code: garura:core/components/commands/fix-work/scripts/fix_run.py:23-35
- [4] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:559-577
- [5] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:578-584
- [6] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:538-547
- [7] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:585-596
- [8] test: garura:core/components/commands/fix-work/scripts/test_fix_work.py:527-537
