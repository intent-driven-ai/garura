# Feature: Build only the tasks of the session's repository

Recommended: R92, from the person

Serves: bi-49   ·   Stage: proposed

## Intent
Each session builds the tasks of its own repository, and says which other work it waits for, so two sessions on one issue never meet [1].

## Context
- Who: a developer, who types /build-work with the issue and the repository, in the home (A10) [1].
- Depends on: A10, A72, Q48.
- Read first: the capability's rules; fn-build-issue-tasks; fn-give-executor-own-copy; fn-judge-executor-by-own-changes.
- Out of scope: how a task is built (C5); opening the other session.

## Expectation
- What the person sees and enters: the repository, `--code api`; then its tasks one by one, or the task it waits for and whose repository that is in [1].
- When it is refused:
  - Build a repository's tasks > only waiting tasks are left
  - Start an executor > not set
- What the product keeps: the commits in that repository; its own working files; the tick of each task it ended, in the issue's one task list (A72).
- What it sends: nothing.
- Rules:
  - A task that rests on another repository's open task waits; the session's other tasks go first [1].
  - Two sessions on one issue never write in one file [1], with one exception: the issue's task list, which they tick one at a time, each only its own tasks (A72, Q48).
  - A build that broke off goes on where it stopped, and its half-done files count as its own [2].
- Acceptance criteria:
  - Given a plan with tasks in web-app and api, when /build-work runs with `--code api`, then only api's tasks are built [1]
  - Given web-app's task 3 rests on api's open task 2, when only task 3 is left in web-app, then the session stops and names task 2 and api [1]
  - Given a build that broke off with half-done files in its copy, when it is typed again, then it goes on with that task and those files [2]
  - Must never: a session builds or commits a task of another repository [1]
  - Must never: two sessions on one issue write in one file other than the task list [1] (A72)
  - Must never: a session ticks a task of another repository (A72)
- Example: Mia's session has PAY-140 in web-app: "Nothing can start: task 3 waits on task 2 of api." Ravi's session ends task 2, and hers goes on.

## Sources
- [1] person: statement-2026-12-25.md:8
- [2] person: statement-2026-12-25.md:15
