# Feature: Download Phoenix context the first time it is needed

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
The first command on a machine that needs Phoenix context downloads it whole to its place, so no person sets it up, and a download cut off never looks like Phoenix context.

## Context
- Who: the product, for whoever's lookup first needs Phoenix context, with the machine's own access (A6) [1].
- Depends on: A6.
- Read first: the capability's rules.
- Out of scope: bringing a copy up to date (fn-read-approved-phoenix).

## Expectation
- What the person sees and enters: nothing; a line on the screen when the repository's other name answered [2].
- When it is refused:
  - Download Phoenix context > it failed
  - Download Phoenix context > no approved version
- What the product keeps: the copy of Phoenix context on the machine, one for every project [1] [3].
- What it sends: nothing.
- Rules:
  - A download takes at most 600 seconds, then stops with every process it started, and never waits for a password [4].
  - It is made beside its place and moved in whole; two first runs at once keep one copy [1].
  - When the address does not answer, the repository's earlier name is asked; a copy under the folder's earlier name is used where it is [5].
- Acceptance criteria:
  - Given no copy on the machine, when a search needs Phoenix context, then it is downloaded and answers [1] (proven by [6])
  - Given a source that does not exist, when a lookup needs it, then it is refused and nothing is left in the folder [1] (proven by [7])
  - Given a source that never answers, when a lookup needs it, then it stops at its time limit with its helpers [4] (proven by [8])
  - Must never: half a download is left in Phoenix context's place [1] (proven by [7])
  - Must never: a machine with the copy under its earlier name downloads a second one [5] (proven by [9])
- Example: A developer's first command on a new laptop downloads the shared pages; the next project there uses that copy.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/pull.py:139-163
- [2] code: garura:core/tools/context/pull.py:133-136
- [3] code: garura:core/tools/context/context.py:69-71
- [4] code: garura:core/tools/context/pull.py:34
- [5] code: garura:core/tools/context/pull.py:105-130
- [6] test: garura:core/tools/context/test_context.py:473-479
- [7] test: garura:core/tools/context/test_context.py:481-486
- [8] test: garura:core/tools/context/test_context.py:488-504
- [9] test: garura:core/tools/context/test_context.py:536-544
