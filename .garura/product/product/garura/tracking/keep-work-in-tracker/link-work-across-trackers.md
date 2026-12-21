# Feature: Link each piece of work to its intent across trackers

Recommended: R72, from a document

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A project names one tracker for its business intents and another for its work, and each piece of work hangs under the intent it serves by a real link, across the two [1] [2].

## Context
- Who: a team lead, who names the two trackers in the settings; the product, which links the work (A9, A10) [1].
- Depends on: A9, A10.
- Read first: bi-35; fn-choose-where-work-is-kept.
- Out of scope: what the business intents say (C1).

## Expectation
- What the person sees and enters: the tracker of the intents and the tracker of the work, in the settings [1].
- When it is refused:
  - Reach the tracker > the host could not say or refused
- What the product keeps: the trackers of a project; each piece of work with its link to its intent (DATA.md, The trackers of a project) [1].
- What it sends: the link, on the work's tracker [2].
- Rules:
  - The link is the tracker's own parent and child link, never a label [2].
  - Today the settings name one tracker, and an older setting of two is read as the tracker of the work [3].
- Acceptance criteria:
  - Given intents on one tracker and work on another, when a story is filed, then it hangs under its intent [2]
  - Given one tracker named for both, when a story is filed, then it hangs under its intent on that tracker [2]
  - Must never: work is filed with no link to the intent it serves [2]
  - Must never: the link is only a label or a word in the title [2]
- Example: a team keeps its intents in one GitHub project and its work in another; each story links to its intent.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:6
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:34
- [3] code: garura:core/components/commands/_shared/settings.py:91-94
- [4] person: statement-2026-12-21-c21-recs.md:1
