# Feature: Find every pull request of an issue or a branch

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A command finds every pull request of an issue or of a branch, open, merged or closed, newest first, so a later run knows what already landed.

## Context
- Who: the product, for /review-work, /merge-work, /view-work and /learn-work (A10) [1].
- Depends on: A10.
- Read first: bi-35; fn-see-pull-request-state.
- Out of scope: their comments, which are read one pull request at a time (fn-see-pull-request-state) [1].

## Expectation
- What the person sees and enters: an issue's number, or a branch [1].
- When it is refused:
  - Find pull requests > neither
  - Reach the tracker > the host could not say or refused
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - A pull request belongs to an issue when its branch is a kind, a slash and the number then a hyphen, or its title or body names the number with a # sign, and no longer number [2].
  - At most 50 come back [1].
- Acceptance criteria:
  - Given pull request 7 merged and 9 open for issue 12, and 8 for issue 120, when issue 12's are found, then 9 then 7 come back, and not 8 [2] (proven by [3])
  - Given a branch, when its pull requests are found, then a merged one comes back [1] (proven by [4])
  - Given a local issue with a merged and a newer open pull request, when they are found, then both come back, the newer first [1] (proven by [5])
  - Must never: a pull request whose number only starts with the issue's is counted [2] (proven by [3])
  - Must never: a search with neither an issue nor a branch runs [1] (proven by [6])
- Example: /learn-work finds the clinic's pull request 7, merged as fff999, for issue 12.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/tracker.py:605-628
- [2] code: garura:core/components/commands/_shared/tracker.py:623-627
- [3] test: garura:core/components/commands/_shared/test_tracker.py:293-303
- [4] test: garura:core/components/commands/_shared/test_tracker.py:305-309
- [5] test: garura:core/components/commands/_shared/test_tracker.py:673-680
- [6] test: garura:core/components/commands/_shared/test_tracker.py:322-324
