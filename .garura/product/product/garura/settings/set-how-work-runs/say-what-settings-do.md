# Feature: Say in one line what the run's settings come to

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
Each run says in one plain line its depth and where it came from, what the team set, which parts were raised and what each setting it uses will do.

## Context
- Who: a person who types a command, reading the run in the coding agent [1].
- Depends on: A9.
- Read first: bi-34.
- Out of scope: the run record and the close (C19).

## Expectation
- What the person sees and enters: "Depth: <level>, from <where>.", then "You set ...", "Raised to standard: ..." with why, and "So: ..." with what each setting comes to [1] [2].
- When it is refused:
  - Decide a run's settings > a level it does not know
  - Decide a run's settings > a value it does not know
  - Decide a run's settings > a setting it does not know
- What the product keeps: the run's settings, with the line, in the run [3].
- What it sends: nothing.
- Rules:
  - Only the settings this command uses are named [4].
  - When the team's value also holds for what is risky, the line says so [1].
  - With fresh-review off, the line says the person is the only one who checks the documents [2].
- Acceptance criteria:
  - Given code-reviewers set to 1, when /review-work is decided, then the line holds "You set checks.code-reviewers: 1" [1] (proven by [5])
  - Given light and a risky feature, when a run is decided, then the line holds "Raised to standard" [1] (proven by [6])
  - Given light and /specify-product, when its run is decided, then the line says the person is the only one who checks it [2] (proven by [7])
  - Must never: a setting this command does not use is named in the line [4] (not proven by a test)
  - Must never: a setting this command uses is left without its words [2] (proven by [5])
- Example: "Depth: light, from the config. Raised to standard: task 3 (it touches money). So: one builder writes the tests and the code; for task 3, a separate test writer ..."

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/depth.py:304-312
- [2] code: garura:core/components/commands/_shared/depth.py:76-106
- [3] code: garura:core/components/commands/_shared/depth.py:435-442
- [4] code: garura:core/components/commands/_shared/depth.py:108-119
- [5] test: garura:core/components/commands/_shared/test_settings.py:61-75
- [6] test: garura:core/components/commands/_shared/test_settings.py:82-94
- [7] test: garura:core/components/commands/_shared/test_settings.py:118-124
