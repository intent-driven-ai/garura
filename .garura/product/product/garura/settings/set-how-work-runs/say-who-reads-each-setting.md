# Feature: Say who reads each setting, and fail a setting nobody reads

Recommended: R61, from a document

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
One list says what each setting means and who reads it, and a check fails a setting nobody reads, so no setting is wrong in silence [1] [2].

## Context
- Who: a team lead, who edits the project's settings of Garura; Garura's maintainer, for Garura's own settings (A9) [1].
- Depends on: A9.
- Read first: bi-34; fn-refuse-unknown-setting.
- Out of scope: a setting or value Garura does not know (fn-refuse-unknown-setting).

## Expectation
- What the person sees and enters: one list; for each setting, what it means and the command or tool that reads it [1].
- When it is refused:
  - Check who reads each setting > a setting nobody reads
- What the product keeps: the list, for Garura's source and for each project [1].
- What it sends: nothing beyond the check's result.
- Rules:
  - The check runs on Garura's source and on each project that has Garura [1].
  - A setting of a command that no longer exists fails, as one nobody reads [1].
  - Today a setting Garura does not know stops a run, and nothing names who reads a setting it knows [3].
- Acceptance criteria:
  - Given a setting the list names, when a person reads the list, then it says what the setting means and who reads it [1]
  - Given a setting nobody reads in a project's settings, when the check runs, then it fails and names that setting [1]
  - Must never: a setting nobody reads passes the check [1] [2]
  - Must never: the check runs on Garura's source alone and skips a project [1]
- Example: a team's settings still hold the stop of a command that was renamed; the check fails and names that line, so the stop the team meant to turn off is not left on.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/settings/capability.md:46
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/settings/capability.md:42
- [3] code: garura:core/components/commands/_shared/settings.py:12
