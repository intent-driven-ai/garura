# Feature: Write one capability from its code

Serves: bi-38   ·   Stage: proposed

## Intent
Each approved capability is written by a new author, every claim citing its test, code or document line at a recorded commit, and its questions asked once, on its own page.

## Context
- Who: the product writes; a product owner answers [1].
- Depends on: none.
- Read first: Map what an existing product does.
- Out of scope: the last page of the whole model.

## Expectation
- What the person sees and enters: one page for the capability: what it approves, how many criteria a test proves, the suspected defects, and its open questions with proposed answers [2]. They type yes, or answer a question otherwise [1].
- When it is refused:
  - Write a capability from code > the check still fails after its one round of fixes
  - Answer a page > a question that is not on the page
- What the product keeps: each page's sources by kind, with file and line, and the commit of each repository it cites [3].
- What it sends: nothing.
- Rules:
  - Code and document agree: cite both; only code: one question, features or accidents; only a document: asked for, not built; they disagree: a question proposing today's code; code that looks wrong: a suspected defect, as it behaves; unclear: asked, never guessed [4].
  - All features of one capability stand on one page [11].
  - Each criterion notes the test that proves it, or none; a missing test is never a failure [3].
- Acceptance criteria:
  - Given a claim with no source, when the check runs, then it fails [3] (proven by [5])
  - Given a rule only a document says, stated as built, when the check runs, then it fails [3] (proven by [6])
  - Given a page that records no commit, when the check runs, then it fails [3] (proven by [7])
  - Must never: a suspected defect is written as fixed [3] (proven by [8])
  - Must never: an author that handed in its work is woken for the next capability [9] (proven by [10])
- Example: a shop's refund rule stands in a document only; the README lists it as asked for, not built.

## Sources
- Checked against: garura 025280d38acb23c0ac5fc551b6cdb2e9e61ebd1e
- [1] code: garura:core/components/commands/specify-product/SKILL.md:72-75
- [2] code: garura:core/components/commands/specify-product/scripts/from_code.py:455-495
- [3] code: garura:core/components/commands/specify-product/scripts/check_product_model.py:58-70
- [4] code: garura:core/components/skills/author-product-spec/reference/from-code.md:50-64
- [5] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:227-229
- [6] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:250-254
- [7] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:285-287
- [8] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:260-264
- [9] code: garura:core/components/commands/specify-product/scripts/from_code.py:13-21
- [10] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:408-428
- [11] person: statement-2026-12-28.md:11
