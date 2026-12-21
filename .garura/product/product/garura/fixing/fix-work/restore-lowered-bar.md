# Feature: Put a lowered quality bar back from git

Serves: bi-15, bi-8   ·   Stage: confirmed - 2026-12-21

## Intent
A threshold, a test, a suppression or an exception that the change lowered is put back from git as it was before the change, and the floor guard shows nothing of it is left, so no finding is closed by writing a new bar.

## Context
- Who: the product; no agent starts [1].
- Depends on: none.
- Read first: Pick the review findings to fix; the capability's rules.
- Out of scope: unfinished new code, which is fixed as wrong behaviour [1].

## Expectation
- What the person sees and enters: with the fix's stop on, one page first; then what was put back [1].
- When it is refused:
  - Put the bar back > nothing of it
  - Put the bar back > still there
- What the product keeps: the files it may change, what was put back, the places left for a hand, what the guard still finds [2].
- What it sends: nothing.
- Rules:
  - "Before" is the commit the change started from [2].
  - A deleted test comes back whole; a changed line reads again as it did; a line taken out stands where it stood; a mark on its own line goes; nothing else changes [2] (proven by [3] [4] [5]).
  - Where git holds no line, that place is named and its mark is taken off by hand, then checked [1] [2] (proven by [6]).
  - The floor guard runs even when the quality guard is off [1].
  - Only the files named and the issue's folder may change; a suite that then fails stops the run, and nothing is put down again [1].
- Acceptance criteria:
  - Given a lowered threshold, when restored, then it reads as it did and the rest of the file stays [2] (proven by [3])
  - Given a deleted test, when restored, then it comes back [2] (proven by [4])
  - Given an exception added to the quality bar, when restored, then it goes [2] (proven by [5])
  - Must never: a line the change did not lower is changed [2] (proven by [3])
  - Must never: a mark on new code is called gone before the check passes [2] (proven by [6])
- Example: coverage was lowered from 90 to 70; it reads 90 again.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/fix-work/reference/findings.md:55-68
- [2] code: garura:core/components/commands/fix-work/scripts/restore_bar.py:7-24
- [3] test: garura:core/components/commands/fix-work/scripts/test_findings.py:281-289
- [4] test: garura:core/components/commands/fix-work/scripts/test_findings.py:301-305
- [5] test: garura:core/components/commands/fix-work/scripts/test_findings.py:321-329
- [6] test: garura:core/components/commands/fix-work/scripts/test_findings.py:330-341
