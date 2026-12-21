# Feature: Move aside the parts of a Garura before the 11 commands

Serves: bi-27   ·   Stage: confirmed - 2026-12-21

## Intent
An upgrade over a Garura that left no install record moves its old parts, which this version does not lay, to a folder no coding tool reads, unchanged.

## Context
- Who: the product, in the public installer's upgrade [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: a project with an install record (fn-retire-dropped-parts).

## Expectation
- What the person sees and enters: "MOVED AWAY: <n> skills and agents of the Garura that was here before. They are in <folder>/, unchanged; delete that folder when you miss nothing." [2]
- When it is refused:
  - Move earlier parts aside > the project has an install record
- What the product keeps: the moved parts, unchanged [2].
- What it sends: nothing.
- Rules:
  - The names each earlier version laid are listed for that version; an unknown version uses the list of all others [3].
  - Only a project with no install record is moved this way [4].
  - A part whose name this version lays too is left to be kept beside as the person's [5].
  - Nothing is deleted, because the person may have edited a part [5].
- Acceptance criteria:
  - Given v3.0.0 with two old plays, an old agent and the person's own skill, when it is upgraded, then the three old parts are moved aside unchanged and the person's skill stays [5] (proven by [6])
  - Given that project, when it is upgraded again, then nothing more moves [4] (proven by [6])
  - Must never: a skill of the person's own is moved [5] (proven by [6])
  - Must never: an old part is deleted [5] (proven by [6])
- Example: Ana's project ran v3.0.0; the upgrade moves its old plays aside and says MOVED AWAY.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:installer/install.sh:541-545
- [2] code: garura:core/components/plays/install-garura/scripts/earlier_parts.py:60-62
- [3] code: garura:core/components/plays/install-garura/scripts/earlier_parts.py:26-29
- [4] code: garura:core/components/plays/install-garura/scripts/earlier_parts.py:42-45
- [5] code: garura:core/components/plays/install-garura/scripts/earlier_parts.py:4-8
- [6] test: garura:core/components/plays/install-garura/scripts/test_install.py:1664-1684
