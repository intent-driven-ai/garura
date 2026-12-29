# Feature: Open the work's one pull request

Serves: bi-44   ·   Stage: confirmed - 2026-12-28

## Intent
Once the work is seen to be committed, finished and ahead of its base, the branch is pushed and one pull request, built from the plan, closes the issue [1].

## Context
- Who: a developer or a tech lead types /review-work on the issue's branch [2]; the product opens the pull request once the check passes [3].
- Depends on: A73.
- Read first: bi-44; the capability's rules.
- Out of scope: building an open task, which is /build-work; the verdict; merging; an issue in several repositories (fn-finish-issue-in-every-repository); the request of a fix that has no plan, which Review the work with agents who did not write it, and give one verdict by rule covers.

## Expectation
- What the person sees and enters:
  - The issue typed, else the number in the branch's name; "only 1,2" or their words name the part to review, else the whole task list [2] [4].
  - The pull request's address; its title is the plan's title with the issue's number [3] [5].
- When it is refused:
  - Review the work > no issue
  - Review the work > not clean
  - Review the work > open task
  - Review the work > unknown part
  - Review the work > no task
  - Review the work > nothing ahead
  - Review the work > on the base
  - Build the body > no title
  - Build the body > another issue
  - Open the pull request > push refused
  - Open the pull request > off target
- What the product keeps: the base, the merge base, the commit and the open tasks left out of the part [6]; the pull request: its number, address, base, whether the host's base is the one asked for, and whether it was opened or updated [7].
- What it sends: the body: what this delivers, the tasks with those left out of the part marked, the criteria covered by each task, the self-review, and "Closes #<n>" [5] (proven by [8] [9]).
- Rules:

  **Before anything is pushed**
  - The run's own status files of the issue are not uncommitted changes [6] (proven by [10]).
  - With code repositories set, only the tasks of the repository under review count (A73).
  - A line of the task list with no task number is a note; a task line written another way is refused [6] (proven by [11]).

  **The pull request**
  - The self-review is a checklist a script writes of the change (scope, size, stray debug lines, tests, commit subjects, secrets); it never decides the verdict, and no reviewer sees it [12] (proven by [13]).
  - An open pull request of the branch gets the new body: edited on GitHub, a note on GitLab [7] (proven by [14]).
  - With no git remote the push is skipped, said in one line, and the pull request is a file in the project [7] [15] (proven by [16]).
- Acceptance criteria:

  **Before anything is pushed**
  - Given a clean branch with every task ticked and commits ahead of its base, when checked, then it passes [6] (proven by [17])
  - Given a part named, when a task outside it is open, then it passes and lists that task as left out [6] (proven by [18])
  - Given an open task the person did not leave out, when checked, then it stops [6] (proven by [19])
  - Must never: a branch is pushed or a pull request opened while the tree is dirty [6] (proven by [20])
  - Must never: a branch with nothing ahead of its base goes up [6] (proven by [21])

  **The pull request**
  - Given no open pull request, when it opens, then one is opened against the base [7] (proven by [22])
  - Given a plan, when the body is built, then it holds the delivery, the tasks, the criteria and "Closes #<n>" [5] (proven by [8])
  - Must never: a second pull request is opened for the branch [7] (proven by [23])
  - Must never: a failed push opens a pull request [7] (proven by [24])
- Example: on feature/42-refunds task 3 is open, so nothing is pushed and task 3 is named. Once it is built, the plan "Refund a paid order" of #42 opens "Refund a paid order (#42)".

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:11
- [2] code: garura:core/components/commands/review-work/SKILL.md:20-24
- [3] code: garura:core/components/commands/review-work/SKILL.md:48-54
- [4] code: garura:core/components/commands/review-work/SKILL.md:32-38
- [5] code: garura:core/components/commands/review-work/scripts/pr_body.py:8-24
- [6] code: garura:core/components/commands/review-work/scripts/precheck.py:7-26
- [7] code: garura:core/components/skills/open-pr/scripts/open_pr.py:8-23
- [8] test: garura:core/components/commands/review-work/scripts/test_pr_body.py:56-69
- [9] test: garura:core/components/commands/review-work/scripts/test_pr_body.py:77-82
- [10] test: garura:core/components/commands/review-work/scripts/test_precheck.py:82-87
- [11] test: garura:core/components/commands/review-work/scripts/test_precheck.py:103-109
- [12] code: garura:core/components/commands/review-work/scripts/self_review.py:7-25
- [13] test: garura:core/components/commands/review-work/scripts/test_self_review.py:82-91
- [14] test: garura:core/components/skills/open-pr/scripts/test_open_pr.py:57-74
- [15] document: garura:core/components/commands/review-work/reference/ice.md:52
- [16] test: garura:core/components/skills/open-pr/scripts/test_open_pr.py:113-137
- [17] test: garura:core/components/commands/review-work/scripts/test_precheck.py:63-73
- [18] test: garura:core/components/commands/review-work/scripts/test_precheck.py:95-102
- [19] test: garura:core/components/commands/review-work/scripts/test_precheck.py:88-94
- [20] test: garura:core/components/commands/review-work/scripts/test_precheck.py:74-81
- [21] test: garura:core/components/commands/review-work/scripts/test_precheck.py:115-120
- [22] test: garura:core/components/skills/open-pr/scripts/test_open_pr.py:47-56
- [23] test: garura:core/components/skills/open-pr/scripts/test_open_pr.py:91-96
- [24] test: garura:core/components/skills/open-pr/scripts/test_open_pr.py:75-80
