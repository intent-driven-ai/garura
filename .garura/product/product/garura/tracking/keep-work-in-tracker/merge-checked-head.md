# Feature: Merge only the head that was checked

Serves: bi-49   ·   Stage: confirmed - 2026-12-21

## Intent
A merge lands a pull request in the style asked for, and only while its head is still the commit that was checked, so what lands is what was reviewed; the branch stays.

## Context
- Who: the product, for /merge-work, after the person's yes unless the project turned that stop off [1] [8].
- Depends on: A10.
- Read first: bi-49; fn-merge-and-clean-up.
- Out of scope: the ready check, the yes and deleting the branch (C8); a local merge (fn-merge-on-this-machine).

## Expectation
- What the person sees and enters: the number, the style, squash, merge or rebase, and the head commit that was checked [1].
- When it is refused:
  - Merge a pull request > a style it does not know
  - Merge a pull request > the head moved
  - Reach the tracker > the host could not say or refused
- What the product keeps: the merge on the host; its merge commit is read back with the pull request [1].
- What it sends: nothing beyond the tracker.
- Rules:
  - With no style given, the project's merge style is used [2].
  - On a host the check of the head is the host's own: it merges only if the head is still that commit [1] [3].
  - On GitLab, merge is the host's plain merge [3].
- Acceptance criteria:
  - Given each style and a checked head, when GitHub pull request 7 is merged, then the host is asked to merge only at that head, in that style [1] (proven by [4])
  - Given GitLab merge request 3, when it is merged as a squash at head abc, then the host is asked for exactly that [3] (proven by [5])
  - Given no style typed, when a merge is asked for, then the project's style is used [2] (proven by [6])
  - Must never: a merge deletes the branch [1] (proven by [4])
  - Must never: a style other than squash, merge or rebase reaches the host [7] (proven by [4])
- Example: the review approved head abc123; a push since moved it; the host refuses, and nothing lands.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/tracker.py:642-654
- [2] code: garura:core/components/commands/_shared/tracker.py:788
- [3] code: garura:core/components/commands/_shared/tracker.py:655-659
- [4] test: garura:core/components/commands/_shared/test_tracker.py:345-352
- [5] test: garura:core/components/commands/_shared/test_tracker.py:337-343
- [6] test: garura:core/components/commands/_shared/test_tracker.py:741-744
- [7] code: garura:core/components/commands/_shared/tracker.py:647-648
- [8] person: Q9
