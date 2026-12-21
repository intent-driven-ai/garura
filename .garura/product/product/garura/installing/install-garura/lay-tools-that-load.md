# Feature: Lay the tools, and stop when one does not load

Serves: bi-26   ·   Stage: confirmed - 2026-12-21

## Intent
Every tool of the version but the context tool is laid with its packages and loaded once, and one that does not load stops the install by name.

## Context
- Who: the product, for the person who installs [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the context tool (fn-lay-context-system).

## Expectation
- What the person sees and enters: the tools laid, then "each one loads", or the stop that names the tool [1].
- When it is refused:
  - Lay the tools > a tool does not load
- What the product keeps: each tool's folder, in the install record; an ignore rule that keeps the tools' packages and caches out of the project's history [2].
- What it sends: nothing.
- Rules:
  - A tool's packages come with the version when it has them, else they are fetched [3] (proven by [4] [5]).
  - A tool the rewrite removed, its tests and its caches are never laid [6] (proven by [7] [8]).
  - A re-install replaces each tool whole and takes out one that left the version [2] (proven by [9]).
  - The admin tool writes its record before it stops; the public installer stops at once, see D19 [10] [11] (proven by [12]).
- Acceptance criteria:
  - Given a tool without its packages, when Garura is installed, then it gets them and loads [3] (proven by [4])
  - Given a tool that does not load, when Garura is installed, then the install stops and names it [1] (proven by [13])
  - Given a tool that left the version, when Garura is installed again, then it is taken out [2] (proven by [9])
  - Must never: a tool the rewrite removed is laid [6] (proven by [7])
  - Must never: a tool's tests are laid [6] (proven by [8])
- Example: the linter's packages are missing from the download; the install fetches them, loads the linter, and says each tool loads.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/scripts/tools_system.py:186-197
- [2] code: garura:core/components/plays/install-garura/scripts/tools_system.py:25-29
- [3] code: garura:core/components/plays/install-garura/scripts/tools_system.py:17-23
- [4] test: garura:core/components/plays/install-garura/scripts/test_install.py:1383-1394
- [5] test: garura:core/components/plays/install-garura/scripts/test_install.py:1400-1408
- [6] code: garura:core/components/plays/install-garura/scripts/tools_system.py:11-15
- [7] test: garura:core/components/plays/install-garura/scripts/test_install.py:1472-1493
- [8] test: garura:core/components/plays/install-garura/scripts/test_install.py:1274-1285
- [9] test: garura:core/components/plays/install-garura/scripts/test_install.py:1286-1308
- [10] code: garura:core/components/plays/install-garura/scripts/install.py:495-498
- [11] code: garura:installer/install.sh:346-353
- [12] test: garura:core/components/plays/install-garura/scripts/test_install.py:1451-1463
- [13] test: garura:core/components/plays/install-garura/scripts/test_install.py:1436-1450
