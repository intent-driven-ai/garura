# Feature: Write every test of the work before any of its code

Recommended: R14, from a document

Serves: bi-11   ·   Stage: confirmed - 2026-12-21

## Intent
All the tests of a whole item of the plan are written and seen to fail before any of its code, rather than task by task, so the code is built to the whole of what was asked [1] [2].

## Context
- Who: the test writer writes the tests; the builder writes the code after them [2].
- Depends on: none.
- Read first: bi-11; Write the failing tests first; Build the code from what still fails.
- Out of scope: tidying the code; the order in which the builder writes the code.

## Expectation
- What the person sees and enters: nothing new.
- When it is refused: never.
- What the product keeps: the red result of each test of the item, from before any of its code [3].
- What it sends: nothing.
- Rules:
  - Every test of the item comes before any of its code [1] [4].
  - No code is written until every test of the item has failed on the check's record [3].
  - Today each task's tests come first, task by task [5].
- Acceptance criteria:
  - Given an item of the plan with three tasks, when its tests are written, then every test of all three is written and seen to fail before any code [1] [3]
  - Given one test of the item that has not failed yet, when the builder would start, then no code is written [3]
  - Must never: code of the item is written before every one of its tests failed on the check's record [3]
  - Must never: a test of the item is written after its code [4]
- Example: a clinic's booking holds three tasks; the tests of all three are written and fail, then all their code is built until they pass.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/capability.md:10
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-failing-tests/feature.md:9
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-failing-tests/feature.md:13
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-failing-tests/feature.md:36
- [5] document: garura:core/components/commands/build-work/reference/ice.md:11
