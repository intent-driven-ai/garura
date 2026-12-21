# Feature: Keep the local tracker's files out of git

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
With no tracker, the files of the issues, their comments and the pull requests stay out of every commit and are the same on every branch, so a comment on a pull request never changes the work it reviews.

## Context
- Who: the product, at its first local write, for a developer working with no tracker (A10) [1].
- Depends on: A10; Q26.
- Read first: bi-35; fn-choose-where-work-is-kept.
- Out of scope: the run records and the plan in the same issue folder, which are committed (C4, C19).

## Expectation
- What the person sees and enters: nothing.
- When it is refused: never.
- What the product keeps: three lines, under one line that names them, in the repository's own ignore list, which is not shared with a clone: the issue file, the comments file and the pull request file of any issue [2].
- What it sends: nothing.
- Rules:
  - Each line is added once; lines a person wrote stay [2].
  - A folder linked to the repository as a second working copy reads and writes the tracker's files of the main folder [3].
  - Only these three files are left out; a run record in the same issue's folder still shows as a change [4].
  - Suspected defect D30: the three files never reach a commit; the person decided they must be committed, or no one else finds them (Q25) [1] [7] [8].
- Acceptance criteria:
  - Given a local pull request, comments on it and on its issue and a second issue, when git is asked what changed, then nothing has [2] (proven by [4])
  - Given a run record written into the issue's evidence, when git is asked what changed, then the record shows [4] (proven by [4])
  - Given a second working copy, when it opens an issue, then the main folder reads it, numbered after the main folder's [3] (proven by [5])
  - Must never: the ignore list gets a line twice [2] (proven by [4])
  - Must never: a comment on a local pull request makes a commit on its branch [1] (proven by [6])
- Example: a developer comments on local pull request 1 from a second working copy; the branch under review has no new change.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/local_tracker.py:19-22
- [2] code: garura:core/components/commands/_shared/local_tracker.py:150-167
- [3] code: garura:core/components/commands/_shared/local_tracker.py:110-120
- [4] test: garura:core/components/commands/_shared/test_tracker.py:586-595
- [5] test: garura:core/components/commands/_shared/test_tracker.py:597-605
- [6] test: garura:core/components/commands/_shared/test_local_flow.py:93-97
- [7] person: statement-2026-12-21-c21.md:2
- [8] document: garura:README.md:128-133
