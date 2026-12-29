# Feature: Approve the design on one page

Serves: bi-40   ·   Stage: confirmed - 2026-12-28

## Intent
A script has checked the design, and so has a reviewer with fresh eyes where the project's review setting asks for one, which light does not, before the person approves it, the quality bar and the waiting records once, on one page, when the design rests on Phoenix context or beyond or records wait [1].

## Context
- Who: a tech lead or a developer, typing in the repository [2]; the product, on its own, for the check after each pass of the tech lead [3]; a fresh-eyes reviewer, new each round [4].
- Depends on: none.
- Read first: bi-40; the capability's rules; Record each hard-to-undo choice.
- Out of scope: where the design's context comes from; putting the findings right, which the tech lead does.

## Expectation
- What the person sees and enters:
  - Nothing while the check passes; when it still fails after its round, what fails [5]. Nothing of the review; its findings go to the tech lead [4].
  - One page, whole [6]: what is built and why, each decision, its record accepted or waiting, every open question in full with its proposed answer, and links to the files [2] [7]. They answer yes, or what to change [2].
- When it is refused:
  - Design the build > the check still fails after its one round of fixes
  - Approve the design > the reply decides nothing
- What the product keeps: the check's answer, in the run's folder [8]; the approval; on yes, the design marked approved and the quality bar reviewed, each with the date, the records accepted, and one line in Garura's own notes telling builders to read the bar and never weaken it [2] [9].
- What it sends: every problem the check finds, at once, to one new tech lead [3] [5].
- Rules:

  **The check**
  - The design has no limit of lines or words [10]; interfaces are one table for each capability, and every other choice one line of the decisions [8] [11].
  - Every record the design links is there and proposed or accepted [8].
  - It checks at once what the other features of this capability write [8].

  **The review with fresh eyes**
  - Rounds follow the fresh review setting: none when it is off, one at risky and once, two at twice; at light none, at standard one, at deep two [4] [12] [13].
  - The reviewer gets the design, the quality bar, the records the run changed and the product model, never what the tech lead handed in, the questions or a claim that the design is done [4].
  - It lists a product rule the design breaks or leaves out, an action with no interface or an interface no action needs, a refusal with no code, a choice with no source, an enforced row with no command, a thing with no storage, a part a product owner need not read, what is said twice, and a sentence nobody understands at first reading [14] [15].

  **The yes**
  - Only a design resting on Phoenix context or beyond needs approval [16].
  - A correction goes to a new tech lead, then the page again [2].
  - With the stop off, nobody is asked and the proposed answers hold [2] [17].
  - The records are named on the page from the run itself, never from the tech lead's words [7].
- Acceptance criteria:

  **The check**
  - Given a complete design, when the check runs, then it passes [8] (proven by [18])
  - Given a design of 500 long lines, when the check runs, then it neither fails nor warns about the length [10] (proven by [19])
  - Given a linked record missing or not proposed, when the check runs, then it fails [8] (proven by [20])
  - Given the check still failing after one round, when the tech lead ends, then the run stops and shows what fails [5] (proven by [21])
  - Must never: a second round of fixes in one run [5] (proven by [21])
  - Must never: a file of the product model changes in the run [8] (proven by [22])

  **The review with fresh eyes**
  - Given the command's text, when the review is briefed, then it names the review questions and gives nothing the tech lead handed in [4] (proven by [23])
  - Given findings, when the review ends, then the tech lead puts them right [4] (not proven by a test)
  - Must never: the reviewer is given the tech lead's reasoning or the questions [4] (proven by [23])
  - Must never: more rounds run than the setting says [13] (not proven by a test)

  **The yes**
  - Given the work handed in, when the page is made, then it is the same each time [2] (proven by [24])
  - Given an explicit yes, when it is recorded, then the design says approved and the bar reviewed, with the date [9] (proven by [25])
  - Given a design from the project's context, when handed in, then only waiting records are asked about [16] [26]
  - Must never: a design resting on Phoenix context is approved without the person's yes while the stop is on [2] [16] (not proven by a test)
  - Must never: the project's own instructions file changes [9] (not proven by a test)
- Example: a design with no retry for one action and an exception with no owner gets both named at once, and one new tech lead fixes both. A reviewer then finds a thing the model keeps with no storage, and the tech lead adds its entry. The design rests on a web answer, so the page asks, and one "yes" accepts two waiting records.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:7
- [2] code: garura:core/components/commands/design-tech/SKILL.md:76-89
- [3] code: garura:core/components/commands/design-tech/SKILL.md:60-65
- [4] code: garura:core/components/commands/design-tech/SKILL.md:67-74
- [5] code: garura:core/components/commands/_shared/handoff.py:1430-1447
- [6] person: statement-2026-12-28.md:2
- [7] code: garura:core/components/commands/_shared/handoff.py:1154-1171
- [8] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:1-45
- [9] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:555-571
- [10] person: statement-2026-12-28.md:4
- [11] code: garura:core/components/skills/author-tech-design/SKILL.md:36-37
- [12] code: garura:core/components/commands/_shared/settings.py:51
- [13] code: garura:core/components/commands/design-tech/reference/run.yaml:41-56
- [14] code: garura:core/components/commands/design-tech/reference/review-questions.md:1-7
- [15] person: statement-2026-12-28.md:5
- [16] person: Q5
- [17] code: garura:core/config.yaml:155-159
- [18] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:236-249
- [19] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:409-418
- [20] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:327-333
- [21] test: garura:core/components/commands/design-tech/scripts/test_run_manifest.py:45-53
- [22] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:495-502
- [23] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:530-538
- [24] test: garura:core/components/commands/design-tech/scripts/test_run_manifest.py:29-36
- [25] test: garura:core/components/commands/_shared/test_handoff.py:571-594
- [26] person: Q6
