# Feature: Count what each role really used

Serves: bi-31   ·   Stage: confirmed - 2026-12-21

## Intent
When a run is whole, the Phoenix context pages behind what each role rested its work on are counted for that role, once for each piece of work, so a later search can bring what the role needed before.

## Context
- Who: the product, when a command's run is whole; never the role that does the work [1] [2].
- Depends on: A6.
- Read first: bi-31; the capability's rules.
- Out of scope: how a search brings what was used (C14).

## Expectation
- What the person sees and enters: nothing [1].
- When it is refused:
  - Count what a role used > it cannot be kept
- What the product keeps: what each role used, counted: for each role, each Phoenix context page and the number of finished works that used it, and the works already counted [3] [4].
- What it sends: how many pages were counted now [3].
- Rules:
  - Only the sections a role rested a decision or a question on are counted, and only those that came from Phoenix context [1] [3].
  - The same work of the same command and role counts once, however often it is said [4] [5].
  - The counts that are shared name no work and no project [6].
  - It only helps a later search, so a run never fails for it [1].
- Acceptance criteria:
  - Given one work said twice for the builder, when counted, then the page counts 1 [4] (proven by [7])
  - Given the counts shared, when read, then no work's number is in them [6] (proven by [7])
  - Given a page the builder used in two works, when the builder's search runs, then it comes last and moves nothing else [8] (proven by [9])
  - Must never: a run fails because the count could not be kept [1] (not proven by a test)
  - Must never: a page of the project's or the issue's own context is counted [3] (not proven by a test)
- Example: in issues 41 and 42 the builder rested its work on the Phoenix page on test first; on issue 43 a quick search brings that page, saying the role used it in 2 finished works.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/handoff.py:1575-1585
- [2] code: garura:core/components/commands/_shared/run_check.py:1215-1216
- [3] code: garura:core/tools/context/asking.py:256-263
- [4] code: garura:core/tools/context/search.py:383-393
- [5] code: garura:core/tools/context/contract/v5.json:1424
- [6] code: garura:core/tools/context/search.py:398-400
- [7] test: garura:core/tools/context/test_search.py:251-256
- [8] code: garura:core/tools/context/search.py:575-577
- [9] test: garura:core/tools/context/test_search.py:232-237
