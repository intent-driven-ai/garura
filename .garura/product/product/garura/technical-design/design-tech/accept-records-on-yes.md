# Feature: Accept a record only on a person's yes

Serves: bi-40   ·   Stage: confirmed - 2026-12-21

## Intent
A decision record is accepted only on a person's yes, naming them and the date, and every older record it replaces then points to it.

## Context
- Who: a tech lead or a developer [1].
- Depends on: none.
- Read first: bi-7; Record each hard-to-undo choice.
- Out of scope: accepting a record outside a run of the design (R4).

## Expectation
- What the person sees and enters: on the last page, each decision with its record waiting for this yes [2].
- When it is refused:
  - Accept a record > no person is named
  - Accept a record > the record is not proposed
- What the product keeps: the record accepted, with who and the date; each older record's forward pointer; the register of records, written anew [3] [4].
- What it sends: nothing.
- Rules:
  - Every record waits for the last yes, whatever round wrote it, even when the design itself needs no approval [2] [4] [9] [10].
  - With the stop off, nobody is asked and every record stays proposed [1] [2].
  - An older record replaced in part gains one forward pointer, its only edit; one replaced in full is deleted and keeps one line in the register [3] [5].
- Acceptance criteria:
  - Given a proposed record and a person, when it is accepted, then it names them and the date [3] (proven by [6])
  - Given a record that replaces an older one in full, when it is accepted, then the older one is retired and one replaced in part stays [3] (proven by [7])
  - Must never: a record is accepted with no person named, or twice [3] (proven by [6])
  - Must never: a record is accepted while the stop is off [2] (proven by [8])
- Example: the data record and the sign-in record wait as proposed; both are accepted on the last "yes", naming the tech lead and the date.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/design-tech/SKILL.md:76-89
- [2] code: garura:core/components/commands/_shared/handoff.py:1628-1635
- [3] code: garura:core/components/skills/author-decision/scripts/adr.py:299-384
- [4] code: garura:core/components/commands/_shared/handoff.py:1594-1665
- [5] code: garura:core/components/skills/author-decision/scripts/adr.py:172-181
- [6] test: garura:core/components/skills/author-decision/scripts/test_adr.py:265-279
- [7] test: garura:core/components/skills/author-decision/scripts/test_adr.py:250-264
- [8] test: garura:core/components/commands/_shared/test_handoff.py:414-424
- [9] document: answers-c4-q5-2026-12-16.md:1
- [10] person: Q6
