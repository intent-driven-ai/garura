# Feature: List an issue's decisions with their traces

Serves: bi-31   ·   Stage: confirmed - 2026-12-21

## Intent
A person or a script sees every decision kept in one issue, or only one command's, each with its whole trace, and changes nothing.

## Context
- Who: a person at a terminal, or a command's script [1].
- Depends on: A6.
- Read first: bi-31; the capability's rules.
- Out of scope: checking each source again (fn-name-changed-decision-sources).

## Expectation
- What the person sees and enters: the issue, and a command, or none for all [2].
- When it is refused:
  - List an issue's decisions > a line not whole
- What the product keeps: nothing [2].
- What it sends: each decision record of the issue, in the order kept, with its question, answer, who decided, when, its command, its steps and the update it rests on [2] [3].
- Rules:
  - Only the issue named is read; a broken line in another issue changes nothing here [4].
  - A line that is not a whole record (cut off, or missing a part a record holds) stops the list and names the line, so it can be fixed or removed [5].
- Acceptance criteria:
  - Given decisions of two commands, when one command's are listed, then only that command's are [2] (proven by [6])
  - Given a cut-off line in issue 8, when issue 7 records and lists, then both work, and listing issue 8 is refused naming line 1 [4] [5] (proven by [7])
  - Given a line that is not a whole record, when listed, then it is refused as unreadable [5] (proven by [8])
  - Must never: listing changes a record [2] (not proven by a test)
  - Must never: a decision is listed under an issue it was not kept in [4] (proven by [7])
- Example: a tech lead lists issue 12's decisions of /design-tech and reads the three steps behind "sign in with a code sent by email".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/context.py:16
- [2] code: garura:core/tools/context/citations.py:189-191
- [3] code: garura:core/tools/context/citations.py:177-182
- [4] code: garura:core/tools/context/citations.py:76-82
- [5] code: garura:core/tools/context/citations.py:58-69
- [6] test: garura:core/tools/context/test_context.py:944-948
- [7] test: garura:core/tools/context/test_context.py:907-917
- [8] test: garura:core/tools/context/test_context.py:919-928
