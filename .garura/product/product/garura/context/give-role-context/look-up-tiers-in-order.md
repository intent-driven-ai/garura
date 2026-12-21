# Feature: Find and search the tiers in order

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
A person or a command's script finds files by name, or lines by words, across the three tiers, nearest first, and sees which tiers were looked in and which one answered.

## Context
- Who: a person at a terminal in the project, or a command's script (A6) [1].
- Depends on: A6.
- Read first: the capability's rules.
- Out of scope: what a role is given (fn-ask-for-role-context).

## Expectation
- What the person sees and enters: a name pattern, where ** goes any depth; or words; the issue; one tier or every tier; the most lines wanted [1] [2].
- When it is refused:
  - Find or search the tiers > both one tier and every tier
  - Find or search the tiers > short-term context with no issue
  - Find or search the tiers > a tier out of reach
- What the product keeps: nothing [3].
- What it sends: each file or line with its tier, version or fingerprint; the tiers looked in; the one that answered; whether lines were cut [3].
- Rules:
  - The lookup stops at the first tier that answers; with every tier it goes on and still names the first that answered [4].
- Acceptance criteria:
  - Given words in no tier, when a person searches, then all three tiers are named as looked in and none answered [4] (proven by [5])
  - Given the same words in the issue and in Phoenix context, when a person searches, then only the issue's line comes back [4] (proven by [5])
  - Given every tier asked for, when a person searches, then lines of each tier that holds them come back [4] (proven by [5])
  - Given a most of two, when a search finds more, then two lines come back, marked as cut [3] (proven by [6])
  - Must never: a tier that cannot be reached is passed over, as if it held nothing [4] (proven by [7])
  - Must never: one tier and every tier are both honoured in one request [4] (proven by [5])
- Example: A tech lead searches "reset link" for issue 7; the project's context answers, and Phoenix context is not looked in.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/context.py:5-8
- [2] code: garura:core/tools/context/pull.py:54-56
- [3] code: garura:core/tools/context/context.py:530-555
- [4] code: garura:core/tools/context/context.py:478-516
- [5] test: garura:core/tools/context/test_context.py:60-90
- [6] test: garura:core/tools/context/test_context.py:97-99
- [7] test: garura:core/tools/context/test_context.py:416-420
