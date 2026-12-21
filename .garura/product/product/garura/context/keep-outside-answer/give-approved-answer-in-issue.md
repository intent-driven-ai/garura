# Feature: Give an approved answer only in its own issue

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
Once a person approved an answer from outside, a role of the same issue that asks is given it, with where it came from, and no other issue is.

## Context
- Who: an agent at work in the issue, through its request for what its role needs [1].
- Depends on: A5.
- Read first: bi-30; Ask for what the role needs (C14).
- Out of scope: what a role is given otherwise (C14); later issues (fn-keep-answer-for-project).

## Expectation
- What the person sees and enters: nothing; the role asks as it always does [1].
- When it is refused: never.
- What the product keeps: nothing more [2].
- What it sends: the answer as a section of this issue, with its question, its answer, and its addresses, or that no source was opened, or that a person said it [3].
- Rules:
  - Only an answer a person decided, written in this issue's own folder, is given [2].
  - It counts as a decision of the issue: what follows from it says so [4].
  - Only the sentence an answer opens with is taken on; a technology named further down is not [5].
  - Another issue does not find it until it is kept, and may ask again [2] [6].
- Acceptance criteria:
  - Given an approved answer in issue 7, when a role of issue 7 asks, then it is given with its address [3] (proven by [7])
  - Given the same answer, when issue 8 asks, then the question is unanswered [2] (proven by [7])
  - Given an answer that opens by naming a technology, when a role asks, then that technology is taken on [5] (proven by [8])
  - Must never: a technology named only further down is taken on [5] (proven by [8])
  - Must never: the answer is given in another issue before it is kept [2] (proven by [7])
- Example: Issue 7's approved answer says customer data stays in the country; issue 7's builder is given it, and issue 8 finds nothing.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/learning.py:9
- [2] code: garura:core/tools/context/library.py:323-328
- [3] code: garura:core/tools/context/learning.py:40-45
- [4] test: garura:core/tools/context/test_finder.py:380-387
- [5] code: garura:core/tools/context/library.py:317-320
- [6] document: garura:docs/adr/036-approved-answer-lands-in-short-term-memory.md:114
- [7] test: garura:core/tools/context/test_learning.py:309-319
- [8] test: garura:core/tools/context/test_learning.py:346-351
