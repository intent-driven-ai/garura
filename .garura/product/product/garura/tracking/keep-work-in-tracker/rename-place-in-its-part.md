# Feature: Rename a place inside its own part of Garura's folder

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A team may give a place of Garura's work another name, but never move it out of its own part of Garura's folder, so every command still finds it.

## Context
- Who: a team lead, who edits the project's settings of Garura; no sign-in (A9) [1].
- Depends on: A9.
- Read first: bi-35; the capability's rules.
- Out of scope: moving work an earlier release left elsewhere (C12).

## Expectation
- What the person sees and enters: a place and its new folder [1]. The places are the product model, the screens, the technical design and the issues, each under its part of Garura's folder, and the five folders inside an issue: specs, evidence, checkpoint, context and review [2].
- When it is refused:
  - Rename a place > a place it does not know
  - Rename a place > outside its part
  - Rename a place > two alike
- What the product keeps: the place's folder, in the project's settings of Garura [1].
- What it sends: nothing.
- Rules:
  - The model, screens and design stay under the product part, and the issues under the project part, never that part itself [3].
  - A place inside an issue is one folder name, with no slash and no leading dot [3].
  - A place not named keeps the layout's own [3].
  - Every command, and every file a command names, follows the new name [4].
- Acceptance criteria:
  - Given the design renamed to .garura/product/architecture, when its path is asked for, then it is there [3] (proven by [5])
  - Given evidence renamed to records, when the hidden eval of issue 3 is asked for, then it is in that issue's records folder [3] (proven by [5])
  - Given the settings Garura's source ships, when the places are read, then they are the layout [1] (proven by [6])
  - Must never: a place is read outside its part of Garura's folder [3] (proven by [5])
  - Must never: two places of an issue share one folder [3] (proven by [5])
- Example: a team calls its design folder architecture; /design-tech writes the design there.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/config.yaml:30-46
- [2] code: garura:core/components/commands/_shared/places.py:4-15
- [3] code: garura:core/components/commands/_shared/settings.py:198-223
- [4] code: garura:core/components/commands/_shared/places.py:202-219
- [5] test: garura:core/components/commands/_shared/test_places.py:60-68
- [6] test: garura:core/components/commands/_shared/test_places.py:54-58
