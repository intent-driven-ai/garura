# Feature: Send the writing and running of tests to another service

Recommended: R13, from a document

Serves: bi-11   ·   Stage: confirmed - 2026-12-21

## Intent
A setting sends the writing and the running of a project's tests to another model or service, such as another maker's coding agent, apart from the model that builds the code [1] [2].

## Context
- Who: the team sets it once for the project; the test writer and the check of the tests follow it [1] [2].
- Depends on: none.
- Read first: bi-11; Write the failing tests first.
- Out of scope: which model each other part of the work runs on.

## Expectation
- What the person sees and enters: one setting of the project that names the model or service that writes and runs the tests [1] [2].
- When it is refused: never.
- What the product keeps: the test service setting [1].
- What it sends: the work of writing and running the tests, to the model or service the setting names [2] [3].
- Rules:
  - Everything that can be turned on or off lives in the settings [4].
  - The tests are run through a tool, never by an agent's judgment [5].
  - The tests run on that model or service, apart from the model that builds the code [3].
- Acceptance criteria:
  - Given the setting names another service, when a task's tests are written, then that service writes them [2]
  - Given the setting names another service, when the tests are run, then they run there through a tool [3] [5]
  - Must never: the model that builds the code writes the tests the setting sends elsewhere [2]
  - Must never: a pass rests on an agent's word rather than the tool's run [5]
- Example: a team sets the tests to go to another maker's coding agent; a bank's statement task has its tests written and run there, and the code built on the project's own model.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/capability.md:14
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-write-failing-tests/feature.md:11
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/fn-build-code-to-pass/feature.md:10
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/capability.md:13
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/build-work-test-first/capability.md:15
