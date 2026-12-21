# Feature: Write the usage guide the hidden eval reaches the work by

Recommended: R11, from a document

Serves: bi-10   ·   Stage: confirmed - 2026-12-21

## Intent
With the build, the builder writes how to reach the built work, so the hidden eval, run later, reaches it without the builder ever seeing the eval [1] [2].

## Context
- Who: the builder writes it; the hidden eval reads it [2] [3].
- Depends on: none.
- Read first: bi-10; Build the tasks of the branch's issue in turn.
- Out of scope: writing or running the eval; judging whether the work is right.

## Expectation
- What the person sees and enters: nothing; the builder writes the guide as part of the build [2].
- When it is refused: never.
- What the product keeps: the usage guide: the kind of surface, how to reach it, and the steps a person takes there for each built feature, with the real names of what the build made [4].
- What it sends: nothing.
- Rules:
  - One guide for each slice of work; each built part adds its own part, and a part already there changes only when what it describes changed [5] [6].
  - The guide says how to use the work, never whether it works: no test result and no expected result [6].
  - The builder never reads the eval while it writes the guide [3] [6].
  - Today nothing writes a usage guide [7].
- Acceptance criteria:
  - Given work on a command line with two features built, when the guide is written, then it names the command, how a person runs it and the steps for each feature [4]
  - Given a third feature built later, when the guide is updated, then its part is added and the parts already there are unchanged [6]
  - Must never: the builder reads the eval while it writes the guide [3]
  - Must never: the guide holds a test result or an expected result [6]
- Example: a clinic's booking is built on a browser page; the guide names the page's address and the steps to book a visit, and the eval follows them.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/capability.md:25
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-usage-guide/feature.md:4-5
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-usage-guide/feature.md:13
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-usage-guide/feature.md:7-10
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-usage-guide/feature.md:11-12
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-usage-guide/feature.md:25-29
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-usage-guide/feature.md:16
