# Feature: Keep the person's settings and add only what they lack

Serves: bi-27   ·   Stage: confirmed - 2026-12-21

## Intent
An install over existing settings changes nothing the person wrote and adds only each setting they lack, with its comment and its default.

## Context
- Who: the product, for the person who installs [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: a setting that names a renamed part (R46).

## Expectation
- What the person sees and enters: "config: kept yours, and added with their defaults: <names>", or "config: kept existing" [2]. With the admin tool they may ask for the settings to be written new [3].
- When it is refused: nothing is refused.
- What the product keeps: the settings [1].
- What it sends: nothing.
- Rules:
  - The settings added are where Garura keeps its work, the depth, the evidence, the checks, the screen flows, and the model of each step of each role that thinks, opus by default [1] [4].
  - An older setting of where issues live becomes the one tracker setting with the value it gave; "none" becomes local [1] (proven by [5]).
  - A setting written on one line is left as it is, and the file keeps its line endings [1] [2] (proven by [6] [7]).
  - The public installer's upgrade also writes Garura's new settings beside them, to compare [8].
- Acceptance criteria:
  - Given settings a person wrote, when Garura is installed twice, then every line they wrote is there and each new setting is there once [1] (proven by [9] [10])
  - Given an older tracker setting, when Garura is installed, then the one tracker setting holds its value [1] (proven by [5])
  - Must never: a value a person set changes [1] (proven by [10])
  - Must never: a model of the settings is written into a command [11] (proven by [12])
- Example: Ravi's settings turn the review stop on; after the upgrade it is still on, and the evidence setting is added with its default.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/scripts/config_system.py:7-14
- [2] code: garura:core/components/plays/install-garura/scripts/config_system.py:173-185
- [3] code: garura:core/components/plays/install-garura/scripts/install.py:313-320
- [4] code: garura:core/components/plays/install-garura/scripts/config_system.py:34-39
- [5] test: garura:core/components/plays/install-garura/scripts/test_install.py:279-301
- [6] test: garura:core/components/plays/install-garura/scripts/test_install.py:333-339
- [7] test: garura:core/components/plays/install-garura/scripts/test_install.py:307-317
- [8] code: garura:installer/install.sh:577-583
- [9] test: garura:core/components/plays/install-garura/scripts/test_install.py:1569-1581
- [10] test: garura:core/components/plays/install-garura/scripts/test_install.py:318-331
- [11] code: garura:core/components/plays/install-garura/scripts/config_system.py:15-16
- [12] test: garura:core/components/plays/install-garura/scripts/test_install.py:357-370
