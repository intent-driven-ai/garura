# Feature: Check that the context tool runs and reaches the project

Serves: bi-26   ·   Stage: confirmed - 2026-12-21

## Intent
After laying it, the install runs the context tool as an agent would, and fails only when the tool cannot run or cannot reach short-term or project context.

## Context
- Who: the product, for the person who installs [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: downloading Phoenix context, which the first command that needs it does [2].

## Expectation
- What the person sees and enters: a line for each tier reached; Phoenix context on the machine with its version, or where it will be downloaded; a note when its source does not answer; a warning naming each practice page no tier holds, and its commands [1] [3].
- When it is refused:
  - Check the install > the tool does not run
  - Check the install > a tier is out of reach
  - Check the install > too old a language version
- What the product keeps: the check's result, in the install record [4].
- What it sends: nothing.
- Rules:
  - A failed check ends the install as failed, after the record and the version are written [5] [6] (proven by [7] [8]).
  - Phoenix context not on the machine yet is reported, never a failure [1] (proven by [9]).
  - A missing practice page is a warning: the install goes on, and a command that needs it stops [3] (proven by [10]).
- Acceptance criteria:
  - Given no short-term folder, when the install checks, then it fails naming short-term context [1] (proven by [11])
  - Given a context tool that cannot run, when the install checks, then it fails [1] (proven by [12])
  - Given Phoenix context's source not answering, when the install checks, then it notes it and does not fail [1] (proven by [9])
  - Must never: a failed check leaves no install record [5] (proven by [7])
  - Must never: a missing practice page fails the install [3] (proven by [10])
- Example: offline, Priya installs; both tiers are reached, and a note says Phoenix context's source does not answer.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/SKILL.md:116-120
- [2] code: garura:core/components/plays/install-garura/scripts/context_system.py:299
- [3] code: garura:core/components/plays/install-garura/SKILL.md:121-124
- [4] code: garura:core/components/plays/install-garura/scripts/install.py:349
- [5] code: garura:core/components/plays/install-garura/scripts/install.py:490-502
- [6] code: garura:installer/install.sh:376-383
- [7] test: garura:core/components/plays/install-garura/scripts/test_install.py:649-663
- [8] test: garura:core/components/plays/install-garura/scripts/test_install.py:1612-1622
- [9] test: garura:core/components/plays/install-garura/scripts/test_install.py:603-608
- [10] test: garura:core/components/plays/install-garura/scripts/test_install.py:613-631
- [11] test: garura:core/components/plays/install-garura/scripts/test_install.py:564-570
- [12] test: garura:core/components/plays/install-garura/scripts/test_install.py:571-578
