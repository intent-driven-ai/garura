# Feature: Name the docs that drifted from the changed code

Serves: bi-23   ·   Stage: confirmed - 2026-12-21

## Intent
Each doc that names a file the work changed, and was not changed with it, is named as stale or "can't tell", so a lesson can say a doc drifts; the doc itself is never changed.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: Collect what happened in the merged work.
- Out of scope: putting the doc right.

## Expectation
- What the person sees and enters: nothing; a drifted doc reaches them only through a lesson [2].
- When it is refused: never.
- What the product keeps: each drifted doc as evidence: the doc, its line, the file it names, stale or "can't tell", and why [3].
- What it sends: nothing.
- Rules:
  - A doc is the project's README and each page of its docs folder, never the changelog; a doc changed in the work is not judged [1] [4].
  - Stale: the named code changed after the doc. "Can't tell": no commit touches one of them, the history was cut short, or the two commits are not on one line of history [5] [6].
  - Only code is named: a page of text or anything of Garura's own folder is not [4].
- Acceptance criteria:
  - Given a doc that names a changed file and was last changed before it, when collected, then it is listed as stale [5] (proven by [7])
  - Given a clone whose history was cut short at one of the two commits, when collected, then the doc is "can't tell" [5] (not proven by a test)
  - Must never: a doc changed in the same work is listed [4] (not proven by a test)
  - Must never: the collection changes a doc [8] (not proven by a test)
- Example: the work changes the booking rules, and the README still describes them from a month ago; it is listed as stale with its line.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:26-28
- [2] code: garura:core/components/commands/learn-work/SKILL.md:114-116
- [3] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:303-304
- [4] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:288-299
- [5] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:272-286
- [6] document: garura:core/components/commands/learn-work/reference/ice.md:52
- [7] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:198-203
- [8] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:30-31
