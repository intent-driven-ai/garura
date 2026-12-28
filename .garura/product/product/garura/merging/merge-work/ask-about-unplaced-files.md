# Feature: Ask once about each file nobody can place

Serves: bi-45   ·   Stage: proposed

## Intent
A file no task names and the branch never changed is the person's to decide, once, with a proposed answer, before the review.

## Context
- Who: a developer or a tech lead answers in their own words [1].
- Depends on: none.
- Read first: bi-45.
- Out of scope: the work's own files.

## Expectation
- What the person sees and enters: one paragraph a file, with no limit of words [11]: what it is, the proposal and why, and what to type: commit it, leave it out, or ignore it [1] (proven by [2]).
- When it is refused:
  - Answer about the files > vague
- What the product keeps: each file's state, proposal and what it rests on; the person's words [3] [4].
- What it sends: nothing.
- Rules:
  - The proposal is "ignore" for a name a tool makes, "commit" beside a file the work changes, else "leave out" [5] (proven by [6]).
  - Commit it lands the file with the work, reviewed; leave it out sets it aside until the end; ignore it adds it to the ignore list [1].
  - With the stop off nobody is asked; all are left out and named [1] (proven by [7]).
  - A file answered about in this run is not asked about again [8] (proven by [9]).
- Acceptance criteria:
  - Given a new file beside one the work changes, when sorted, then commit is proposed with that reason [5] (proven by [6])
  - Given "leave it out", when done, then the file is set aside and the tree is clean [1] (proven by [10])
  - Must never: "sounds good" decides a file [1] (not proven by a test)
  - Must never: with the stop off, a file nobody placed is committed [1] (proven by [7])
- Example: notes.txt, 12 lines, no task names it: "I propose to leave it out, because no task names it and nothing this work changes is near it."

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/merge-work/reference/left-behind.md:7-25
- [2] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:269-302
- [3] code: garura:core/components/commands/merge-work/scripts/left_behind.py:187-189
- [4] code: garura:core/components/commands/merge-work/reference/run.yaml:18-21
- [5] code: garura:core/components/commands/merge-work/scripts/left_behind.py:147-155
- [6] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:89-98
- [7] test: garura:core/components/commands/merge-work/scripts/test_run_manifest.py:43-52
- [8] code: garura:core/components/commands/merge-work/scripts/left_behind.py:42-43
- [9] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:133-147
- [10] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:164-175
- [11] person: statement-2026-12-28.md:3
