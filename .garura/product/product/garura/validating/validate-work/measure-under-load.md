# Feature: Measure speed under the load the quality bar names

Recommended: R31, from a document

Serves: bi-22   ·   Stage: confirmed - 2026-12-21

## Intent
When the quality bar names a load, such as a number of people at once, that load is put on the running build in a testing environment and the same numbers are measured under it [1] [2].

## Context
- Who: a performance auditor, never the builder [3].
- Depends on: none.
- Read first: bi-22; Measure speed against the quality bar's numbers.
- Out of scope: speed for one person; setting up the environment; the verdict [5].

## Expectation
- What the person sees and enters: each figure under its load, a pass or a fail, and the conditions [2].
- When it is refused: never.
- What the product keeps: a run under load, as DATA.md names it [2].
- What it sends: the load, to the testing environment only [2] [3].
- Rules:
  - The load comes only from the quality bar; a bar with no load gets none [2] [3].
  - The environment is never resized; when it cannot carry the load, the number is "not measured", never worked out from a smaller load [2] [3].
  - Each run records the load, how long it ran and the environment's size [2] [3].
- Acceptance criteria:
  - Given a bar that names a page time for a number of people at once, when the test runs, then it puts that load on with test accounts and records the figure and the conditions [4]
  - Given an environment too small for the load, when the test is planned, then the number is not measured, with its reason [4]
  - Must never: load reaches production or a system the environment does not hold [3]
- Example: a shop's checkout must load in under 2 s with 500 shoppers at once; the run records 1.6 s, a pass.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-performance/capability.md:7
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-performance/fn-test-under-load/feature.md:4-13
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-performance/fn-test-under-load/feature.md:33-39
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-performance/fn-test-under-load/feature.md:45-49
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/test-performance/fn-test-under-load/feature.md:52-55
