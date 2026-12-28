# Feature: Put the work on its own branch

Serves: bi-41   ·   Stage: proposed

## Intent
Where home and code are one folder, the issue's work sits on one branch named after it, cut from a fresh default branch, so plan and code land together.

## Context
- Who: the product, on its own, after the issue is found [1].
- Depends on: A47.
- Read first: the capability's rules.
- Out of scope: pushing the branch, which a later command does.

## Expectation
- What the person sees and enters: nothing; without a remote, one line saying the pull was skipped [1].
- When it is refused:
  - Put the work on its branch > a name outside the rules
  - Put the work on its branch > git refuses
- What the product keeps: the branch, named feature/<the issue's number>-<the title in lower case, joined by hyphens, at most 40 characters> [2] [3].
- What it sends: nothing.
- Rules:
  - On the issue's branch already, it stays; a branch of that name here or on the remote is switched to; else the default branch is pulled and the branch cut from it [3].
  - With code repositories set, none of this runs: the home stays on the branch it is on (A47), and a repository's is cut when its first task begins [8].
  - It never force-pushes, deletes or moves a branch, and never stashes [3].
- Acceptance criteria:
  - Given no branch for the issue, when the work is put on its branch, then it is cut from the default branch [3] (proven by [4])
  - Given the branch exists, when the work is put on it again, then it is switched to, not cut [3] (proven by [4])
  - Given a repository with no remote, when the branch is cut, then the pull is skipped [3] (proven by [5])
  - Given code repositories set, when the plan is made, then none is cut, there or in the home [8] (A47) (not proven by a test)
  - Must never: a branch is cut with a name outside the rules [3] (proven by [6])
  - Must never: the branch is cut by an agent rather than the script [1] (proven by [7])
- Example: issue #12 "Patients book their own visits" gets feature/12-patients-book-their-own-visits, cut from a freshly pulled main.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/shape-work/SKILL.md:46-51
- [2] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:89-97
- [3] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:124-139
- [4] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:298-304
- [5] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:310-311
- [6] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:306-308
- [7] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:702-709
- [8] person: statement-2026-12-25.md:9
