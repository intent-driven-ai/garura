# Feature: Understand the defect again when the tries run out

Recommended: R17, from a document

Serves: bi-14, bi-11   ·   Stage: confirmed - 2026-12-21

## Intent
When a test still fails after the tries allowed, the defect is understood again from what they showed, its tests updated first and the fix goes on, at most twice before a person sees what was tried [1] [2] [8].

## Context
- Who: the analyst, the test writer and the builder, each in its own part [2].
- Depends on: none.
- Read first: bi-14; Find the root cause of a defect.
- Out of scope: how many tries are allowed.

## Expectation
- What the person sees and enters: nothing, unless the test writer and the builder disagree, or the tries run out after the second new understanding; then each understanding, each changed test and each try's result [2] [8].
- When it is refused: never.
- What the product keeps: the updated understanding, the earlier one with why it changed, and each changed test with its reason [2] [3].
- What it sends: nothing.
- Rules:
  - The tests are updated first, and each new or changed test fails before the builder fixes again; the builder never changes a test [2] [4].
  - A person decides when the two disagree on whether a test matches the report [2] [5].
  - After the second new understanding, when the tries run out, the run stops and shows the person what was tried [8] [9].
  - Today the run stops and asks when the tries run out [6] [7].
- Acceptance criteria:
  - Given a result still failing after the tries allowed, when the fix stops, then the defect is understood again and the fix goes on [1] [4]
  - Given an updated understanding, when a test changes, then it fails before the builder fixes again [4]
  - Given a defect understood again twice, when the tries run out again, then the run stops and shows the person what was tried [8] [9]
  - Must never: the run stops to ask before the defect was understood again twice [1] [8]
  - Must never: the earlier understanding is lost when it is updated [3]
- Example: a visit shows on the wrong day; three tries fail; the cause becomes the time zone, a new test fails; the fix continues.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:12
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-fix-defect-code/feature.md:16-19
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-fix-defect-code/feature.md:57
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-fix-defect-code/feature.md:69
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:95
- [6] code: garura:core/components/commands/fix-work/SKILL.md:95-101
- [7] code: garura:core/components/commands/fix-work/SKILL.md:127-129
- [8] person: Q8
- [9] document: statement-2026-12-17-q8.md:1
