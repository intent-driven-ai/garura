# Feature: Hold the coding tool's own memory for a project to a written rule

Recommended: R52, from a document

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
What agents decide from stays inside context: the coding tool's own memory for a project holds only what a written rule allows [1] [2].

## Context
- Who: the product owner, who keeps, moves or deletes each note [3].
- Depends on: none.
- Read first: bi-29; the capability's rules.
- Out of scope: the machine-wide copy of all context; the rules files every session reads; moving a page up a tier [4].

## Expectation
- What the person sees and enters: each note of the coding tool's memory for the project, with what it says and why it was saved; the owner's word on each: keep, move into the repository, or delete [3].
- When it is refused: never.
- What the product keeps: the written rule of what may go into that memory and what must go into the repository [3].
- What it sends: nothing.
- Rules:
  - The coding tool's own memory does not learn what is being built [5].
  - Today that memory is kept outside the repository, and some notes say how the product is built [6].
- Acceptance criteria:
  - Given every note of that memory, when they are reviewed, then each is listed with what it says and why it was saved, and the owner has kept, moved or deleted it [7]
  - Given the rule is written, when the coding tool is about to save a note on how the product is built, then the note goes into the repository instead [7]
  - Must never: a note on how the product is built stays in that memory once the rule is written [5]
  - Must never: a note is moved or deleted without the owner's word [3]
- Example: In a bank's payments service, that memory holds a note on how the bank's commands are built; the owner moves it into the repository and deletes the note [8].

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/capability.md:46
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-decide-inside-memory/feature.md:4
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-decide-inside-memory/feature.md:14
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-decide-inside-memory/feature.md:47-51
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-decide-inside-memory/feature.md:33
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-decide-inside-memory/feature.md:7
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-decide-inside-memory/feature.md:42-43
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-decide-inside-memory/feature.md:17
