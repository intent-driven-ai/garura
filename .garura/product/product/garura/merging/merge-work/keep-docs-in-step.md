# Feature: Keep the docs and command pages in step with each change

Recommended: R27, from a document

Serves: bi-18   ·   Stage: confirmed - 2026-12-21

## Intent
A change that adds, renames, retires or changes a command brings the docs and command pages that describe it, and a check fails the change while they disagree [1] [2].

## Context
- Who: a developer, who makes the change; the reviewers read the pages with it [2].
- Depends on: none.
- Read first: bi-18; the capability's rules.
- Out of scope: reviewing the docs' words; the lint's other rules; the guides an install lays into a project [6].

## Expectation
- What the person sees and enters: when the check fails, each page and each command that disagree [3].
- When it is refused: never.
- What the product keeps: nothing of its own; the docs and command pages are the project's, changed in the same change [3].
- What it sends: nothing.
- Rules:
  - The pages change in the same change as the command [4].
  - A check holds the names, the set and the count: a page naming a command that does not exist, a command no page names, a count that is not the count there is [2] [4].
  - The check runs with the project's normal lint, not as a separate thing to remember [2] [4].
  - What each changed command does is read in the review, with the change [2] [4].
- Acceptance criteria:
  - Given a change that renames a command, when the lint runs while a docs page still names the old name, then the lint fails and names the page [5]
  - Given a change that adds a command no page names, when the lint runs, then it fails and names the command [5]
  - Given a command page with a count of commands, when a command is retired and the count is not changed, then the lint fails [5]
  - Must never: a change lands while a page names a command that does not exist [4] [5]
  - Must never: a command is added or renamed with no page changed in the same change [4]
- Example: in a team's planning tool a command is retired; the lint fails while its help page still lists it.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/capability.md:21
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-keep-docs-in-step/feature.md:4-12
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-keep-docs-in-step/feature.md:25-26
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-keep-docs-in-step/feature.md:29-32
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-keep-docs-in-step/feature.md:36-38
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-keep-docs-in-step/feature.md:41-43
