# Feature: Read only the issue's own short-term context

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
A lookup reads the short-term context of the issue the work is on and no other, and never what is not context there: waiting drafts, decision records, copied pages or what a role was given.

## Context
- Who: an agent at work, a person at a terminal or a command's script (A5, A6) [1].
- Depends on: A5, A6.
- Read first: the capability's rules.
- Out of scope: what a role may be given of its issue (fn-keep-roles-apart).

## Expectation
- What the person sees and enters: the issue, with every lookup that reads short-term context [1].
- When it is refused:
  - Read lines > another issue's path
  - Find or search the tiers > short-term context with no issue
- What the product keeps: nothing [1].
- What it sends: only lines and files of the issue's own folder, each path starting with the issue [1].
- Rules:
  - Short-term context is never read through the project's context, even when its folder lies inside the project or is reached by a link [2].
  - What is hidden is decided on the file a path reaches, whatever its spelling, letter case or link [3].
  - A page copied for a run is never an answer; it is found where it came from [2].
  - Waiting context updates, the issue's decision records and what each role was given are never read [2].
- Acceptance criteria:
  - Given notes in issue 613, when work on issue 7 searches the same words, then issue 613 does not answer [1] (proven by [4])
  - Given a draft that waits for a person, when the issue's work searches its words, then nothing is found [2] (proven by [5])
  - Given a page copied for a run, when anyone looks it up, then the answer comes from its tier [2] (proven by [6])
  - Must never: a read of another issue's short-term context is answered [1] (proven by [4])
  - Must never: a decision of the issue is found as context [2] (proven by [7])
  - Must never: another spelling, letter case or link reaches a hidden file [3] (proven by [8])
- Example: Issue 7 searches "reset link"; issue 613's old plan holds the words, but the answer comes from Phoenix context.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/context.py:38-40
- [2] code: garura:core/tools/context/context.py:336-348
- [3] code: garura:core/tools/context/context.py:359-362
- [4] test: garura:core/tools/context/test_context.py:111-121
- [5] test: garura:core/tools/context/test_context.py:696-702
- [6] test: garura:core/tools/context/test_context.py:287-294
- [7] test: garura:core/tools/context/test_context.py:939-942
- [8] test: garura:core/tools/context/test_context.py:976-984
