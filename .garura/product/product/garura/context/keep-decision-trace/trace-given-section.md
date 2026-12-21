# Feature: Say where a section a role was given came from

Serves: bi-31   ·   Stage: confirmed - 2026-12-21

## Intent
A person or a check learns, from the id of one section a role was given, where it came from and whether its source still says it; the role that works never asks this.

## Context
- Who: a person at a terminal, or a command's script; never the role that does the work [1] [2].
- Depends on: A6.
- Read first: bi-31; the capability's rules; what a role was given (C14).
- Out of scope: what a role is given (C14).

## Expectation
- What the person sees and enters: the id of a section, a side of a conflict or an option, as given to a role [2] [3].
- When it is refused:
  - Say where a section came from > no such id
- What the product keeps: nothing [3].
- What it sends: where a section came from: the role it was given to, what it says, when, its tier, file, version, lines and quote, the text of those lines now (none when they are gone), and whether it is still there [3] [4].
- Rules:
  - It is the only answer about a section that names a place [1].
  - The issue is read from the id, and only that issue's records are searched [3].
- Acceptance criteria:
  - Given a section from a decision record of the project, when traced, then its tier and file are named and it is still there [3] (proven by [5])
  - Given that record changed since, when traced again, then it is no longer still there [3] (proven by [5])
  - Given an id nobody was given, when traced, then it is refused as not found [3] (proven by [5])
  - Must never: a role at work is shown a place [1] [2] (not proven by a test)
  - Must never: a changed source is shown as still there [3] (proven by [5])
- Example: a reviewer traces the section "the back end is Java 21" given to the tech lead in issue 7 and sees it came from the project's decision record 003, still there.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/asking.py:16
- [2] code: garura:core/tools/context/contract/v5.json:1316
- [3] code: garura:core/tools/context/asking.py:266-280
- [4] code: garura:core/components/commands/_shared/handoff.py:1599-1601
- [5] test: garura:core/tools/context/test_finder.py:550-558
