# Feature: Keep the panel's notes of an issue

Recommended: R80, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
What the panel worked out for an issue is there the next time it opens, in a file no command reads [1].

## Context
- Who: the product, for the person who opens the panel again [2].
- Depends on: A14.
- Read first: Set up an issue the first time the panel opens on it.
- Out of scope: the files the commands leave.

## Expectation
- What the person sees and enters: nothing to enter; the same tasks and times as before, with what happened since [2].
- When it is refused: nothing is refused.
- What the product keeps: one file for each issue: the kind of work, each phase and its state, each task with when it started and ended, and the tasks the agent wrote down [3].
- What it sends: nothing.
- Rules:
  - The file stands in the issue's folder of the main checkout, stays out of git, and stays when a worktree is removed after the merge [1].
  - Opened again, the panel reads the file and adds only what happened since [2].
  - When the file is gone, the panel builds it again from what the commands left; only the times and the tasks the agent wrote down are lost [4].
  - The phases, their order and the short names are kept in one file of the panel, and a change there needs no other change [5].
- Acceptance criteria:
  - Given an issue that was set up before, when the panel opens again, then its tasks and times are still there [6]
  - Given the notes were deleted, when the panel opens, then the phases and the commands' tasks are back [4]
  - Must never: the notes are committed [7]
  - Must never: a command reads the notes or changes because of them [8]
- Example: Priya merges #14 and its worktree is removed. A week later she opens the panel on #14 and still sees when each task ended.

## Sources
- [1] document: view-executor-definition-and-design.md:275-276
- [2] document: view-executor-definition-and-design.md:75
- [3] document: view-executor-definition-and-design.md:275-278
- [4] document: view-executor-definition-and-design.md:279-280
- [5] document: view-executor-definition-and-design.md:281-282
- [6] document: view-executor-definition-and-design.md:355
- [7] document: view-executor-definition-and-design.md:276
- [8] document: view-executor-definition-and-design.md:275
