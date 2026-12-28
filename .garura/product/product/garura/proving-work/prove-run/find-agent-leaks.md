# Feature: Find each agent that was told or opened what it may not

Serves: bi-33, bi-10, bi-11   ·   Stage: proposed

## Intent
Each agent's words and opened files are held against its limits, so a builder that saw tests ends the run.

## Context
- Who: the command's check, from the session's record [1].
- Depends on: A8, A65.
- Read first: fn-write-agent-brief.
- Out of scope: context kept apart (C14).

## Expectation
- What the person sees and enters: nothing until the close [1].
- When it is refused:
  - Check the run > something missing
- What the product keeps: each leak and warning [2].
- What it sends: nothing.
- Rules:
  - A leak: words other than "Read <brief> and do what it says", more words later, a fork, no brief, or opening or running what its limits forbid, except its own file [3] [8]. The next start begins another run [5].
  - Its own file: a run's file (DATA.md) the record shows it made before reading: new, saved whole by the shell, or by a Garura script (--out, --log); never one it only edited, or anyone else wrote to [8].
  - Forbidden text its own file shows is a leak (Q47).
  - Opened: read, searched, edited, written, named in a command, or shown by a search [4].
  - Listing names is a warning, never a leak [3].
  - Only a broken promise (A65) makes a run incomplete; the message names it [8].
  - Suspected defect D25: a briefless agent of no Garura role goes unnamed [3].
- Acceptance criteria:
  - Given a builder, when it reads a test any of twelve ways, then a leak names it [3] (proven by [6])
  - Given a run, when a reviewer reads commit messages or an agent is sent more words, then a leak names it [3] (proven by [7])
  - Given its own file, when an agent reads it, then no leak is named and the run closes as done [8]
  - Must never: only listing names or mentioning a test path is a leak [3] [4] (proven by [6] [7])
  - Must never: an agent opens the hidden eval, forbidden tests, another agent's writing or a forbidden file it only edited, and no leak is named [8]
- Example: a builder reads tests/test_book.py; the incomplete run names it.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/_shared/run_check.py:66-70
- [2] code: garura:core/components/commands/_shared/run_check.py:1323-1334
- [3] code: garura:core/components/commands/_shared/run_check.py:1018-1079
- [4] code: garura:core/components/commands/_shared/session_reads.py:10-16
- [5] code: garura:core/components/commands/_shared/run_check.py:1394-1397
- [6] test: garura:core/components/commands/_shared/test_run_check.py:327-377
- [7] test: garura:core/components/commands/_shared/test_run_check.py:449-605
- [8] person: statement-2026-12-25-own-files.md:3-6
