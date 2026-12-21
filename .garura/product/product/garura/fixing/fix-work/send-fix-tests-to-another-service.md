# Feature: Send the writing and running of a fix's tests to another service

Recommended: R18, from a document

Serves: bi-11, bi-14   ·   Stage: confirmed - 2026-12-21

## Intent
The writing and the running of a fix's tests can go to another model or service, through the same setting that sends a task's tests there, apart from the model that fixes the code [1] [2].

## Context
- Who: the team sets it once for the project; the test writer of a fix and the check of its tests follow it [1] [3].
- Depends on: Send the writing and running of tests to another service.
- Read first: bi-11; Show the defect with a test that fails first; Fix the cause inside the named scope.
- Out of scope: which model each other part of the fix runs on.

## Expectation
- What the person sees and enters: the one test service setting a build of a task reads [1].
- When it is refused: never.
- What the product keeps: nothing of its own; it reads the test service setting [1].
- What it sends: the work of writing and running a fix's tests, to the model or service the setting names [2] [3].
- Rules:
  - Everything that can be turned on or off lives in the settings [5].
  - The tests are run through a tool, never by an agent's judgment [4].
  - The tests that prove the defect are written there, apart from the model that fixes the code [3].
  - Today a fix's test writer runs on a model the project names, never another service [6].
- Acceptance criteria:
  - Given the setting names another service, when a fix's tests are written, then that service writes them [1] [3]
  - Given the setting names another service, when a fix's tests are run, then they run there through a tool [2] [4]
  - Must never: a fix reads a test setting of its own, apart from the one a build reads [1]
  - Must never: a pass rests on an agent's word rather than the tool's run [4]
- Example: a team sends tests to another maker's coding agent; a payroll defect has its failing test written and run there, and the fix built on the project's own model.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:15
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-fix-defect-code/feature.md:10
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/fn-write-defect-tests/feature.md:11
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:92
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md:14
- [6] code: garura:core/components/commands/fix-work/SKILL.md:22-25
