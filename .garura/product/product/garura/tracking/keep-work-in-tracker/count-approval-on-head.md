# Feature: Count an approval only on the commit that is the head now

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A pull request reads approved only when someone who may write approved the commit that is its head now, and otherwise says why an approval does not count.

## Context
- Who: the product, for /review-work and /merge-work (A10) [1].
- Depends on: A10.
- Read first: bi-35; fn-see-pull-request-state.
- Out of scope: Garura's own verdict (C7).

## Expectation
- What the person sees and enters: nothing; the review is read with the pull request [1].
- When it is refused:
  - Reach the tracker > the host could not say or refused
- What the product keeps: nothing.
- What it sends: the review, approved, changes requested or none, and why an approval does not count [1].
- Rules:
  - On GitHub, the host's decision must read approved, and the last review of a writer must approve the head commit [2].
  - On GitLab, an approval counts when the project resets approvals on a push, or when it is newer than the last push; when the host cannot say which came first, it does not count [3].
  - A local pull request has no review of the host: it reads none [4].
- Acceptance criteria:
  - Given a lead's approval of an older commit, when the pull request is read, then the review is none, naming that commit [2] (proven by [5])
  - Given the same lead's later approval of the head, when it is read, then it is approved [2] (proven by [5])
  - Given a GitLab approval before the last push, when it is read, then it is none, "approved before the last push" [3] (proven by [6])
  - Must never: an approval dismissed, or given by someone who may not write, counts [2] (proven by [5])
  - Must never: a GitLab approval counts when the host cannot tell it from the last push [3] (proven by [6])
- Example: the lead approved commit aaa111; a fix pushed bbb222; /merge-work reads no approval until the lead approves again.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/tracker.py:44-46
- [2] code: garura:core/components/commands/_shared/tracker.py:519-534
- [3] code: garura:core/components/commands/_shared/tracker.py:558-581
- [4] code: garura:core/components/commands/_shared/local_tracker.py:303-310
- [5] test: garura:core/components/commands/_shared/test_tracker.py:430-439
- [6] test: garura:core/components/commands/_shared/test_tracker.py:441-460
