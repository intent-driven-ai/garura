# Feature: Open one session for each repository of an issue

Recommended: R92, from the person

Serves: bi-36, bi-37   ·   Stage: proposed

## Intent
Each repository an issue needs gets a session of its own, and its name says which issue and which repository it has [1] [2].

## Context
- Who: the person who runs the project's work, in the session where they typed /view-orchestrator (A14).
- Depends on: A14, A17.
- Read first: fn-hand-out-work; fn-split-work-by-repository; fn-build-own-repositorys-tasks.
- Out of scope: what a session's brief says (fn-hand-out-work); projects with home and code in one folder.

## Expectation
- What the person sees and enters: in the chat, such as "start #17 in web-app"; then a session named "#17 web-app: reset link" [1].
- When it is refused:
  - Hand out a group > a session has it
- What the product keeps: which session has the issue, and in which repository, in the list.
- What it sends: the brief, to the new session.
- Rules:
  - A session has one issue in one repository [3]; issues are not grouped in one session here.
  - The files an issue is to change are compared only with work in the same repository [1].
  - Nothing opens without the person's word [4].
- Acceptance criteria:
  - Given #17 needs web-app and api, when the person says to start both, then two sessions open, one named with web-app and one with api [1] [2]
  - Given #17 at work in web-app, when the person starts it in api, then it opens, because that repository has no session for it [2]
  - Given #19 at work in api on a file of the same name, when #17 starts in web-app, then no shared file is reported [1]
  - Must never: two sessions have the same issue in the same repository [2]
  - Must never: a session's name leaves out its repository [1]
- Example: Ravi says "start #17 in both". "#17 web-app: reset link" and "#17 api: reset link" open.

## Sources
- [1] person: statement-2026-12-25.md:17
- [2] person: statement-2026-12-24-code-apart.md:24-25
- [3] person: statement-2026-12-25.md:8
- [4] person: statement-2026-12-24-review.md:1
