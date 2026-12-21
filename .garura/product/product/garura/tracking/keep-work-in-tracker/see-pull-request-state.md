# Feature: See where a pull request stands

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A command reads one pull request, by number or branch, in one shape on every tracker, each comment marked by whether its author may write to the repository.

## Context
- Who: the product, for /review-work, /merge-work and /view-work (A10) [1].
- Depends on: A10.
- Read first: bi-35; the capability's rules.
- Out of scope: when an approval counts (fn-count-approval-on-head).

## Expectation
- What the person sees and enters: a number, a branch, or none for the branch checked out [1].
- When it is refused:
  - Reach the tracker > the host could not say or refused
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - It gives the facts of DATA.md's pull request on the tracker; whether it merges is yes, no or unknown [2].
  - A comment's author may write when GitHub says owner, member or collaborator, or it is the account that runs; on GitLab only a comment holding a review or QA verdict is looked up, and a member who may push counts; unknown when the host does not say [3] [4].
  - A local pull request's head follows its branch while open; whether it merges is worked out by git with no file touched [5] [6].
- Acceptance criteria:
  - Given a merged GitHub pull request, when it is read, then it says merged with its merge commit [2] (proven by [7])
  - Given comments by an owner, a stranger and the running account, when they are read, then they are marked may write, may not, may write [3] (proven by [8])
  - Given a local branch with a new commit, when its pull request is read, then the head is that commit [5] (proven by [9])
  - Must never: a host that could not answer is read as no pull request [1] (proven by [10])
  - Must never: a GitLab verdict's author is marked a member when the host did not say [4] (proven by [11])
- Example: /merge-work reads pull request 7: open, merges, head abc123, approved by the lead.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/tracker.py:497-517
- [2] code: garura:core/components/commands/_shared/tracker.py:39-43
- [3] code: garura:core/components/commands/_shared/tracker.py:279-283
- [4] code: garura:core/components/commands/_shared/tracker.py:285-309
- [5] code: garura:core/components/commands/_shared/local_tracker.py:303-310
- [6] code: garura:core/components/commands/_shared/local_tracker.py:294-301
- [7] test: garura:core/components/commands/_shared/test_tracker.py:268-272
- [8] test: garura:core/components/commands/_shared/test_tracker.py:396-400
- [9] test: garura:core/components/commands/_shared/test_tracker.py:607-624
- [10] test: garura:core/components/commands/_shared/test_tracker.py:420-428
- [11] test: garura:core/components/commands/_shared/test_tracker.py:402-407
