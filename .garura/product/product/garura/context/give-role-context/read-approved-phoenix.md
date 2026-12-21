# Feature: Read Phoenix context only at its approved version

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
Every lookup reads Phoenix context as it stands at its approved version, so an edit on the machine or a change nobody merged never reaches an agent's decision.

## Context
- Who: the product, for every lookup that reaches Phoenix context (A6) [1].
- Depends on: A6.
- Read first: the capability's rules.
- Out of scope: the first download (fn-download-phoenix-on-first-use); how a rule reaches Phoenix context (C17).

## Expectation
- What the person sees and enters: nothing [1].
- When it is refused:
  - Download Phoenix context > no approved version
- What the product keeps: nothing more; bringing the copy up to date changes only its record of the source, never its own files or branches [2].
- What it sends: with every file or line read, the version: the commit of the approved version [3].
- Rules:
  - The approved version is main of the source by default, and a setting may name another; a change reaches it when a person merges it, outside the tool [1] [4].
  - A copy is brought up to its source once in a request, when a run's page is in no tier; with no answer within 30 seconds it stays as it is [5] [6].
- Acceptance criteria:
  - Given a page changed on a branch nobody merged, when a lookup searches its words, then nothing is found [1] (proven by [7])
  - Given a file edited on the machine and not committed, when a lookup searches it, then nothing is found [1] (proven by [7])
  - Given a newer approved version at the source, when the copy is brought up to date, then the approved version moves and the copy's own files do not [2] (proven by [8])
  - Must never: an unmerged change reaches a lookup [1] (proven by [7])
  - Must never: a source that does not answer leaves the copy changed [6] (proven by [9])
- Example: A maintainer drafts a new commit rule in their copy of the shared pages; until it is merged, the builder of issue 12 is still given the approved rule.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/pull.py:8-10
- [2] code: garura:core/tools/context/pull.py:166-170
- [3] code: garura:core/tools/context/pull.py:182-188
- [4] code: garura:core/tools/context/context.py:81-82
- [5] code: garura:core/tools/context/context.py:288-293
- [6] code: garura:core/tools/context/pull.py:35
- [7] test: garura:core/tools/context/test_context.py:399-411
- [8] test: garura:core/tools/context/test_pull.py:68-75
- [9] test: garura:core/tools/context/test_pull.py:77-80
