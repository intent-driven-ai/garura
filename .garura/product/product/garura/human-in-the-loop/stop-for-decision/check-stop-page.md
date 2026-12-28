# Feature: Check the page before the person sees it

Serves: bi-32   ·   Stage: proposed

## Intent
A page a person approves is whole and opens in their words; one that fails its check is never kept.

## Context
- Who: the product, for the command that stops [1].
- Depends on: none.
- Read first: bi-32; the rules of this capability.
- Out of scope: what each command puts on its page (C1 to C13).

## Expectation
- What the person sees and enters: one page, shown exactly as it is, its title saying what they approve [1] [2].
- When it is refused:
  - Check the page of a stop > a part missing or blank
  - Check the page of a stop > a question incomplete
  - Check the page of a stop > a question left off
  - Check the page of a stop > a question only named
  - Check the page of a stop > a file named first
  - Check the page of a stop > a dead link
- What the product keeps: the page approved at a stop [3].
- What it sends: nothing.
- Rules:
  - A product question has an answer, what it rests on, why it matters and an example; with nothing behind an answer it says "none proposed, because" and why. A technical choice has its own six parts [1].
  - Only a question another page asks may be just named, under "Also open" [1] [9].
- Acceptance criteria:
  - Given a whole page, when it is checked, then it is kept and stands until it is changed [1] (proven by [4])
  - Given a first part that names a file, when it is checked, then it is refused [1] (proven by [5])
  - Given an open question neither shown nor asked on another page, when it is checked, then it is refused [1] (proven by [6])
  - Given an older page, when a new one fails, then the older is taken away [3] (proven by [7])
  - Must never: a page is refused or cut for its length [9] (proven by [10])
  - Must never: a question with no proposed answer stands without saying why [1] (proven by [8])
- Example: a 2000-word page is kept whole; one without Q3 is refused.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/_shared/stop_page.py:33-43
- [2] code: garura:core/components/skills/_shared/asking-a-person.md:80-83
- [3] code: garura:core/components/commands/_shared/stop_page.py:64-67
- [4] test: garura:core/components/commands/_shared/test_stop_page.py:95-100
- [5] test: garura:core/components/commands/_shared/test_stop_page.py:153-154
- [6] test: garura:core/components/commands/_shared/test_stop_page.py:177-188
- [7] test: garura:core/components/commands/_shared/test_stop_page.py:140-143
- [8] test: garura:core/components/commands/_shared/test_stop_page.py:171-175
- [9] person: statement-2026-12-28.md:2
- [10] test: garura:core/components/commands/_shared/test_stop_page.py:134-138
