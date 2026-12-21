# Feature: Find the tests a defect already has, and why they pass

Recommended: R16, from a document

Serves: bi-14   ·   Stage: confirmed - 2026-12-21

## Intent
Before the cause is named, the tests the project already has for the broken behaviour are found and run, and when they pass while the defect is there, the reason is written down, so the fix knows how the defect got through [1] [2].

## Context
- Who: the one who understands the defect and goes on to write its tests; the product runs the tests [2] [3].
- Depends on: none.
- Read first: bi-14; Find the root cause of a defect.
- Out of scope: the root cause itself, and the new tests that prove the defect.

## Expectation
- What the person sees and enters: nothing.
- When it is refused: never.
- What the product keeps: each test the project already has for the behaviour, whether it passes, and why it passes while the defect is there, in the test writer's part of the analysis [2] [4].
- What it sends: nothing.
- Rules:
  - The tests that exist are found and run on the code as it is, before the cause is named [2] [5].
  - When one passes while the defect is there, the reason is written, for example no test tries that case, or a test expects the wrong result [2].
  - The builder's part names none of these tests [3].
  - Today the analysis holds no tests that already exist [6].
- Acceptance criteria:
  - Given a defect whose behaviour has tests that pass, when it is understood, then each test is named with why it passes while the defect is there [2] [5]
  - Given a defect whose behaviour has no test, when it is understood, then the analysis says no test tries it [2]
  - Must never: the cause is named before the tests that exist were found and run [5]
  - Must never: the builder's part names a test that exists [3]
- Example: a shop's discount code applies twice; its one test passes because it enters the code only once.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:7
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-understand-defect/feature.md:8
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-understand-defect/feature.md:11
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-understand-defect/feature.md:31
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:85
- [6] code: garura:core/components/commands/fix-work/scripts/check_analysis.py:16-36
