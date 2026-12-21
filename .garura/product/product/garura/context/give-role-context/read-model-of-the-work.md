# Feature: Read the project's context and the model of the product the work is on

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
The project's context is its context folder, then the model of the product the work is on, so several products never mix.

## Context
- Who: an agent at work, a person at a terminal or a command's script (A5, A6) [1].
- Depends on: A5, A6.
- Read first: the capability's rules.
- Out of scope: the project's settings, typed-in evidence and a defect's report, which are never context [2].

## Expectation
- What the person sees and enters: the product, when the work names one: lower-case letters, digits and dashes, at most 40 [3] [4].
- When it is refused:
  - Find or search the tiers > a tier out of reach
- What the product keeps: nothing [1].
- What it sends: lines and files of the project's context folder first, then of the product model [1].
- Rules:
  - The product is the one the request names, else the one the issue's run kept, else the only product the repository holds; with several and none known, no product model is read [3].
  - A model kept directly in the product folder, as before several products, is read where it is [3].
  - The decision records read are that product's; no context folder lies outside the project [5] [6].
- Acceptance criteria:
  - Given words in the context folder and in the model, when a person searches the project's context, then the folder's line comes first [1] (proven by [7])
  - Given two products and none named or kept, when a person searches, then no product model answers [3] (proven by [8])
  - Given the issue's run kept "shop", when a person searches, then the shop's model answers and the clinic's does not [3] (proven by [8])
  - Must never: the project's settings, typed-in evidence or a defect's report are read as context [2] (proven by [9])
  - Must never: a link out of a context folder is followed [6] (proven by [10])
- Example: Issue 7's run kept "shop"; a search finds the shop's intent, never the clinic's.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/context.py:40-41
- [2] code: garura:core/tools/context/context.py:370-371
- [3] code: garura:core/tools/context/context.py:42-46
- [4] code: garura:core/tools/context/context.py:158
- [5] code: garura:core/tools/context/context.py:92-93
- [6] code: garura:core/tools/context/context.py:220-234
- [7] test: garura:core/tools/context/test_context.py:327-333
- [8] test: garura:core/tools/context/test_context.py:344-361
- [9] test: garura:core/tools/context/test_context.py:335-342
- [10] test: garura:core/tools/context/test_context.py:393-395
