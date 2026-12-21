# Feature: Read an issue, the open issues, or those that match words

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A command reads one issue, with or without its comments, the open issues, with or without a label, or the open issues that match some words, in the same shape on every tracker.

## Context
- Who: the product, for a developer's command (A10) [1].
- Depends on: A10.
- Read first: bi-35; the capability's rules.
- Out of scope: which issue a command chooses (C4, C6, C11).

## Expectation
- What the person sees and enters: a number, a label or words [1].
- When it is refused:
  - Reach the tracker > the host could not say or refused
  - Read an issue > a local issue with no front matter
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - An issue gives its number, title, open or closed, body, address, labels and type; asked for, its comments, oldest first, every page of them [2] [3].
  - A local search gives the open issues sharing a word of three letters or more with the words, the most shared first [4].
  - A local issue a person wrote by hand is read [5].
- Acceptance criteria:
  - Given an issue with a member's comment, when it is read with comments, then the comment has its author, words, time and member mark [2] (proven by [6])
  - Given one open issue with the label bug among others, when those with that label are listed, then only it comes back [1] (proven by [7])
  - Given local issues "Patients book visits" and "Export the day", when "book a visit" is searched, then only the first comes back [4] (proven by [7])
  - Must never: a host that cannot be reached is read as no issue [1] (proven by [8])
  - Must never: a local issue file with no front matter is read as an empty issue [5] (proven by [9])
- Example: /fix-work reads issue 12 with its comments; on GitLab, 101 comments over two pages all come back.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/tracker.py:326-373
- [2] code: garura:core/components/commands/_shared/tracker.py:37-38
- [3] code: garura:core/components/commands/_shared/tracker.py:268-276
- [4] code: garura:core/components/commands/_shared/local_tracker.py:241-246
- [5] code: garura:core/components/commands/_shared/local_tracker.py:173-207
- [6] test: garura:core/components/commands/_shared/test_tracker.py:203-212
- [7] test: garura:core/components/commands/_shared/test_tracker.py:560-574
- [8] test: garura:core/components/commands/_shared/test_tracker.py:420-428
- [9] test: garura:core/components/commands/_shared/test_tracker.py:550-558
