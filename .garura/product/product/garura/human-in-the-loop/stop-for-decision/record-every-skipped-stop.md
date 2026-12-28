# Feature: Record every stop that is turned off, whenever evidence is on

Recommended: R56, from a document

Serves: bi-32   ·   Stage: confirmed - 2026-12-21

## Intent
Each stop a team turned off leaves one record in the issue's own folder whenever evidence is on, so nobody loses sight of what no person approved [1] [2] [6].

## Context
- Who: the product, for a command whose switch is off; a person or a later command reads the record [1].
- Depends on: A7.
- Read first: bi-32; fn-go-on-past-skipped-stop; fn-set-command-stop.
- Out of scope: what is owed by other ways past a stop (fn-keep-what-is-owed); the evidence switch itself (fn-keep-evidence-by-one-switch).

## Expectation
- What the person sees and enters: nothing is asked; the command says it skipped the stop [2].
- When it is refused:
  - Skip a stop > the switch is on
- What the product keeps: one record for each skipped stop, in the issue's own folder, with the command, the switch that skipped it and when [1].
- What it sends: nothing.
- Rules:
  - Evidence is one switch for the whole project: on, the skip is recorded with all other evidence; off, no evidence is kept, the skip included [6].
  - Today only the full evidence setting records the skip; at the lighter settings nothing is kept [4] [5].
- Acceptance criteria:
  - Given /review-work off and evidence on, when the review runs, then the issue's folder holds one record of the skipped stop, with the command, the switch and when [1] [6]
  - Given /learn-work off and evidence on, at light, when the run closes, then the skip is recorded [3] [6]
  - Must never: a skipped stop leaves no record while evidence is on, at any depth [6]
  - Must never: a skipped stop is recorded while evidence is off [6]
- Example: In a bank's statements app, a team turns off the stop of /validate-work; next week the lead opens the issue and sees "validate-work: skipped by human.validate-work off, 2026-12-18 10:42".

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/give-every-gate-a-way-past/capability.md:39
- [2] document: garura:core/config.yaml:155
- [3] document: garura:core/components/commands/learn-work/reference/ice.md:43
- [4] code: garura:core/components/commands/_shared/run_check.py:1175-1183
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/give-every-gate-a-way-past/capability.md:47
- [6] person: statement-2026-12-21-c20.md:1
