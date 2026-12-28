# Feature: Refuse a setting or a value Garura does not know

Serves: bi-51   ·   Stage: confirmed - 2026-12-21

## Intent
A mistyped setting, or a value no setting takes, stops the run before any work and names what is allowed.

## Context
- Who: the product, at the start of every run; the person reads the words [1].
- Depends on: A9.
- Read first: bi-51; fn-set-one-check.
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
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/_shared/settings.py:12
- [2] code: garura:core/components/commands/_shared/settings.py:189-199
- [3] code: garura:core/components/commands/_shared/settings.py:209-212
- [4] code: garura:core/components/commands/_shared/depth.py:503-516
- [5] code: garura:core/components/commands/_shared/settings.py:234-240
- [6] code: garura:core/components/commands/_shared/settings.py:63-64
- [7] test: garura:core/components/commands/_shared/test_settings.py:452-455
- [8] test: garura:core/components/commands/_shared/test_settings.py:173-181
- [9] test: garura:core/components/commands/_shared/test_settings.py:164-171
- [10] test: garura:core/components/commands/_shared/test_settings.py:128-137
- [11] code: garura:core/components/commands/_shared/settings.py:183-186
