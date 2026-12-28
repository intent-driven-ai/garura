# Feature: Name the product a run writes

Serves: bi-38   ·   Stage: confirmed - 2026-12-21

## Intent
Each run writes one named product's model in its own folder, so one repository holds several products' models without mixing them.

## Context
- Who: a product owner at the keyboard [1].
- Depends on: none.
- Read first: Write the model from a brief.
- Out of scope: what the other commands do with the product named.

## Expectation
- What the person sees and enters: a product's name as the first word or after --product, or none [1]. With no product yet, they are asked its name, with the repository's folder name proposed [2].
- When it is refused:
  - Name the product > the name is not a product name
  - Name the product > several products and none named
  - Name the product > the model sits directly in the product place
- What the product keeps: the product chosen for the issue, so later runs of the issue need not be told [2] [3].
- What it sends: nothing.
- Rules:
  - The product is the one named, else the one kept for the issue, else the only one there [3].
  - A name is lower-case letters, digits and hyphens [2].
- Acceptance criteria:
  - Given a new product named, when the run starts, then its folder is made and the model goes there [2] (proven by [4])
  - Given no product yet and none named, when the run starts, then the owner is asked its name, the folder name proposed [2] (proven by [4])
  - Given a product kept for the issue, when a later run names none, then it is that product [3] (proven by [5])
  - Must never: a run with several products and none named writes into one of them [3] (proven by [5])
  - Must never: a folder is made for a name that is not a product name [2] (not proven by a test)
- Example: with a shop and a back office, the owner types the shop's name, and only its model changes.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/specify-product/SKILL.md:34-42
- [2] code: garura:core/components/commands/_shared/run_check.py:388-419
- [3] code: garura:core/components/commands/_shared/places.py:172-189
- [4] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:125-136
- [5] test: garura:core/components/commands/_shared/test_manifest_support.py:661-683
