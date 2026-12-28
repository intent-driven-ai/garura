# Feature: Record each hard-to-undo choice

Serves: bi-40   ·   Stage: proposed

## Intent
Each choice that is hard to undo, at most four in a run, is written as one proposed decision record with why, what lost and what it replaces, so the person sees all of it before accepting.

## Context
- Who: the product, as the tech lead [1].
- Depends on: none.
- Read first: bi-7.
- Out of scope: accepting a record, its own feature; a choice cheap to change, which is one line of the design's decisions [2].

## Expectation
- What the person sees and enters: one record for each choice, titled as a statement: why it is needed now, what is chosen with its version and source, what gets harder, each alternative and why it lost, and a part for the person who accepts it when something was found on the way [3].
- When it is refused:
  - Record a hard choice > the record fails its lint
- What the product keeps: the decision record, proposed [3].
- What it sends: nothing.
- Rules:
  - Hard to undo means the platform or language, the primary store, where it runs and sign-in [2].
  - A record takes the next free number, retired ones counted, in the folder of records already there [3] [4].
  - A record names each older one it replaces or amends, in full or in part, and never edits it [3].
  - A record has no limit of words [11] (proven by [9]).
- Acceptance criteria:
  - Given a record with a missing or misplaced part, when it is linted, then each problem is named [6] (proven by [7])
  - Given a new record, when its number is taken, then it is the next free one [4] (proven by [8])
  - Given more than four records linked from the design, when the check runs, then it fails; suspected defect D3 [5] (proven by [9])
  - Must never: a record is written as accepted [1] [3] (proven by [10])
  - Must never: an older record is edited when a new one is drafted [3] (not proven by a test)
- Example: the run records "Keep appointments in one shared store", which replaces an older record in part.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/agents/tech-lead.md:51-66
- [2] code: garura:core/components/skills/author-tech-design/SKILL.md:31-32
- [3] code: garura:core/components/skills/author-decision/SKILL.md:10-67
- [4] code: garura:core/components/skills/author-decision/scripts/adr.py:98-102
- [5] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:459-477
- [6] code: garura:core/components/skills/author-decision/scripts/adr.py:194-244
- [7] test: garura:core/components/skills/author-decision/scripts/test_adr.py:138-169
- [8] test: garura:core/components/skills/author-decision/scripts/test_adr.py:114-137
- [9] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:420-445
- [10] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:554-558
- [11] person: statement-2026-12-28.md:4
