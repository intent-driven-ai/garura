# Feature: Move an approved answer up to the project's context on a person's yes

Recommended: R33, from a document

Serves: bi-47   ·   Stage: confirmed - 2026-12-21

## Intent
An answer a person approved in one issue's short-term context moves up to the project's context only on a person's yes, so the next issue finds it without anyone copying it by hand [1] [2].

## Context
- Who: a person says yes; the product moves the answer [1] [3].
- Depends on: none.
- Read first: bi-47; Write the approved lessons to the project's context.
- Out of scope: moving anything to Phoenix context; deciding the answer inside the issue; choosing what was learned in use [6].

## Expectation
- What the person sees and enters: the approved answer that waits to move up, and their yes or no, with their words [4].
- When it is refused: never.
- What the product keeps: on a yes, the answer in the project's context, with who said yes and their words; on a no, the no [4].
- What it sends: nothing.
- Rules:
  - Only a person moves an answer up, as its own step outside the work; nothing moves up on its own [3].
  - Until it moves up, another issue does not find the answer, and may ask again [2].
  - Nothing moves from a project to Phoenix context [3].
  - Today keeping an answer for the project moves it up [7] [8], but falls short: it asks no yes of its own, keeps neither who moved it nor their words, records no no, shows no answer that waits to move up, and lets a script keep one [7] [9].
- Acceptance criteria:
  - Given an approved answer in one issue's short-term context, when the product owner says yes to moving it up, then it is in the project's context and the next issue's lookup finds it there [5]
  - Given a person's no, when the answer is offered, then nothing moves and the no is recorded [4] [5]
  - Must never: anything moves up a tier without a person's yes [5]
- Example: In a clinic's booking app, an approved answer on how long a reset link lasts sits in one issue's short-term context; the product owner says yes, and the next issue finds it in the project's context [2].

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:41
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:4-6
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:30-34
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:23-27
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:41-44
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:46-53
- [7] code: garura:core/tools/context/learning.py:124-129
- [8] test: garura:core/tools/context/test_learning.py:353-362
- [9] code: garura:core/tools/context/context.py:25-27
