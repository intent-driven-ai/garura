# Feature: Show where the pull request stands

Serves: bi-25   ·   Stage: proposed

## Intent
The view names the issue's pull request, its state and review, also after its branch was deleted, and once merged the rollback plan's place.

## Context
- Who: the product, for the person who typed /view-work [1].
- Depends on: A45, A60.
- Read first: the capability's rules.
- Out of scope: the QA verdict; reviewing; merging.

## Expectation
- What the person sees and enters: "Pull request: #9, open, no review yet.", or approved, changes requested, for an older commit, fixed since, or every one left accepted; "Pull request: none open." with none [2].
- When it is refused:
  - Read the tracker > cannot be reached
  - Read the tracker > a writer who may not write to the repository
- What the product keeps: nothing [3].
- What it sends: nothing.
- Rules:
  - The pull request is the branch's; else the newest the tracker finds for the issue, an open one first, else a merged one [4] (proven by [5]).
  - With code repositories set, each the issue needs shows its branch, pull request and landing (A45, A60).
  - The review comes from the newest verdict comment; one for an older commit than the head is stale [6] (proven by [7]).
  - A finding a later commit names counts as fixed [8] (proven by [10]).
  - Once merged, the view gives the rollback plan's place, "and on the pull request" [11] [12] (proven by [13]).
- Acceptance criteria:
  - Given an approving verdict for the head commit, when viewed, then it reads approved [6] (proven by [7])
  - Given that verdict and a newer head, when viewed, then it reads as for an older commit [6] (proven by [7])
  - Given a merged one whose branch was deleted, when viewed, then it is found [4] (proven by [5])
  - Given an issue in web-app and api, when viewed, then the three show for each (A60)
  - Must never: a verdict for an older commit reads as approved [6] (proven by [7])
  - Must never: the rollback plan's place is shown before one was written [11] (proven by [13])
- Example: #42 merged, its branch gone; the view finds #9 and the rollback plan.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/view-work/SKILL.md:37-43
- [2] code: garura:core/components/commands/view-work/scripts/view.py:419-427
- [3] code: garura:core/components/commands/view-work/scripts/view.py:319-334
- [4] code: garura:core/components/commands/view-work/scripts/view.py:287-296
- [5] test: garura:core/components/commands/view-work/scripts/test_view.py:359-368
- [6] code: garura:core/components/commands/view-work/scripts/view.py:170-191
- [7] test: garura:core/components/commands/view-work/scripts/test_view.py:197-204
- [8] code: garura:core/components/commands/view-work/scripts/view.py:161-183
- [10] test: garura:core/components/commands/view-work/scripts/test_view.py:266-284
- [11] code: garura:core/components/commands/view-work/scripts/view.py:359
- [12] code: garura:core/components/commands/view-work/scripts/view.py:448-449
- [13] test: garura:core/components/commands/view-work/scripts/test_view.py:320-326
