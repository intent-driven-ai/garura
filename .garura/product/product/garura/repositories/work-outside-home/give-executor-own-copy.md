# Feature: Give each executor its own copy

Recommended: R87, from the person

Serves: bi-37   ·   Stage: proposed

## Intent
Each executor works in its own copy; none touches another's files [1].

## Context
- Who: a developer, in the home (A10) [2].
- Depends on: A10, A39, A48, A49, A57, A59.
- Read first: the capability's rules; fn-say-where-code-is.
- Out of scope: starting executors unasked [2]; fn-allow-setup-command; fn-clear-landed-copy; one issue in several repositories (C27).

## Expectation
- What the person sees and enters: an issue, and a repository when needed (--code api) [2]; the start line names copy and base [1].
- When it is refused:
  - Start an executor > not set
  - Start an executor > its repository removed
  - Start an executor > the copy is on another branch
  - Start an executor > another's branch
  - Start an executor > its branch is gone
- What the product keeps: the copy; the issue's part in one repository [2].
- What it sends: nothing.
- Rules:
  - An issue whose repository is no longer set stops, before any choice (A59).
  - The repository is the one typed, else the session's, else the issue's only one, else the product's when its model lists one, else the only one set, else asked once [2] (A49).
  - The cause of a defect names one repository [2] (A48); a fix in two: fn-split-work-by-repository.
  - The branch is cut when the first work in that repository begins, from the newest base, not when the plan is made [6].
  - A lost branch with unlanded work stops the run [4] [5]; after a landing a new one starts from the newest base, and the run says so [5] [7].
- Acceptance criteria:
  - Given PAY-123 in web-app and PAY-130 in api, then each has its own copy and branch [1]
  - Given an approved plan, when api's first task begins, then its branch is cut then, from the newest base [6]
  - Given two repositories and nothing that says which, then the person is asked once [2]
  - Given a lost branch with unlanded work, then its executor stops and makes no new one [4]
  - Given PAY-123 landed, when more work starts, then in a new copy and branch from the newest base [7]
  - Must never: two executors share a copy [1]
  - Must never: a branch this work did not make is used [4]
- Example: PAY-123: web-app; PAY-130: api.

## Sources
- [1] document: design-2026-12-24-code-apart.md:7-12
- [2] document: design-2026-12-24-code-apart.md:31-48
- [4] document: statement-2026-12-25-what-the-reviews-settled.md:13-14
- [5] document: clarifications-2026-12-25.md:5-6
- [6] person: statement-2026-12-25.md:9
- [7] person: statement-2026-12-25.md:11
