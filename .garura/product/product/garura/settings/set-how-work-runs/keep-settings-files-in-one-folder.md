# Feature: Keep every other settings file in one folder

Recommended: R62, from a document

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
Every settings file other than the one settings file sits in one folder beside it, while a tool's own settings stay with the tool, so a team finds every setting in one place [1].

## Context
- Who: a team lead, who edits the project's settings of Garura (A9) [1].
- Depends on: A9.
- Read first: bi-34; fn-say-who-reads-each-setting.
- Out of scope: what each setting means (fn-say-who-reads-each-setting).

## Expectation
- What the person sees and enters: the one settings file, and one folder beside it for every other settings file [1].
- When it is refused: never.
- What the product keeps: each other settings file in that folder [1].
- What it sends: nothing.
- Rules:
  - A tool's own settings stay with the tool, and a command's own lookup tables stay with the command [1].
  - Nothing says today where a new settings file goes [2].
- Acceptance criteria:
  - Given a new settings file that is not a tool's own, when it is added, then it sits in the folder beside the one settings file [1]
  - Given a tool's own settings, when Garura is laid, then they stay with the tool [1]
  - Must never: a settings file other than the one settings file and a tool's own sits outside the folder [1]
  - Must never: a tool's own settings are moved into the folder [1]
- Example: a policy learned from a person's answers is kept as its own settings file; it goes into the folder, beside the one settings file.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/settings/capability.md:47
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/settings/capability.md:42
