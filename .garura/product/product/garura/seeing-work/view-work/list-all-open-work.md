# Feature: List all the open work

Serves: bi-48   ·   Stage: confirmed - 2026-12-28

## Intent
One table lists every open issue that has a branch or a plan, with its open tasks, its last run and its next command, for the whole repository or for one product, and leaves out every closed one [1] [2].

## Context
- Who: anyone on the team who types /view-work all, or /view-work with a product's name [2] [3].
- Depends on: A2, Q13.
- Read first: bi-48; the capability's rules; Show where an issue stands and which command comes next.
- Out of scope: issues with neither a branch nor a plan; with a product named, the issues of the other products.

## Expectation
- What the person sees and enters:
  - A table with the issue's number, its title, its open tasks or "no plan", the last command run and when or "none", and the next command or "nothing left" [4].
  - With a product's name, as /view-work argus, the same table for that product only; the view of one issue shows "Product: <name>" under its title [3] [5].
  - With nothing open, one sentence and each note [6].
- When it is refused:
  - See all open work > nothing open
  - See one product's open work > nothing open for it
  - Read the tracker > cannot be reached
- What the product keeps: nothing; it reads the product remembered for each issue, as DATA.md names it [7].
- What it sends: nothing.
- Rules:

  **Every open issue**
  - An issue is in the table when a branch named with its number, here or on the remote, or the plan here, holds it [8] [9] (proven by [10]).
  - Which issues are open comes from one list of the tracker's open issues; a closed one, or one the tracker does not hold, is left out [11] (proven by [10]).
  - Each row is the same view as the issue's own, read from its branch [12].
  - An empty table ends the run well, as a printed sentence that names /shape-work [13] [14] (proven by [15]).
  - With the tracker down every branch and plan is listed, with the note, because no list of open issues could be read, so an issue closed since may be listed (Q13) [16] (proven by [17]).

  **One product only**
  - An issue is listed only when the product remembered for it is the one named [18] [7] (proven by [19]).
  - An issue with no product remembered is in no product's list [7].
- Acceptance criteria:

  **Every open issue**
  - Given #42 with a plan and a build run, when the person types /view-work all, then its row reads "#42, Book a visit, 1, build-work (20261210-0900), /build-work" [4] (proven by [10])
  - Given the branch fix/44-typo with no plan, when listed, then #44 shows "no plan" and /shape-work [8] (proven by [10])
  - Given the branch of #45 and #45 closed, when listed, then #45 is not in the table [11] (proven by [10])
  - Given no open issue with a branch or a plan, when the person types /view-work all, then the sentence says so [14] (proven by [15])
  - Given the tracker down, when the person types /view-work all, then #42 is listed with the note [16] (proven by [17])
  - Must never: a closed issue is listed while the tracker's list was read [11] (proven by [10])
  - Must never: an open issue with a branch or a plan is left out [8] (proven by [10])
  - Must never: an empty list prints a blank screen or ends as an error [13] (proven by [15])
  - Must never: the run stops because the tracker is down [16] (proven by [17])

  **One product only**
  - Given #42 kept for argus and #43 for garura, when the person types /view-work argus, then only #42 is listed [18] (proven by [19])
  - Given #43 kept for garura, when the person types /view-work #43, then the view shows "Product: garura" [5] (proven by [19])
  - Given no open issue kept for shop, when the person types /view-work shop, then the sentence of nothing open for it shows [14] (proven by [19])
  - Must never: an issue of another product is listed [18] (proven by [19])
  - Must never: an issue with no product remembered is listed under a product [7] (not proven by a test)
- Example: Ravi types /view-work all; #42, #43 and #44 are listed, and #45, closed, is not. He types /view-work argus; #42 is listed, and #43, kept for garura, is not. Later the tracker is down: #42 still shows, "(title not read)", one open task, and the note.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-8-to-13.md:10
- [2] document: garura:core/components/commands/view-work/reference/ice.md:41
- [3] code: garura:core/components/commands/view-work/SKILL.md:19
- [4] code: garura:core/components/commands/view-work/scripts/view.py:593-605
- [5] code: garura:core/components/commands/view-work/scripts/view.py:551
- [6] code: garura:core/components/commands/view-work/SKILL.md:58-61
- [7] code: garura:core/components/commands/_shared/places.py:150-159
- [8] code: garura:core/components/commands/view-work/scripts/view.py:502-506
- [9] code: garura:core/components/commands/view-work/scripts/view.py:259-276
- [10] test: garura:core/components/commands/view-work/scripts/test_view.py:408-424
- [11] code: garura:core/components/commands/view-work/scripts/view.py:511-518
- [12] code: garura:core/components/commands/view-work/scripts/view.py:519-522
- [13] code: garura:core/components/commands/view-work/scripts/view.py:34
- [14] code: garura:core/components/commands/view-work/scripts/view.py:525-528
- [15] test: garura:core/components/commands/view-work/scripts/test_view.py:452-456
- [16] code: garura:core/components/commands/view-work/scripts/view.py:511-521
- [17] test: garura:core/components/commands/view-work/scripts/test_view.py:426-433
- [18] code: garura:core/components/commands/view-work/scripts/view.py:519-520
- [19] test: garura:core/components/commands/view-work/scripts/test_view.py:435-450
