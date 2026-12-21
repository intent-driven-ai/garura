# Feature: Trust a pass only when no build read the hidden eval

Recommended: R30, from a document

Serves: bi-10, bi-21   ·   Stage: confirmed - 2026-12-21

## Intent
Before a pass is called, the checks read whether any build was given or read the hidden eval, and a pass is trusted only when none was [1] [2] [3].

## Context
- Who: the product, a script, before it gives the verdict; a person decides on a pass that is not trusted [2].
- Depends on: none.
- Read first: bi-10; bi-21; Give one verdict per lens and overall, by script.
- Out of scope: writing the eval, and the checks that flag a build that read it [5].

## Expectation
- What the person sees and enters: a pass, or a pass with a flag that a person decides on [2].
- When it is refused: never.
- What the product keeps: the flag on a build that read the eval, as DATA.md names it [2].
- What it sends: nothing of its own.
- Rules:
  - Before a pass is called, it reads the check of what each build was given and the flag on each build session that read the eval [2].
  - A pass on a build with a flag is a pass with a flag: it is not trusted, and a person decides on it [2] [3].
  - Today nothing flags a build that read the eval [6].
- Acceptance criteria:
  - Given every scenario passing on a build whose evidence holds a flag for a read of the eval, when the verdict is given, then it is a pass with a flag, not a pass [4]
  - Must never: a pass is trusted on a build that was given or read the hidden eval [1] [3]
- Example: a builder of a clinic's booking page opened the eval's folder; every scenario passes, and the verdict says "pass with a flag" for the product owner to decide.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/capability.md:8
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-run-slice-eval/feature.md:10
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-run-slice-eval/feature.md:37
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-run-slice-eval/feature.md:52
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-run-slice-eval/feature.md:56
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-product-with-evals/fn-run-slice-eval/feature.md:19
