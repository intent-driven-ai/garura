# Feature: Record each hard-to-undo choice

Serves: bi-40   ·   Stage: confirmed - 2026-12-28

## Intent
Each choice that is hard to undo, at most four in a run, is written as one proposed decision record with why, what lost and what it replaces, and it is accepted only on a person's yes, naming them and the date [1].

## Context
- Who: the product, as the tech lead, writes the records [2]; a tech lead or a developer accepts them [3].
- Depends on: none.
- Read first: bi-40; the capability's rules.
- Out of scope: a choice cheap to change, which is one line of the design's decisions [4]; accepting a record outside a run of the design (R4, rejected).

## Expectation
- What the person sees and enters:
  - One record for each choice, titled as a statement: why it is needed now, what is chosen with its version and source, what gets harder, each alternative and why it lost, and a part for the person who accepts it when something was found on the way [5].
  - On the last page, each decision with its record waiting for this yes [6].
  - R6, approved and not built yet: each record reviewed, and each part of it that belongs in the product model, named with where it moves; a person says yes to each change to the model [7].
- When it is refused:
  - Record a hard choice > the record fails its lint
  - Accept a record > no person is named
  - Accept a record > the record is not proposed
- What the product keeps:
  - The decision record, proposed [5]; on the yes the record accepted, with who and the date, each older record's forward pointer, and the register of records, written anew [8] [9].
  - R6, approved and not built yet: the records, holding only how the product is built; the product model, holding what moved into it [7].
- What it sends: nothing.
- Rules:

  **Writing a record**
  - Hard to undo means the platform or language, the primary store, where it runs and sign-in [4].
  - A record takes the next free number, retired ones counted, in the folder of records already there [5] [10].
  - A record names each older one it replaces or amends, in full or in part, and never edits it [5].
  - A record has no limit of words [11] (proven by [12]).

  **Accepting a record**
  - Every record waits for the last yes, whatever round wrote it, even when the design itself needs no approval [6] [9] [13] [14].
  - With the stop off, nobody is asked and every record stays proposed [3] [6].
  - An older record replaced in part gains one forward pointer, its only edit; one replaced in full is deleted and keeps one line in the register [8] [15].

  **Keeping records to how the product is built**
  - R6, approved and not built yet: Every decision record is reviewed [7].
  - R6, approved and not built yet: What a record says about what the product model holds moves into the model [7].
- Acceptance criteria:

  **Writing a record**
  - Given a record with a missing or misplaced part, when it is linted, then each problem is named [16] (proven by [17])
  - Given a new record, when its number is taken, then it is the next free one [10] (proven by [18])
  - Given more than four records linked from the design, when the check runs, then it fails; suspected defect D3 [19] (proven by [12])
  - Must never: a record is written as accepted [2] [5] (proven by [20])
  - Must never: an older record is edited when a new one is drafted [5] (not proven by a test)

  **Accepting a record**
  - Given a proposed record and a person, when it is accepted, then it names them and the date [8] (proven by [21])
  - Given a record that replaces an older one in full, when it is accepted, then the older one is retired and one replaced in part stays [8] (proven by [22])
  - Must never: a record is accepted with no person named, or twice [8] (proven by [21])
  - Must never: a record is accepted while the stop is off [6] (proven by [23])

  **Keeping records to how the product is built**
  - R6, approved and not built yet: Given a record that states what the product must do, when the records are reviewed, then that part is named for the product model [7] (not proven by a test)
  - R6, approved and not built yet: Given a record that holds only how the product is built, when the records are reviewed, then it is left as it is [7] (not proven by a test)
  - Must never: R6, approved and not built yet: a record is left unreviewed [7] (not proven by a test)
  - Must never: R6, approved and not built yet: what a record says about the product model stays only in the record [7] (not proven by a test)
- Example: the run records "Keep appointments in one shared store", which replaces an older record in part, and a record on sign-in. Both wait as proposed and are accepted on the last "yes", naming the tech lead and the date.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:7
- [2] code: garura:core/components/agents/tech-lead.md:51-66
- [3] code: garura:core/components/commands/design-tech/SKILL.md:76-89
- [4] code: garura:core/components/skills/author-tech-design/SKILL.md:31-32
- [5] code: garura:core/components/skills/author-decision/SKILL.md:10-67
- [6] code: garura:core/components/commands/_shared/handoff.py:1631-1638
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/manage-adrs/capability.md:34
- [8] code: garura:core/components/skills/author-decision/scripts/adr.py:299-384
- [9] code: garura:core/components/commands/_shared/handoff.py:1597-1668
- [10] code: garura:core/components/skills/author-decision/scripts/adr.py:98-102
- [11] person: statement-2026-12-28.md:4
- [12] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:420-445
- [13] person: answers-c4-q5-2026-12-16.md:1
- [14] person: Q6
- [15] code: garura:core/components/skills/author-decision/scripts/adr.py:172-181
- [16] code: garura:core/components/skills/author-decision/scripts/adr.py:194-244
- [17] test: garura:core/components/skills/author-decision/scripts/test_adr.py:138-169
- [18] test: garura:core/components/skills/author-decision/scripts/test_adr.py:114-137
- [19] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:459-477
- [20] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:554-558
- [21] test: garura:core/components/skills/author-decision/scripts/test_adr.py:265-279
- [22] test: garura:core/components/skills/author-decision/scripts/test_adr.py:250-264
- [23] test: garura:core/components/commands/_shared/test_handoff.py:457-467
