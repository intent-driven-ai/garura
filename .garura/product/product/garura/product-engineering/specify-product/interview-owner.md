# Feature: Interview the owner when the input is thin

Serves: bi-38   ·   Stage: confirmed - 2026-12-28

## Intent
When the input cannot name the user, the need and a measure of success, or names only an idea, the owner answers one question at a time, or picks among options, until they say yes to a restatement or a one-page brief that the model is then written from [1].

## Context
- Who: a product owner at the keyboard [2].
- Depends on: none.
- Read first: bi-38; Write the model from a brief.
- Out of scope: writing the model, which starts only after the owner's yes.

## Expectation
- What the person sees and enters:
  - In the interview: one question a page, with the product's guess and what it rests on; they type an answer [3] [4]. Typing --interview starts it whatever the input holds [4] [5].
  - With an idea: first the variations, then the directions, then the one-pager, each on its own page; they pick each time [6] [7].
- When it is refused:
  - Answer a page > the reply decides nothing
- What the product keeps: the questions, answers and restatement, as a source [4]; the one-pager, as a source of the model [6].
- What it sends: the restatement in their words: Outcome, User, Why now, Success, Constraint, Out of scope [4]; each set of options, with the one the product would take and why [7].
- Rules:

  **The interview**
  - The restatement is five to eight lines; only an explicit yes goes on [4].
  - A best-practice answer is followed by: what would you pick if nobody would ever ask you to defend it [4].
  - Asking stops when the next three answers can be predicted [4].

  **From an idea to a one-pager**
  - It starts when the input names a solution or a concept and leaves open which shape it should take [6].
  - Five to eight variations, each through a named lens; then two or three directions; then one page with the problem, the direction, the assumptions, the smallest useful scope and what is not done [8].
- Acceptance criteria:

  **The interview**
  - Given --interview, when the run starts, then one question with its guess is shown and the run waits [5] (proven by [9])
  - Given an answer, when it is recorded, then the interview goes on with it [5] (proven by [9])
  - Given the last page turned off, when interviewing, then the questions are still asked [5] (proven by [10])
  - Must never: two interview questions on one page [3] (not proven by a test)
  - Must never: a page of the model is written before the restatement's yes [4] (not proven by a test)

  **From an idea to a one-pager**
  - Given an idea such as "an app that ...", when the run starts, then the owner is shown the variations before anything else [6] (not proven by a test)
  - Given the owner's yes to the one-pager, when the model is written, then it is written from the one-pager [6] (not proven by a test)
  - Must never: a page of the model is written before the owner's yes to the one-pager [6] (not proven by a test)
  - Must never: more than eight variations are shown [8] (not proven by a test)
- Example: a founder types "an app for my bakery"; the first question asks who orders, guessing "regular customers". An owner who types "what if our shop rented tools" picks the variation of weekend hire, then the direction for neighbours, and says yes to its one-pager.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:5
- [2] document: garura:core/components/commands/specify-product/reference/ice.md:23
- [3] code: garura:core/components/commands/specify-product/reference/asking.md:5-9
- [4] code: garura:core/components/agents/product-manager.md:45-57
- [5] code: garura:core/components/commands/specify-product/SKILL.md:44-56
- [6] code: garura:core/components/agents/product-manager.md:48-61
- [7] code: garura:core/components/commands/specify-product/reference/asking.md:10-13
- [8] code: garura:core/components/skills/propose-intent-options/SKILL.md:3
- [9] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:142-159
- [10] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:214-222
