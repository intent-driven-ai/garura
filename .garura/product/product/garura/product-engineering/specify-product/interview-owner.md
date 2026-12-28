# Feature: Interview the owner when the input is thin

Serves: bi-38   ·   Stage: confirmed - 2026-12-21

## Intent
When the input cannot name the user, the need and a measure of success, the owner answers one question at a time until they say yes to a restatement of their intent.

## Context
- Who: a product owner at the keyboard [1].
- Depends on: none.
- Read first: bi-1; Write the model from a brief.
- Out of scope: refining an idea.

## Expectation
- What the person sees and enters: one question a page, with the product's guess and what it rests on; they type an answer [2] [3]. Typing --interview starts it whatever the input holds [3] [4].
- When it is refused:
  - Answer a page > the reply decides nothing
- What the product keeps: the questions, answers and restatement, as a source [3].
- What it sends: the restatement in their words: Outcome, User, Why now, Success, Constraint, Out of scope [3].
- Rules:
  - The restatement is five to eight lines; only an explicit yes goes on [3].
  - A best-practice answer is followed by: what would you pick if nobody would ever ask you to defend it [3].
  - Asking stops when the next three answers can be predicted [3].
- Acceptance criteria:
  - Given --interview, when the run starts, then one question with its guess is shown and the run waits [4] (proven by [5])
  - Given an answer, when it is recorded, then the interview goes on with it [4] (proven by [5])
  - Given the last page turned off, when interviewing, then the questions are still asked [4] (proven by [6])
  - Must never: two interview questions on one page [2] (not proven by a test)
  - Must never: a page of the model is written before the restatement's yes [3] (not proven by a test)
- Example: a founder types "an app for my bakery"; the first question asks who orders, guessing "regular customers".

## Sources
- Checked against: garura 025280d38acb23c0ac5fc551b6cdb2e9e61ebd1e
- [1] document: garura:core/components/commands/specify-product/reference/ice.md:26
- [2] code: garura:core/components/commands/specify-product/reference/asking.md:5-9
- [3] code: garura:core/components/agents/product-manager.md:45-57
- [4] code: garura:core/components/commands/specify-product/SKILL.md:43-55
- [5] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:119-136
- [6] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:170-177
