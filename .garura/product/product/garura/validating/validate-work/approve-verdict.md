# Feature: Approve the verdict before it is posted

Serves: bi-21   ·   Stage: confirmed - 2026-12-21

## Intent
When the project turns the person's stop on, the verdict is shown on one page and posted only after a plain yes.

## Context
- Who: a tester, a tech lead or a developer, at the terminal where they typed the command [1] [2].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: changing the verdict; it is the script's.

## Expectation
- What the person sees and enters: one page of at most 600 words, written by script and checked before it is shown exactly as it is: what they approve, each lens with its verdict and reason, what was checked and not, the questions still open, and links to the comment and the verdict [3] [4]. They type their reply.
- When it is refused:
  - Approve the verdict > not a plain yes
- What the product keeps: the approval of a QA verdict, as DATA.md names it [5] [6].
- What it sends: nothing.
- Rules:
  - The stop is off unless the project turns it on; off, nothing is asked and the skipped stop is recorded [7] [8] (proven by [9]).
  - "Sounds good" or "whatever you think" is not a yes; "yes", "approve", "go ahead" or "post it" is [10] [1] (proven by [11]).
- Acceptance criteria:
  - Given the stop on and the reply "Yes, post it.", when posted, then the comment goes up and the stop reads asked [10] (proven by [9])
  - Given the stop on and the reply "sounds good", when posted, then nothing is posted [10] (proven by [11])
  - Given a verdict, when the page is written, then it passes the page check [3] (proven by [12])
  - Must never: the verdict is posted while the stop is on and the person has not said yes [13] [14] (proven by [11])
  - Must never: the page is written or reworded by the command [3] (not proven by a test)
- Example: a team has turned the stop on; Sam, a tech lead, reads "performance: fail" on the page, types "yes", and the comment goes up.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/SKILL.md:100-105
- [2] document: garura:core/components/commands/validate-work/reference/ice.md:31-32
- [3] code: garura:core/components/commands/validate-work/scripts/lens_run.py:83-100
- [4] document: garura:core/components/commands/validate-work/reference/ice.md:57
- [5] code: garura:core/components/commands/validate-work/SKILL.md:103-104
- [6] document: garura:core/components/commands/validate-work/reference/ice.md:54
- [7] code: garura:core/config.yaml:128
- [8] code: garura:core/components/commands/validate-work/SKILL.md:106
- [9] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:248-253
- [10] code: garura:core/components/commands/validate-work/scripts/verdict.py:249-250
- [11] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:241-246
- [12] test: garura:core/components/commands/validate-work/scripts/test_lens_run.py:76-84
- [13] document: garura:core/components/commands/validate-work/reference/ice.md:52
- [14] code: garura:core/components/commands/validate-work/scripts/verdict.py:263-266
