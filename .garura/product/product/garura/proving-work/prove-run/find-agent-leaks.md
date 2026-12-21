# Feature: Find each agent that was told or opened what it may not

Serves: bi-33, bi-10, bi-11   ·   Stage: confirmed - 2026-12-21

## Intent
At the close, each agent's words and every file it opened are read from the session's record and held against its limits, so a builder that saw the tests ends the run.

## Context
- Who: the command's check, at the close, reading the session's record (A8) [1].
- Depends on: A8.
- Read first: bi-33; fn-write-agent-brief.
- Out of scope: what the context tool keeps apart between roles (C14).

## Expectation
- What the person sees and enters: nothing until the close [1].
- When it is refused:
  - Check the run > something missing
- What the product keeps: each leak and each warning, in the run check's result [2].
- What it sends: nothing beyond the close.
- Rules:
  - A leak: other words than "Read <brief> and do what it says", more words while it worked, a fork, no brief, or opening or running what its limits forbid [3] [4].
  - Opened: a read, search, edit or write, a path a shell command names, or a search result showing a file's text [5].
  - A listing of names is a warning, never a leak [6].
  - A leak ends the run; the next start begins another [7].
  - Suspected defect D25: an agent that is none of Garura's roles, started with no brief, is not named [8].
- Acceptance criteria:
  - Given a builder that read a test in any of twelve ways, when the run is checked, then a leak names the test files [4] (proven by [9])
  - Given a reviewer that read the commit messages, when the run is checked, then that is a leak [4] (proven by [10])
  - Given an agent sent more words while it worked, when the run is checked, then that is a leak [3] (proven by [11])
  - Must never: a listing of names alone ends a run [6] (proven by [12])
  - Must never: work that only mentions a test path is a leak [5] (proven by [13])
- Example: the builder runs "cat tests/test_book.py"; the close names it, and the run ends incomplete.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/run_check.py:61-64
- [2] code: garura:core/components/commands/_shared/run_check.py:1080-1088
- [3] code: garura:core/components/commands/_shared/run_check.py:871-889
- [4] code: garura:core/components/commands/_shared/run_check.py:890-911
- [5] code: garura:core/components/commands/_shared/session_reads.py:10-16
- [6] code: garura:core/components/commands/_shared/run_check.py:902-905
- [7] code: garura:core/components/commands/_shared/run_check.py:1143-1146
- [8] code: garura:core/components/commands/_shared/run_check.py:863-869
- [9] test: garura:core/components/commands/_shared/test_run_check.py:280-305
- [10] test: garura:core/components/commands/_shared/test_run_check.py:469-478
- [11] test: garura:core/components/commands/_shared/test_run_check.py:420-421
- [12] test: garura:core/components/commands/_shared/test_run_check.py:320-330
- [13] test: garura:core/components/commands/_shared/test_run_check.py:402-411
