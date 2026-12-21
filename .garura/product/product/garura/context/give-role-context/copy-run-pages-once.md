# Feature: Copy a run's practice pages once at its start

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
A command that lists the pages it must have gets each copied whole into its issue when its run starts, so the run reads copies.

## Context
- Who: a command's script, at the start of its run (A6) [1].
- Depends on: A6.
- Read first: the capability's rules.
- Out of scope: roles that ask for themselves; no command of the eleven lists a page today [2].

## Expectation
- What the person sees and enters: nothing; the command's own list names each page, who reads it and why [1].
- When it is refused:
  - Copy a run's pages > a page the run must have is in no tier
  - Copy a run's pages > a tier out of reach
- What the product keeps: the pages gathered for a run, under _unfiled when there is no issue [3].
- What it sends: each page copied, and each page no tier holds [3].
- Rules:
  - Each page comes whole from the first tier that holds it [4] [5].
  - A page is named missing only after the copy of Phoenix context was brought up to date once [6].
  - A changed source, or a copy changed by hand, is written again [5].
- Acceptance criteria:
  - Given a page the run must have, when the run starts, then it is copied whole with where it came from [3] (proven by [7])
  - Given the project holds its own page of that name, when the run starts, then the project's page is copied [4] (proven by [8])
  - Given a page only in a newer approved version, when the run starts, then Phoenix context is brought up to date and the page is copied [6] (proven by [9])
  - Must never: a tier out of reach is reported as a missing page [6] (proven by [10])
  - Must never: the gathering ends well while a page the run must have is in no tier [1] (proven by [11])
- Example: A run on issue 12 needs the commit rules; the project's own copy is the one copied.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/gather.py:222-238
- [2] code: garura:core/components/commands/specify-product/reference/run.yaml:1-2
- [3] code: garura:core/tools/context/gathered.py:5-9
- [4] code: garura:core/tools/context/context.py:613-623
- [5] code: garura:core/tools/context/gathered.py:11-12
- [6] code: garura:core/tools/context/context.py:608-612
- [7] test: garura:core/tools/context/test_context.py:223-231
- [8] test: garura:core/tools/context/test_context.py:233-241
- [9] test: garura:core/tools/context/test_context.py:635-643
- [10] test: garura:core/tools/context/test_context.py:296-301
- [11] test: garura:core/tools/context/test_context.py:303-312
