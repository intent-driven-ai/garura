# Feature: Hold a feature fixed once its build has started

Recommended: R12, from a document

Serves: bi-11   ·   Stage: confirmed - 2026-12-21

## Intent
Once the build has started, a feature never changes: a changed feature abandons the work. The design can change, and then the tests and the eval are updated, so the code still answers to what was asked [1].

## Context
- Who: the test writer and the builder of the issue's tasks; the person who changes a feature or the design [1] [2].
- Depends on: none.
- Read first: bi-11; Write the failing tests first; Build the code from what still fails.
- Out of scope: what comes after abandoned work.

## Expectation
- What the person sees and enters: that the work is abandoned, when a feature it builds changed [1].
- When it is refused: never.
- What the product keeps: the work of the issue, abandoned when a feature it builds changes after its build started; the updated tests and eval after a design change [1].
- What it sends: nothing.
- Rules:
  - A feature the work builds is fixed from the start of its build; changing it abandons the work [1].
  - When the design changes, the tests are updated first and a new or changed test is seen to fail, then the code changes until every test passes again [1] [3] [4].
  - When the design changes, the hidden eval is updated too [1]. Today the hidden eval never changes a scenario that is there [5].
  - Only what the change touches changes [6].
- Acceptance criteria:
  - Given a build has started, when a feature it builds changes, then the work is abandoned and nothing more of it is built [1]
  - Given a design update that renames what a test calls, when it is applied, then the test is updated and seen to fail before the code changes [1] [4]
  - Given a design update, when it is applied, then the hidden eval of each feature it touches is updated [1]
  - Must never: a build goes on after a feature it builds changed [1]
  - Must never: the code changes for a design update before its tests were updated and seen to fail [4]
- Example: a shop's checkout is being built; a design change updates the tests and eval; a change to the checkout feature abandons the work.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: answers-c5-2026-12-17.md:1
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/capability.md:26
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-update-tests-and-code/feature.md:4-6
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-update-tests-and-code/feature.md:31-33
- [5] code: garura:core/components/skills/author-hidden-eval/SKILL.md:118
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-update-tests-and-code/feature.md:34
