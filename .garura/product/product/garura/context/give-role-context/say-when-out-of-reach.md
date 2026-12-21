# Feature: Say plainly when a tier or the finder cannot be reached

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
A tier out of reach, or a finder that could not run, gives an error naming the tier and the reason, never "nothing found".

## Context
- Who: the product, for whoever looks something up (A5, A6) [1].
- Depends on: A5, A6.
- Read first: the capability's rules.
- Out of scope: pages an install laid standing in, which was built, dropped and rejected (R49).

## Expectation
- What the person sees and enters: to check, nothing; then each tier, whether it can be reached, and its version [2].
- When it is refused:
  - Find or search the tiers > a tier out of reach
  - Ask for what the role needs > the finder could not run
  - See whether each tier can be reached > no settings
- What the product keeps: nothing [3].
- What it sends: the error, with the tier it is about [4].
- Rules:
  - When Phoenix context cannot be reached, a lookup that needs it fails; an older install's pages never stand in [5].
  - A finder that could not run says nobody looked [6].
- Acceptance criteria:
  - Given no Phoenix context and no way to download it, when anyone looks something up, then it says the tier is out of reach [5] (proven by [7])
  - Given the project's context unreachable, when a person checks the tiers, then it is named as not reachable and the others as reachable [2] (proven by [8])
  - Given a finder that reached its budget cap, when a role asks, then the answer says the finder could not run [6] (proven by [9])
  - Must never: a page comes from an older install's pages while Phoenix context is out of reach [5] (proven by [10])
  - Must never: a lookup with a tier out of reach answers as if nothing was found [4] (proven by [11])
- Example: A laptop cannot reach the shared pages; the builder's search stops and names that tier.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/context.py:311-319
- [2] code: garura:core/tools/context/context.py:519-527
- [3] test: garura:core/tools/context/test_context.py:296-301
- [4] code: garura:core/tools/context/pull.py:49-51
- [5] code: garura:core/tools/context/context.py:77-80
- [6] code: garura:core/tools/context/model.py:13-14
- [7] test: garura:core/tools/context/test_context.py:606-618
- [8] test: garura:core/tools/context/test_context.py:422-425
- [9] test: garura:core/tools/context/test_finder.py:682-684
- [10] test: garura:core/tools/context/test_context.py:624-654
- [11] test: garura:core/tools/context/test_context.py:416-420
