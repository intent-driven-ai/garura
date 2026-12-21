# Feature: Move earlier work into Garura's folder, never changing it

Serves: bi-27   ·   Stage: confirmed - 2026-12-21

## Intent
Work an earlier release wrote at the project's root or in an issue's old folders moves into Garura's folder with its history, and nothing is deleted or changed.

## Context
- Who: the product, for the person who installs [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the model's own shape, its headings and keys (R43).

## Expectation
- What the person sees and enters: each place moved, and each place left with why [1].
- When it is refused:
  - Move earlier work into the layout > its new place is taken
  - Move earlier work into the layout > a record Garura did not write
- What the product keeps: what moved and what stayed, in the install record [2].
- What it sends: nothing.
- Rules:
  - A file under version control moves with its history; other files move plainly [1] (proven by [3] [4]).
  - Decision records move only when each is Garura's; only the plan and the task list leave the old tasks folder [1] (proven by [5] [6]).
  - A model kept directly in the product place moves into a folder named after the repository's folder; loose screens stay when the repository holds several products [7] (proven by [8] [9]).
  - Garura's own source repository is never moved [1] (proven by [10]).
- Acceptance criteria:
  - Given earlier work at the root, when Garura is installed, then each place moves with its history [1] (proven by [3])
  - Given a new place that is there already, when Garura is installed, then the old place stays and is named [1] (proven by [11])
  - Must never: a file is deleted [1] (proven by [3])
  - Must never: what a model says changes [12] (proven by [13])
- Example: Ravi's shop kept its model at the root; after the upgrade it sits in Garura's folder under "shop", with its history.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/scripts/layout_move.py:28-44
- [2] code: garura:core/components/plays/install-garura/scripts/install.py:325-328
- [3] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:114-133
- [4] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:134-139
- [5] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:160-169
- [6] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:175-180
- [7] code: garura:core/components/plays/install-garura/scripts/layout_move.py:22-26
- [8] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:196-219
- [9] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:220-231
- [10] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:232-241
- [11] test: garura:core/components/plays/install-garura/scripts/test_layout_move.py:146-159
- [12] code: garura:core/components/plays/install-garura/scripts/install.py:54-57
- [13] test: garura:core/components/plays/install-garura/scripts/test_install.py:1025-1037
