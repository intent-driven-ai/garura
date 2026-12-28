# Feature: Keep decision records to how the product is built

Recommended: R6, from a document

Serves: bi-40   ·   Stage: confirmed - 2026-12-21

## Intent
Every decision record is reviewed, and what it says about what the product model holds moves into the model, so a record speaks only of how the product is built.

## Context
- Who: the product, as the tech lead, with a person's yes for each change to the model [1].
- Depends on: none.
- Read first: bi-7; Record each hard-to-undo choice.
- Out of scope: accepting or retiring a record; writing a new one.

## Expectation
- What the person sees and enters: each record reviewed, and each part of it that belongs in the product model, named with where it moves [1].
- When it is refused: never.
- What the product keeps: the records, holding only how the product is built; the product model, holding what moved into it [1].
- What it sends: nothing.
- Rules:
  - Every decision record is reviewed [1].
  - What a record says about what the product model holds moves into the model [1].
- Acceptance criteria:
  - Given a record that states what the product must do, when the records are reviewed, then that part is named for the product model [1]
  - Given a record that holds only how the product is built, when the records are reviewed, then it is left as it is [1]
  - Must never: a record is left unreviewed [1]
  - Must never: what a record says about the product model stays only in the record [1]
- Example: a record that chose a sign-in method also says how long a sign-in code lasts; that limit moves to the feature page of sign-in, and the record keeps the method.

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/manage-adrs/capability.md:34
