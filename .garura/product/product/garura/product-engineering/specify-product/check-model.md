# Feature: Check the model before anyone reads it

Serves: bi-1, bi-2, bi-3   ·   Stage: proposed

## Intent
Each time the model is written, a script names every problem at once and one new author puts them right, so nobody reads a model that breaks its rules.

## Context
- Who: the product, on its own, after each pass of the author [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the fresh-eyes review, its own feature.

## Expectation
- What the person sees and enters: nothing while it passes; when it still fails after its round, what fails [2].
- When it is refused:
  - Specify a product > the check still fails after its one round of fixes
- What the product keeps: the check's answer, in the run's folder [3].
- What it sends: every problem, at once, to one new author [1] [2].
- Rules:
  - The label of the criteria is exactly "Acceptance criteria:" on its own line [3].
  - No page, assumption or question has a limit of words [9]; an assumption stands on one line with its basis [3].
- Acceptance criteria:
  - Given a longer label for the criteria, when the check runs, then it fails, naming the page and the label [3] (proven by [4])
  - Given a long page, assumption or open question, when the check runs, then it neither fails nor warns about the length [9] (proven by [5])
  - Given a refusal worded differently on a page, when the check runs, then it fails, and a copy warns [3] (proven by [6])
  - Given the check still failing after one round of fixes, when the author ends, then the run stops and shows what fails [2] (proven by [7])
  - Must never: a second round of fixes in one pass [2] (proven by [7])
  - Must never: a capability page with no Actions table passes [3] (proven by [8])
- Example: a refusal worded on a feature page is named; a new author names the row instead.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/specify-product/SKILL.md:93-98
- [2] code: garura:core/components/commands/_shared/handoff.py:1427-1444
- [3] code: garura:core/components/commands/specify-product/scripts/check_product_model.py:1-55
- [4] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:355-367
- [5] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:563-572
- [6] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:547-552
- [7] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:168-177
- [8] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:410-412
- [9] person: statement-2026-12-28.md:4
