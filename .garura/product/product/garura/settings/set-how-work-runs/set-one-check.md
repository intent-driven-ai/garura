# Feature: Set one check on its own beside the depth

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
A team turns one check up or down without moving the others, and what it set wins over every depth, also for risky work.

## Context
- Who: a team lead, who edits the project's settings of Garura; no sign-in [1].
- Depends on: A9.
- Read first: bi-34; the table of the capability's rules.
- Out of scope: what each check does inside its command (C1 to C11).

## Expectation
- What the person sees and enters: evidence and screen-flows each on a line of its own; each check on its own line under checks, or with its whole name, such as checks.code-reviewers; auto or one of its values [1] [2].
- When it is refused:
  - Set a check > a value it does not know
  - Set a check > a setting it does not know
  - Set a check > checks not one to a line
- What the product keeps: each value set, in the project's settings of Garura [1].
- What it sends: nothing; each run names what the team set (fn-say-what-settings-do).
- Rules:
  - A value set wins over the depth typed or kept, also for each risky part [3] [4].
  - On and off may be written as true, false, yes or no [5].
  - auto, or quality-guard on, counts as not set [6].
  - fresh-review risky reads only the risky features, once; with nothing risky nobody reads them [7].
- Acceptance criteria:
  - Given code-reviewers set to 1 at deep, when a review is decided, then it has one reviewer, "you set it", for every part [3] (proven by [8])
  - Given doubt-check set to once at light, when a build is decided, then it has one doubt check [3] (proven by [9])
  - Given screen-flows written "false", when a run is decided, then it is off [5] (proven by [10])
  - Must never: a value set is changed by the depth or by a risky part [4] (proven by [8])
  - Must never: setting one check moves another [3] (proven by [11])
- Example: a team at light sets screen-flows to designed; /design-ux draws designed pages, while everything else stays light.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/config.yaml:59-114
- [2] code: garura:core/components/commands/_shared/settings.py:175-195
- [3] code: garura:core/components/commands/_shared/depth.py:258-269
- [4] code: garura:core/config.yaml:49-50
- [5] code: garura:core/components/commands/_shared/settings.py:130-132
- [6] code: garura:core/components/commands/_shared/settings.py:141-151
- [7] code: garura:core/components/commands/_shared/depth.py:266-268
- [8] test: garura:core/components/commands/_shared/test_settings.py:61-75
- [9] test: garura:core/components/commands/_shared/test_settings.py:96-105
- [10] test: garura:core/components/commands/_shared/test_settings.py:170-173
- [11] test: garura:core/components/commands/_shared/test_settings.py:137-139
