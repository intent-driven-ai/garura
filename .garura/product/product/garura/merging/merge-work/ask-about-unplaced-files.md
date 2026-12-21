# Feature: Ask once about each file nobody can place

Serves: bi-20   ·   Stage: confirmed - 2026-12-21

## Intent
A file no task names and the branch never changed is the person's to decide, once, with a proposed answer, before the review.

## Context
- Who: a developer or a tech lead answers in their own words [1].
- Depends on: none.
- Read first: bi-20.
- Out of scope: the work's own files.

## Expectation
- What the person sees and enters: one paragraph a file, at most 60 words: what it is, the proposal and why, and what to type: commit it, leave it out, or ignore it [1] (proven by [2]).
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
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/merge-work/reference/left-behind.md:7-25
- [2] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:268-301
- [3] code: garura:core/components/commands/merge-work/scripts/left_behind.py:172-174
- [4] code: garura:core/components/commands/merge-work/reference/run.yaml:13-16
- [5] code: garura:core/components/commands/merge-work/scripts/left_behind.py:133-141
- [6] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:88-97
- [7] test: garura:core/components/commands/merge-work/scripts/test_run_manifest.py:43-52
- [8] code: garura:core/components/commands/merge-work/scripts/left_behind.py:42-43
- [9] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:132-146
- [10] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:163-174
