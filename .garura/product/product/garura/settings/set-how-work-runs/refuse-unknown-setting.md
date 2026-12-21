# Feature: Refuse a setting or a value Garura does not know

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
A mistyped setting, or a value no setting takes, stops the run before any work and names what is allowed.

## Context
- Who: the product, at the start of every run; the person reads the words [1].
- Depends on: A9.
- Read first: bi-34; fn-set-one-check.
- Out of scope: the tries, the models, the wake number and the merge style, which refuse nothing.

## Expectation
- What the person sees and enters: the run's words, naming the setting, its value and what it can be, or the nearest name [2] [3].
- When it is refused:
  - Set the depth > a level it does not know
  - Pick a depth for one run > a level it does not know
  - Set a check > a value it does not know
  - Set a check > a setting it does not know
  - Set a check > checks not one to a line
- What the product keeps: nothing; the run does not start [4].
- What it sends: nothing.
- Rules:
  - An unknown value or key is an error, never a default [1].
  - A key with no name near one Garura knows is left alone, so an older config stops nothing [5].
  - "on" for doubt-check and screen-flows, and version 3's evidence block, are read, not refused [6] [11].
- Acceptance criteria:
  - Given evidence set to "sometimes", when a run starts, then it stops and says "it can be auto, off, summary or full" [2] (proven by [7])
  - Given "evidense: off", when a run starts, then it stops and asks "Did you mean evidence?" [3] (proven by [8])
  - Given an older config's review-pr block, when a run starts, then it runs [5] (proven by [8])
  - Must never: a value it does not know is run as a default [1] (proven by [9])
  - Must never: on is offered as an allowed value of doubt-check or screen-flows [6] (proven by [10])
- Example: a team writes "fresh-reviews: once"; /shape-work stops and asks whether they meant checks.fresh-review.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/settings.py:12
- [2] code: garura:core/components/commands/_shared/settings.py:141-151
- [3] code: garura:core/components/commands/_shared/settings.py:161-164
- [4] code: garura:core/components/commands/_shared/depth.py:466-478
- [5] code: garura:core/components/commands/_shared/settings.py:186-192
- [6] code: garura:core/components/commands/_shared/settings.py:46-47
- [7] test: garura:core/components/commands/_shared/test_settings.py:422-425
- [8] test: garura:core/components/commands/_shared/test_settings.py:150-158
- [9] test: garura:core/components/commands/_shared/test_settings.py:141-148
- [10] test: garura:core/components/commands/_shared/test_settings.py:126-135
- [11] code: garura:core/components/commands/_shared/settings.py:135-138
