# Feature: Pick another depth for one run

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
A person types a depth after a command, and that run alone works at it, while every check the team set itself still holds.

## Context
- Who: a person who types a command in the coding agent at the project; no sign-in [1].
- Depends on: A9.
- Read first: bi-34; fn-set-depth.
- Out of scope: proving at the close that the person really typed it (C19).

## Expectation
- What the person sees and enters: "--depth light", "--depth standard" or "--depth deep" after any command, once for the run [1] [2].
- When it is refused:
  - Pick a depth for one run > a level it does not know
- What the product keeps: the level typed, in the run of the command, so each later step of the run asks for it again [3].
- What it sends: nothing; the run's line says "from what the person typed" (fn-say-what-settings-do).
- Rules:
  - What the person typed wins over the project's depth, and the project's over standard [3].
  - The typed depth is a preset like the project's: a check the team set still wins [4].
- Acceptance criteria:
  - Given the project at light, when a person types "--depth deep", then the run works at deep, from what the person typed [3] (proven by [5])
  - Given a depth typed at the start of a run, when a later step decides the settings again, then it gets the same depth [3] (proven by [6])
  - Given the project at deep with one code reviewer set, when a person types "--depth standard", then the run has one code reviewer and evidence "summary" [4] (proven by [7])
  - Must never: a level it does not know, such as "fast", runs the command [8] (proven by [9])
  - Must never: the typed depth changes the project's settings [3] (not proven by a test)
- Example: a developer types /build-work --depth deep for a payment change in a project kept at standard; that build gets two doubt checks, and the next one is back at standard.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/build-work/SKILL.md:6
- [2] code: garura:core/config.yaml:54
- [3] code: garura:core/components/commands/_shared/depth.py:8-11
- [4] code: garura:core/components/commands/_shared/settings.py:4-6
- [5] test: garura:core/components/commands/_shared/test_depth.py:84-89
- [6] test: garura:core/components/commands/_shared/test_depth.py:91-93
- [7] test: garura:core/components/commands/_shared/test_settings.py:77-80
- [8] code: garura:core/components/commands/_shared/settings.py:154-158
- [9] test: garura:core/components/commands/_shared/test_depth.py:95-96
