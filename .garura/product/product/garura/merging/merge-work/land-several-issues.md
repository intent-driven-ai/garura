# Feature: Land several ready issues in one change

Recommended: R25, from a document

Serves: bi-18   ·   Stage: confirmed - 2026-12-21

## Intent
Several ready issues land in one change, one branch, one pull request, one review and one merge, and each stays its own issue and is closed by the merge [1] [2].

## Context
- Who: a developer, who names the ready issues, or takes the ones proposed [2].
- Depends on: none.
- Read first: bi-18; the capability's rules.
- Out of scope: where an issue sits in a plan; opening one change for one issue [6].

## Expectation
- What the person sees and enters: the ready issues to group, or the ones proposed because they touch the same files or area and have no order between them; the designs of all the grouped issues, in one step [2].
- When it is refused: never.
- What the product keeps: the group of issues in one change, as DATA.md names it [3].
- What it sends: one pull request that names every issue in the group [3].
- Rules:
  - Only issues with no order between them are grouped [4].
  - Each commit names one issue, and the commits of each issue stay apart [2] [4].
  - Grouping never moves an issue between plans, slices or epics [2] [4].
  - The one merge closes every issue in the group [4].
  - Today one run lands one issue and closes it [7].
- Acceptance criteria:
  - Given three ready bugs a developer names, when one run lands them, then there is one branch, one pull request and one review, and each bug is closed after the merge [5]
  - Given a grouped change, when its commits are read, then each commit names exactly one of the issues [5]
  - Given two bugs under two stories of a plan, when they land in one change, then each stays under its own story [5]
  - Must never: an issue of the group is left open after the merge [4]
  - Must never: an issue that must come after another is grouped with it [4]
- Example: in a shop's checkout project three small bugs in the payment form land in one change, and the merge closes all three.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/capability.md:19
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-several-issues/feature.md:4-11
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-several-issues/feature.md:23-25
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-several-issues/feature.md:28-31
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-several-issues/feature.md:35-37
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-several-issues/feature.md:40-42
- [7] code: garura:core/components/commands/merge-work/SKILL.md:3
