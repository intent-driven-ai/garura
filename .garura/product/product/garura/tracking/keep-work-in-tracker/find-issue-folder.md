# Feature: Find the folder of the issue the work is on

Serves: bi-35   ·   Stage: confirmed - 2026-12-24

## Intent
Every command keeps an issue's plan, records and review in that issue's own folder: the issue typed, else the one the work is on, else one folder for work with no issue.

## Context
- Who: the product, for every command a developer types (A10) [1].
- Depends on: A10.
- Read first: bi-35; fn-rename-place-in-its-part; cap-work-outside-home.
- Out of scope: which product the work is on (C1); moving approvals once the work has a number (C18).

## Expectation
- What the person sees and enters: an issue's number, with or without its # sign, its key when the issues are in Jira [6], or none [1].
- When it is refused: never.
- What the product keeps: nothing; the folder is named [1].
- What it sends: nothing.
- Rules:
  - With home and code apart, the home's branch does not name the issue: it is the one typed, else the one the session works on [5]; not built yet [7].
  - With one folder for both, a branch names its issue as a kind, a slash, the number and a hyphen, such as feature/42-book-a-visit [2].
  - With no issue from any of these, the folder is _unfiled [1].
  - The issue's plan and task list sit in its specs folder [3].
- Acceptance criteria:
  - Given no number and a branch with none, when the folder is asked for, then it is the issues folder's _unfiled [1] (proven by [4])
  - Given one folder and branch feature/42-book-a-visit, when the folder is asked for, then it is issue 42's, and its plan is in its specs [2] (proven by [4])
  - Given "#7" typed on that branch, when the folder is asked for, then it is issue 7's [1] (proven by [4])
  - Given home and code apart, that home branch and a session on PAY-123, when nothing is typed, then it is PAY-123's [5]
  - Must never: a number typed loses to the branch's [1] (proven by [4])
  - Must never: work with no issue is written into a numbered issue's folder [1] (proven by [4])
  - Must never: with home and code apart, the home's branch names the issue [5]
- Example: on branch feature/42-book-a-visit, /build-work reads the plan of issue 42 with no number typed.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/places.py:105-110
- [2] code: garura:core/components/commands/_shared/places.py:96
- [3] code: garura:core/components/commands/_shared/places.py:10-11
- [4] test: garura:core/components/commands/_shared/test_places.py:70-76
- [5] person: statement-2026-12-24-code-apart.md:27-29
- [6] document: design-2026-12-24-code-apart.md:8
- [7] person: statement-2026-12-24-code-apart.md:31
