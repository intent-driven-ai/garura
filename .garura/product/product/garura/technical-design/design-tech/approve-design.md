# Feature: Approve the design on one page

Serves: bi-6, bi-7, bi-8   ·   Stage: proposed

## Intent
The person approves the design, the quality bar and the waiting records once, on one page, when the design rests on Phoenix context or beyond or records wait.

## Context
- Who: a tech lead or a developer, typing in the repository [1].
- Depends on: none.
- Read first: bi-6; Accept a record only on a person's yes.
- Out of scope: where the design's context comes from.

## Expectation
- What the person sees and enters: one page, whole [9]: what is built and why, each decision, its record accepted or waiting, every open question in full with its proposed answer, and links to the files [1] [2]. They answer yes, or what to change [1].
- When it is refused:
  - Approve the design > the reply decides nothing
- What the product keeps: the approval; on yes, the design marked approved and the quality bar reviewed, each with the date, the records accepted, and one line in Garura's own notes telling builders to read the bar and never weaken it [1] [3].
- What it sends: nothing.
- Rules:
  - Only a design resting on Phoenix context or beyond needs approval [7].
  - A correction goes to a new tech lead, then the page again [1].
  - With the stop off, nobody is asked and the proposed answers hold [1] [4].
  - The records are named on the page from the run itself, never from the tech lead's words [2].
- Acceptance criteria:
  - Given the work handed in, when the page is made, then it is the same each time [1] (proven by [5])
  - Given an explicit yes, when it is recorded, then the design says approved and the bar reviewed, with the date [3] (proven by [6])
  - Given a design from the project's context, when handed in, then only waiting records are asked about [7] [8]
  - Must never: a design resting on Phoenix context is approved without the person's yes while the stop is on [1] [7] (not proven by a test)
  - Must never: the project's own instructions file changes [3] (not proven by a test)
- Example: a design rests on a web answer; one "yes" accepts two waiting records.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/design-tech/SKILL.md:76-89
- [2] code: garura:core/components/commands/_shared/handoff.py:1151-1168
- [3] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:555-571
- [4] code: garura:core/config.yaml:155-159
- [5] test: garura:core/components/commands/design-tech/scripts/test_run_manifest.py:29-36
- [6] test: garura:core/components/commands/_shared/test_handoff.py:528-551
- [7] person: Q5
- [8] person: Q6
- [9] person: statement-2026-12-28.md:2
