# Feature: Hand a group of work to a session of its own

Recommended: R84, from the person

Serves: bi-36   ·   Stage: proposed

## Intent
On the person's word, a group of issues gets a session of its own that knows what to do, and that the person can see [1].

## Context
- Who: the person who runs the project's work, in the session where they typed /view-orchestrator [1].
- Depends on: A14, A17.
- Read first: Show the work to come in groups, by the capability it changes; Run the work Garura's way in any project.
- Out of scope: doing the work; answering the worker [6]; code repositories (fn-open-session-for-each-repository).

## Expectation
- What the person sees and enters: in the chat, such as "start #17 and #19"; then the new session, which they can open and talk to [1].
- When it is refused:
  - Hand out a group > a session has it
- What the product keeps: the brief, and which session has the group, in the list [2].
- What it sends: the brief, to the new session.
- Rules:
  - One group, at most 3 issues, has one session [3]. Before that opens, it is looked up whether running work changes the same files [4]. That stops nothing: the person is told, and the brief names the files and the branch [7].
  - The brief says which issues, what was agreed and which features they serve, where to work, which checks count, that the design is shown first and waits for a typed yes [4] [1], and that the session takes the work to its end [8].
  - The session's name starts with the numbers of its issues [5].
- Acceptance criteria:
  - Given a group in Next, when the person says to start it, then a session they can see opens with the brief, and the group moves to Now [1]
  - Given a group whose files running work changes, when the person says to start it, then the session opens, and the person and the brief are told which files [7]
  - Must never: a group is started without the person's word [1]
  - Must never: two sessions get the same issue in the same repository [9]
- Example: Ravi says "start the first one". A session named "17 19 Book a visit" opens and shows its design.

## Sources
- [1] person: statement-2026-12-24-review.md:1
- [2] document: view-executor-definition-and-design.md:371
- [3] person: statement-2026-12-24-next.md:6-8
- [4] document: view-executor-definition-and-design.md:520-521
- [5] person: statement-2026-12-24-next.md:16
- [6] document: view-executor-definition-and-design.md:386
- [7] person: statement-2026-12-25-who-does-what.md:12
- [8] person: statement-2026-12-25-who-does-what.md:3
- [9] person: statement-2026-12-24-code-apart.md:24-25
