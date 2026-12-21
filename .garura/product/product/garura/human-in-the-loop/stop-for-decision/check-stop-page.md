# Feature: Check the page before the person sees it

Serves: bi-32   ·   Stage: confirmed - 2026-12-21

## Intent
A page a person approves is short, whole and in their words; one that fails its check is never kept.

## Context
- Who: the product, for the command that stops [1].
- Depends on: none.
- Read first: bi-32; the rules of this capability.
- Out of scope: what each command puts on its page (C1 to C13).

## Expectation
- What the person sees and enters: one page, shown exactly as it is, its title saying what they approve; links count by their words [1] [2].
- When it is refused:
  - Check the page of a stop > over 600 words
  - Check the page of a stop > a part missing or blank
  - Check the page of a stop > a question incomplete
  - Check the page of a stop > a question left off
  - Check the page of a stop > a file named first
  - Check the page of a stop > a dead link
- What the product keeps: the page approved at a stop [3].
- What it sends: nothing.
- Rules:
  - A product question has an answer, what it rests on, why it matters and an example; with nothing behind an answer it says "none proposed, because" and why. A technical choice has its own six parts [1].
  - A question only named under "Also open" needs a proposed answer in its file [1].
- Acceptance criteria:
  - Given a whole page, when it is checked, then it is kept and stands until it is changed [1] (proven by [4])
  - Given a first part that names a file, when it is checked, then it is refused [1] (proven by [5])
  - Given an open question neither shown nor named, when it is checked, then it is refused [1] (proven by [6])
  - Must never: a page over 600 words is kept; the older page is taken away [3] (proven by [7])
  - Must never: a question with no proposed answer stands without saying why [1] (proven by [8])
- Example: a plan's page of 640 words is refused and never shown; the command shortens it.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/stop_page.py:33-45
- [2] code: garura:core/components/skills/_shared/asking-a-person.md:77-80
- [3] code: garura:core/components/commands/_shared/stop_page.py:59-61
- [4] test: garura:core/components/commands/_shared/test_stop_page.py:94-99
- [5] test: garura:core/components/commands/_shared/test_stop_page.py:114-115
- [6] test: garura:core/components/commands/_shared/test_stop_page.py:138-145
- [7] test: garura:core/components/commands/_shared/test_stop_page.py:101-104
- [8] test: garura:core/components/commands/_shared/test_stop_page.py:132-136
