# Feature: Name the decisions whose source changed

Serves: bi-31   ·   Stage: confirmed - 2026-12-21

## Intent
A person sees, step by step, which kept decisions no longer rest on what they rested on, because a source changed or went, or because the decision names no source at all.

## Context
- Who: a person at a terminal, or a command's script [1].
- Depends on: A6.
- Read first: bi-31; the capability's rules; fn-list-decisions.
- Out of scope: deciding again, or changing the record (nothing does).

## Expectation
- What the person sees and enters: the issue, and a command or none, with the check asked for [1] [2].
- When it is refused:
  - List an issue's decisions > a line not whole
- What the product keeps: nothing [2].
- What it sends: the records, and a problem of a decision for each one found: no source, a source missing, or a source changed, with its step, its source as kept, what is wrong, and for a changed source the lines now and the lines around them [2] [3].
- Rules:
  - Every step of every record is read again, in every tier it names [2] [4].
  - A file that is gone and lines past the end of the file are both a source missing [4].
  - Text whose fingerprint no longer matches is a source changed [4].
- Acceptance criteria:
  - Given two decisions, one source edited and one file removed, when checked, then the check names the changed step 2 and each missing step 1 [4] (proven by [5])
  - Given a changed source, when checked, then the problem shows the text kept and the text now, with the lines around it [3] (proven by [5])
  - Given a record with no steps, when checked, then it is named as having no source [2] (proven by [6])
  - Must never: a source that changed passes the check [4] (proven by [5])
  - Must never: a record is changed by the check [2] (not proven by a test)
- Example: the page on reset links now says thirty minutes; the check names step 2 of the decision "one hour", showing both lines.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/context.py:16
- [2] code: garura:core/tools/context/citations.py:189-204
- [3] code: garura:core/tools/context/citations.py:123-125
- [4] code: garura:core/tools/context/citations.py:111-126
- [5] test: garura:core/tools/context/test_context.py:839-854
- [6] test: garura:core/tools/context/test_context.py:870-877
