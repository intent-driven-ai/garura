# Feature: Name a page that is out of date before an agent uses it

Recommended: R50, from a document

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
Before an agent uses a page of context, the page is named when it is out of date or its source changed, so agents decide only from context people trust [1] [2].

## Context
- Who: the product, for an agent about to use a page (A5) [2].
- Depends on: A5.
- Read first: bi-29; the capability's rules.
- Out of scope: the sources of a decision already made; the review of a change to context [3].

## Expectation
- What the person sees and enters: nothing; before use, each page out of date is named, with why [4].
- When it is refused: never.
- What the product keeps: nothing [5].
- What it sends: the name and why, to the agent about to use the page [4].
- Rules:
  - The check changes no page and not how a lookup goes [5].
  - Out of date: the source changed after the page was written, or an index lists a page that is gone; age alone never is (Q18) [6] [10].
  - The agent still reads a named page, with the warning beside it; nothing waits, and only a person changes the page (Q19) [6] [10].
  - Today nothing names a page before its first use [7].
- Acceptance criteria:
  - Given a page whose source changed after it was written, when an agent is about to use it, then the page and its source are named and the agent reads it with the warning [8] [10]
  - Given an index that lists a page that is gone, when the check runs, then it names the row [8]
  - Given an old page whose source has not changed, when an agent is about to use it, then it is not named [10]
  - Must never: the check changes a page of context or the order of the tiers [5]
  - Must never: the agent waits for a person before it reads a named page [10]
- Example: In a clinic's booking app, the page on reset links was written from a security rule that has since changed; the builder's agent reads it with the warning [9] [10].

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-check-memory/feature.md:4
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/capability.md:45
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-check-memory/feature.md:42-43
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-check-memory/feature.md:25
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-check-memory/feature.md:31-32
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-check-memory/feature.md:33-34
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-check-memory/feature.md:8-12
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-check-memory/feature.md:37-39
- [9] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-check-memory/feature.md:15
- [10] person: answers-c15-2026-12-17.md:1-2
