# Feature: Give each executor its own copy

Recommended: R82, from the person

Serves: bi-37   ·   Stage: confirmed - 2026-12-24

## Intent
Each executor works in its own copy, so none touches another's files [1].

## Context
- Who: a developer, who types a command in the home (A10) [2].
- Depends on: A10, A14, A23, A24, A28.
- Read first: the capability's rules; fn-say-where-code-is.
- Out of scope: starting executors by itself [2].

## Expectation
- What the person sees and enters: an issue, and a repository when needed (--code api) [2]; the start line names the copy and the base [1].
- When it is refused:
  - Start an executor > a repository or folder not set
  - Start an executor > the copy is on another branch
  - Start an executor > the set-up failed
  - Clear a copy > it holds unsaved or unpushed work
- What the product keeps: the executor's copy; the issue's part in one repository; each task's repository; those the issue needs [3] (A23).
- What it sends: nothing.
- Rules:
  - The repository is the one typed, else the one the session works in, else the issue's only one, else the product's when its model lists one, else the only one set; else the person is asked once [5] (A24).
  - Each task of a plan, and the cause of a defect, names one repository; the person approves the split with the plan [2].
  - /build-work takes only the tasks of its repository; one resting on another repository's task waits for it [2].
  - The set-up command runs once in a new copy [6]; one that failed runs again at the next start (A28).
- Acceptance criteria:
  - Given PAY-123 in web-app and PAY-130 in api, then each has its own copy and branch [1]
  - Given a plan with tasks in web-app and api, when the person approves it, then the issue needs both, with an executor for each [4]
  - Given two repositories and nothing that says which, then the person is asked once [5]
  - Given a landed copy with nothing unsaved, when /merge-work ends, then it is gone [1]
  - Given a set-up that failed, when the executor starts again, then it runs again (A28)
  - Must never: two executors share a copy [1]
  - Must never: a copy with unsaved or unpushed work is removed [1]
- Example: PAY-123 lands and its copy goes; PAY-130's stays.

## Sources
- [1] document: design-2026-12-24-code-apart.md:7-12
- [2] document: design-2026-12-24-code-apart.md:38-45
- [3] document: design-2026-12-24-code-apart.md:31-36
- [4] person: statement-2026-12-24-code-apart.md:24-25
- [5] document: design-2026-12-24-code-apart.md:47-48
- [6] document: design-2026-12-24-code-apart.md:22
