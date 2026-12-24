# Feature: Ask once for what is particular to a project

Recommended: R84, from the person

Serves: bi-36   ·   Stage: proposed

## Intent
What only this project knows is asked of the person once, and then it holds in every later session [1].

## Context
- Who: the person who runs the project's work, in the session where they typed /view-orchestrator [1].
- Depends on: A14, A35.
- Read first: Run the work Garura's way in any project; Keep the list and the notes in the person's own profile.
- Out of scope: Garura's way of working, which is never asked about; the settings of Garura's commands.

## Expectation
- What the person sees and enters: in the chat, at the first set-up, the checks found and the kinds of write that may be done without asking; then their answer [1] [2].
- When it is refused: nothing is refused.
- What the product keeps: in the notes, the project's checks and each standing yes in the person's own words [1] [3].
- What it sends: nothing.
- Rules:
  - It looks in the project first, and asks only what it did not find there [1] [2].
  - A standing yes covers the one kind of write the person named, such as a push, and no other [3]. The brief of each session quotes it, because that session does the write [5].
  - With no answer there is no standing yes, so each write waits for the person's word [3].
  - The person changes a check, or takes a standing yes back, by saying so in the chat (A35).
- Acceptance criteria:
  - Given a project whose own pages name its checks, when it is set up, then the person is shown them and is not asked to write them [2]
  - Given an answer in the notes, when a later session runs the work, then it is not asked again [1]
  - Given a standing yes to push, when work is ready to merge, then the merge still waits for the person's word [3]
  - Must never: a standing yes is written down that the person did not give in words [3]
  - Must never: the notes are written into the repository [4]
- Example: Ravi says "push without asking, but ask me before every merge". The notes quote him; from then on pushes go through, and each merge waits for his word.

## Sources
- [1] person: statement-2026-12-24-review.md:1
- [2] document: view-executor-definition-and-design.md:518-519
- [3] document: view-executor-definition-and-design.md:383-384
- [4] document: view-executor-definition-and-design.md:533-534
- [5] person: statement-2026-12-25-who-does-what.md:3
