# Feature: Set how deep the commands work

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
A team sets one depth for the project, and every check it has not set itself follows it, so one word chooses how much each run does.

## Context
- Who: a team lead, who edits the project's settings of Garura in the repository; no sign-in [1].
- Depends on: A9.
- Read first: bi-34; the rules of this capability.
- Out of scope: a depth for one run (fn-pick-depth-for-one-run); setting one check on its own (fn-set-one-check).

## Expectation
- What the person sees and enters: one line, light, standard or deep, in the project's settings [1].
- When it is refused:
  - Set the depth > a level it does not know
- What the product keeps: the depth, in the project's settings of Garura [1].
- What it sends: nothing; each run names the depth and where it came from (fn-say-what-settings-do).
- Rules:
  - With no depth set, the depth is standard [2].
  - Each check on auto, or not written, takes the value the capability's table gives at that depth [3] [4].
  - quality-guard is on at every depth, and is changed only by setting it [3].
- Acceptance criteria:
  - Given the depth light and no check set, when a run of /build-work is decided, then the test writer is "same" and the quality bar "basic" [3] (proven by [5])
  - Given no depth in the settings and none typed, when a run is decided, then it works at standard [2] (proven by [6])
  - Given the depth deep, when a run of /review-work is decided, then it has 4 code reviewers and evidence "full" [3] (proven by [5])
  - Must never: a check on auto takes a value other than the one the table gives at the depth [3] (proven by [5])
  - Must never: a depth it does not know, such as "quick", runs at any depth [7] (proven by [6])
- Example: a team building an internal tool sets the depth to light; its next /review-work starts one code reviewer, and keeps no run record.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/config.yaml:48-57
- [2] code: garura:core/components/commands/_shared/depth.py:8-11
- [3] code: garura:core/components/commands/_shared/settings.py:33-45
- [4] document: garura:docs/adr/078-how-much-a-run-checks-and-writes-down-is-a-setting.md:26-37
- [5] test: garura:core/components/commands/_shared/test_settings.py:53-59
- [6] test: garura:core/components/commands/_shared/test_depth.py:84-98
- [7] code: garura:core/components/commands/_shared/settings.py:154-158
