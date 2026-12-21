# Feature: Move the approvals given before the work had an issue

Serves: bi-32   ·   Stage: confirmed - 2026-12-21

## Intent
What a person approved before the work had an issue number, such as the product model, moves into the issue once /shape-work runs for it, so the issue holds every yes.

## Context
- Who: the product, when /shape-work starts a run on a numbered issue [1].
- Depends on: none.
- Read first: bi-32; fn-record-answer-in-own-words.
- Out of scope: opening the issue (C4).

## Expectation
- What the person sees and enters: nothing [1].
- When it is refused:
- What the product keeps: each approval kept for the issue, moved from the work with no number into the issue's own file; the old file is taken away [2].
- What it sends: nothing.
- Rules:
  - Only /shape-work moves them, at the start of its run [1].
  - Each approval is written once, so a second move adds nothing [2].
  - Suspected defect D24: every approval kept with no number moves, whichever work or product it was given for [1] [2].
- Acceptance criteria:
  - Given one approval kept with no number, when /shape-work starts on issue 9, then issue 9 holds it [2] (proven by [3])
  - Given the approvals moved already, when they are moved again, then nothing moves [2] (proven by [3])
  - Must never: an approval is lost on the move [2] (proven by [3])
  - Must never: a run on the work with no number moves its own approvals [2] (not proven by a test)
- Example: the product owner confirmed the model with no issue yet; /shape-work opens issue 12, and its approvals now begin with that yes.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/run_check.py:404-405
- [2] code: garura:core/components/commands/_shared/approvals.py:59-68
- [3] test: garura:core/components/commands/_shared/test_settings.py:381-386
