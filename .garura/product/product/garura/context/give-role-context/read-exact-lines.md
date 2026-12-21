# Feature: Read exact lines of one tier

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
A person or a command's script reads the lines it names of one file in one tier, with a fingerprint and a version, so a decision can say exactly what it rested on.

## Context
- Who: a person at a terminal in the project, or a command's script (A6) [1].
- Depends on: A6.
- Read first: the capability's rules.
- Out of scope: keeping the trace of a decision (C16).

## Expectation
- What the person sees and enters: the tier, the path inside it, and the first and last line; with none, the whole file [2].
- When it is refused:
  - Read lines > another issue's path
  - Read lines > no such file
  - Read lines > past the end
- What the product keeps: nothing; a read of Phoenix context writes nothing anywhere [3].
- What it sends: the text of those lines, their fingerprint, and the version the file was read at [3].
- Rules:
  - A read of Phoenix context needs no issue; a read of short-term context needs its issue [4].
  - A path that steps outside its tier reads nothing [5].
- Acceptance criteria:
  - Given lines 2 to 3 of a page, when a person reads them, then exactly those lines come back with the fingerprint of that text [3] (proven by [6])
  - Given no lines named, when a person reads a page, then the whole page comes back [2] (proven by [6])
  - Given a last line past the end, when a person reads, then it is refused as out of range [3] (proven by [6])
  - Must never: a read of Phoenix context writes a file into the project's context [3] (proven by [7])
  - Must never: a path that climbs out of its tier is read [5] (proven by [8])
- Example: A tech lead cites lines 2 to 3 of the sign-in page; the read gives "Lock the account after five failed sign-ins." with its fingerprint, and the project's folder is unchanged.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/context.py:9
- [2] code: garura:core/tools/context/context.py:563-572
- [3] code: garura:core/tools/context/context.py:573-578
- [4] code: garura:core/tools/context/context.py:559-562
- [5] code: garura:core/tools/context/context.py:363-369
- [6] test: garura:core/tools/context/test_context.py:158-174
- [7] test: garura:core/tools/context/test_context.py:184-190
- [8] test: garura:core/tools/context/test_context.py:123-127
