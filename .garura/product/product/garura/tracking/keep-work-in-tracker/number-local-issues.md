# Feature: Number local issues and pull requests

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
With no tracker, a new issue takes the next number after the highest issue folder, and an issue's first pull request shares its number, as on a host, so no two runs take the same number.

## Context
- Who: the product, for a developer's command in a local project (A10) [1].
- Depends on: A10.
- Read first: bi-35; fn-open-issue-with-kind; fn-open-branch-pull-request.
- Out of scope: which issue a branch belongs to (fn-find-issue-folder).

## Expectation
- What the person sees and enters: nothing; the number comes back [1].
- When it is refused: never.
- What the product keeps: one numbered folder for each issue, made when its number is taken [2].
- What it sends: nothing.
- Rules:
  - The next number follows the highest numbered folder, whatever it holds; a folder whose name is not a number is not counted [2].
  - When another run took that number first, the next one is taken [2].
  - The first pull request of issue 12 is number 12; a second, opened after the first merged or closed, takes the next free number, which no issue then holds [1] [3].
- Acceptance criteria:
  - Given issue folder 41 and the folder of work with no issue, when an issue is opened, then it is 42 [2] (proven by [4])
  - Given issue 1 whose pull request merged, when a second is opened from fix/1-again, then it is 2, and there is no issue 2 [3] (proven by [5])
  - Given a second working copy, when it opens an issue, then it takes the next number of the main folder [2] (proven by [6])
  - Must never: two issues share a number [2] (not proven by a test)
  - Must never: a pull request takes a number whose folder already holds one [3] (proven by [5])
- Example: the clinic has issues 1 to 41; /fix-work files the next defect as 42.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/local_tracker.py:15-17
- [2] code: garura:core/components/commands/_shared/local_tracker.py:130-148
- [3] code: garura:core/components/commands/_shared/local_tracker.py:327-330
- [4] test: garura:core/components/commands/_shared/test_tracker.py:545-548
- [5] test: garura:core/components/commands/_shared/test_tracker.py:673-680
- [6] test: garura:core/components/commands/_shared/test_tracker.py:597-605
