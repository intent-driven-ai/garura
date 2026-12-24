# Feature: Give each executor its own copy

Recommended: R87, from the person

Serves: bi-37   ·   Stage: proposed

## Intent
Each executor works in its own copy; none touches another's files [1].

## Context
- Who: a developer, in the home (A10) [2].
- Depends on: A10, A39, A48, A49, A57, A59, Q44, Q45.
- Read first: the capability's rules; fn-say-where-code-is.
- Out of scope: starting executors unasked [2]; fn-allow-setup-command; fn-clear-landed-copy.

## Expectation
- What the person sees and enters: an issue, and a repository when needed (--code api) [2]; the start line names copy and base [1].
- When it is refused:
  - Start an executor > not set
  - Start an executor > its repository removed
  - Start an executor > the copy is on another branch
  - Start an executor > another's branch
  - Start an executor > its branch is gone
- What the product keeps: the copy; the issue's part in one repository; each task's repository; those the issue needs [2].
- What it sends: nothing.
- Rules:
  - An issue whose repository is no longer set stops, before any choice (A59).
  - The repository is the one typed, else the session's, else the issue's only one, else the product's when its model lists one, else the only one set, else asked once [2] (A49).
  - Each task of a plan, and a defect's cause, names one repository; the split is approved with the plan [2].
  - /build-work takes only its repository's tasks; one resting on another's waits for it [2].
  - A lost branch with unlanded work stops the run [4] [5]; after a landing a new one starts from the base, and the run says so [5].
- Acceptance criteria:
  - Given PAY-123 in web-app and PAY-130 in api, then each has its own copy and branch [1]
  - Given a plan with tasks in web-app and api, when approved, then the issue needs both, with an executor for each [3]
  - Given two repositories and nothing that says which, then the person is asked once [2]
  - Given a lost branch with unlanded work, then its executor stops and makes no new one [4]
  - Given PAY-123 landed and its branch deleted, when more work starts, then on a new branch from the base [5]
  - Must never: two executors share a copy [1]
  - Must never: a branch this work did not make is used [4]
- Example: PAY-123 is in web-app, PAY-130 in api.

## Sources
- [1] document: design-2026-12-24-code-apart.md:7-12
- [2] document: design-2026-12-24-code-apart.md:31-48
- [3] person: statement-2026-12-24-code-apart.md:24-25
- [4] document: statement-2026-12-25-what-the-reviews-settled.md:13-14
- [5] document: clarifications-2026-12-25.md:5-6
