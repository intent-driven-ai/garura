# Feature: Open the work's one pull request

Serves: bi-16   ·   Stage: confirmed - 2026-12-21

## Intent
The branch is pushed and one pull request, built from the plan, closes the issue.

## Context
- Who: the product, after the check before review passes [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the verdict; merging; an issue in several repositories (fn-close-issue-when-all-landed).

## Expectation
- What the person sees and enters: the pull request's address; its title is the plan's title with the issue's number [1] [2].
- When it is refused:
  - Build the body > no title
  - Build the body > another issue
  - Open the pull request > push refused
  - Open the pull request > off target
- What the product keeps: the pull request: its number, address, base, whether the host's base is the one asked for, and whether it was opened or updated [3].
- What it sends: the body: what this delivers, the tasks with those left out of the part marked, the criteria covered by each task, the self-review, and "Closes #<n>" [2] (proven by [4] [5]).
- Rules:
  - The self-review is a checklist a script writes of the change (scope, size, stray debug lines, tests, commit subjects, secrets); it never decides the verdict, and no reviewer sees it [6] (proven by [7]).
  - An open pull request of the branch gets the new body: edited on GitHub, a note on GitLab [3] (proven by [8]).
  - With no git remote the push is skipped, said in one line, and the pull request is a file in the project [3] [9] (proven by [10]).
- Acceptance criteria:
  - Given no open pull request, when it opens, then one is opened against the base [3] (proven by [11])
  - Given a plan, when the body is built, then it holds the delivery, the tasks, the criteria and "Closes #<n>" [2] (proven by [4])
  - Must never: a second pull request is opened for the branch [3] (proven by [12])
  - Must never: a failed push opens a pull request [3] (proven by [13])
- Example: the plan "Refund a paid order" of #42 opens "Refund a paid order (#42)".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/review-work/SKILL.md:48-54
- [2] code: garura:core/components/commands/review-work/scripts/pr_body.py:8-24
- [3] code: garura:core/components/skills/open-pr/scripts/open_pr.py:8-23
- [4] test: garura:core/components/commands/review-work/scripts/test_pr_body.py:50-63
- [5] test: garura:core/components/commands/review-work/scripts/test_pr_body.py:71-76
- [6] code: garura:core/components/commands/review-work/scripts/self_review.py:7-25
- [7] test: garura:core/components/commands/review-work/scripts/test_self_review.py:82-91
- [8] test: garura:core/components/skills/open-pr/scripts/test_open_pr.py:57-74
- [9] document: garura:core/components/commands/review-work/reference/ice.md:52
- [10] test: garura:core/components/skills/open-pr/scripts/test_open_pr.py:111-135
- [11] test: garura:core/components/skills/open-pr/scripts/test_open_pr.py:47-56
- [12] test: garura:core/components/skills/open-pr/scripts/test_open_pr.py:91-96
- [13] test: garura:core/components/skills/open-pr/scripts/test_open_pr.py:75-80
