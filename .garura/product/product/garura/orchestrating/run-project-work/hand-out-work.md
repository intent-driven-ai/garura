# Feature: Hand a group of work to a session of its own

Recommended: R84, from the person

Serves: bi-36   ·   Stage: proposed

## Intent
On the person's word, a group of issues gets its own visible session, which knows what to do [1].

## Context
- Who: the person who runs the project's work, in the session with /view-orchestrator [1].
- Depends on: A14, A17.
- Read first: fn-group-work-to-come; fn-work-garuras-way.
- Out of scope: doing the work; answering the worker [2]; fn-open-session-for-each-repository.

## Expectation
- What the person sees and enters: in the chat, "start #17 and #19"; then the new session, to talk to [1].
- When it is refused:
  - Hand out a group > a session has it
  - Hand out a group > unread text
  - Hand out a group > unreadable check
- What the product keeps: in the list, the brief and the group's session [2].
- What it sends: the brief, to the new session.
- Rules:
  - A group, at most 3 issues, has one session, its name starting with their numbers [3].
  - The brief says the issues, what was agreed, the features they serve, where to work, the branch, the files running work changes too [4], which checks count, that the design comes first and waits for a typed yes [2] [1], and to take the work to its end [4].
- Acceptance criteria:
  - Given a group in Next, when the person starts it, then a visible session opens with the brief and the group moves to Now [1]
  - Given a group whose files running work changes, when the person starts it, then it opens and they are told which files [4]
  - Given an issue by somebody who does not run the project, when its text changed since the person read it, then the new text shows first and nothing starts [6]
  - Given a line under the project's checks that is no command, when a group is started, then no session starts and the person sees it [6]
  - Must never: a group starts without the person's word [1]
  - Must never: two sessions get one issue in the same repository [5]
  - Must never: an issue by somebody who does not run the project starts before the person has read its whole text [6]
- Example: Ravi says "start the first one". A session named "17 19 Book a visit" opens.

## Sources
- [1] person: statement-2026-12-24-review.md:1
- [2] document: view-executor-definition-and-design.md:371, 386, 520-521
- [3] person: statement-2026-12-24-next.md:6-8, 16
- [4] person: statement-2026-12-25-who-does-what.md:3, 12
- [5] person: statement-2026-12-24-code-apart.md:24-25
- [6] person: learned-1216-2026-12-26.md:5-6
