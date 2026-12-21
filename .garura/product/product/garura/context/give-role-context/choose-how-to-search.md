# Feature: Choose how the finder searches

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
A role chooses how hard the finder looks, from a full look by a model to a quick list with no model, and the answer says which search ran and whether anyone judged it.

## Context
- Who: an agent at work, naming its role; the project's settings set the default (A5) [1].
- Depends on: A5.
- Read first: the capability's rules; fn-ask-for-role-context.
- Out of scope: what is held (fn-see-what-context-offers).

## Expectation
- What the person sees and enters: full, shortlist or quick, or none for the project's default [1]:
  - full: a model looks over everything held and picks what the work needs [2].
  - shortlist: a search by words makes a short list, and a model picks from it [2].
  - quick: the first sections of that list, with no model, so nobody judged them [2].
- When it is refused:
  - Ask for what the role needs > a search other than the three
  - Ask for what the role needs > the finder could not run
- What the product keeps: the search, in what a role was given [3].
- What it sends: the search that ran, and whether a model judged it [3].
- Rules:
  - The caller's choice comes before the project's setting; the default is full [1].
  - Another search for the same request is looked up anew [4].
  - The same words always give the same short list [5].
- Acceptance criteria:
  - Given no search named, when a role asks, then the full search runs and is marked as judged [1] (proven by [6])
  - Given the project's setting at quick, when a role asks, then no model runs and the answer is marked as not judged [3] (proven by [6])
  - Given the setting at quick, when a role names full, then the full search runs [1] (proven by [6])
  - Must never: a search that does not exist runs as another one [2] (proven by [7])
  - Must never: a quick answer calls a question answered because nobody looked [2] (proven by [8])
- Example: The reviewer of issue 40 asks about refunds with quick; three sections come back at once, marked as not judged.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/asking.py:176
- [2] code: garura:core/tools/context/finder.py:31-39
- [3] code: garura:core/tools/context/asking.py:195-200
- [4] code: garura:core/tools/context/asking.py:181-182
- [5] code: garura:core/tools/context/search.py:23
- [6] test: garura:core/tools/context/test_searches.py:57-64
- [7] test: garura:core/tools/context/test_searches.py:66-70
- [8] test: garura:core/tools/context/test_searches.py:159-162
