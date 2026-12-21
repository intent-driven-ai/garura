# Feature: Check the whole built work against its standards

Recommended: R19, from a document

Serves: bi-16, bi-8   ·   Stage: confirmed - 2026-12-21

## Intent
Once a piece of work is built, the whole of it, not only one change's lines, is checked against the project's standards by a part that is not its builder [1] [2].

## Context
- Who: a reviewer that did not build the work; a developer or a tech lead reads the result [2].
- Depends on: none.
- Read first: bi-16; the capability's rules.
- Out of scope: the tests inside the code, which the build runs [3].

## Expectation
- What the person sees and enters: each standard's result, with how and where it was checked, or why it was not [4].
- When it is refused: never.
- What the product keeps: a check of the whole built work, as DATA.md names it [4].
- What it sends: each finding, to whoever can fix it (R20).
- Rules:
  - It checks engineering standards, security, performance, accessibility on the web, the architecture and rest of the technical design, and maintainability, as the project's context sets them; reliability only where its pass bar names a code check [1] [9].
  - It checks that the decision records and documents the work needs are there and complete [5].
  - A tool runs each check a standard names; an agent judges only the rest [6].
  - Today nothing checks the whole built work [7].
- Acceptance criteria:
  - Given a piece of work whose tasks are all built, when it is checked, then each standard has a result or a reason it was not checked [1] [8]
  - Given five changes that each kept a size limit and together break it, when the whole work is checked, then the break is a finding [2]
  - Given a hard-to-undo choice with no decision record, when the whole work is checked, then the missing record is a finding [5]
  - Must never: a standard no check measured counts as a pass [8]
  - Must never: the builder of the work checks it [2]
- Example: a bank's statements job is built in five tasks; one part is over the size limit and the record of where statements are kept is missing: two findings.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:7
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-check-whole-built-work/feature.md:4-6
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:12
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-check-whole-built-work/feature.md:29
- [5] document: statement-2026-12-17-c7.md:3
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-check-whole-built-work/feature.md:8
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:33
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-check-whole-built-work/feature.md:10
- [9] document: statement-2026-12-17-c7.md:1
