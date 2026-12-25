# Feature: Go on with an issue that landed

Recommended: R92, from the person

Serves: bi-37   ·   Stage: proposed

## Intent
More work on an issue that landed is judged as new work, so nothing lands on an old yes [1].

## Context
- Who: a developer, who types a command for the same issue again (A10) [1].
- Depends on: A10, A57, A69, Q49.
- Read first: the capability's rules; fn-give-executor-own-copy; fn-find-issue-commits.
- Out of scope: opening a closed issue again on the tracker, which this does not promise.

## Expectation
- What the person sees and enters: the issue, as before; then the copy it goes on in, or that a new copy and branch start from the newest base [1] (A57).
- When it is refused:
  - Merge > no yes
  - Check it is ready > no approval
- What the product keeps: the earlier landing, and beside it the new commits and request, and the new branch when there is one [1].
- What it sends: a request of its own, to the repository's host [1].
- Rules:
  - While the landed copy is still there, the work goes on in it, on its branch; only when it is gone does the work get a new copy, from the newest base (A69, Q49).
  - In both cases the new work gets a request, is reviewed, and lands on a yes of its own [1].
  - The verdict, the yes and the landing of the earlier work count only for that work [1].
- Acceptance criteria:
  - Given PAY-123 landed in web-app and its copy is gone, when /fix-work PAY-123 is typed again, then the work starts in a new copy, from the newest base [1]
  - Given the landed copy was kept for a file nobody can make again, when more work starts, then it goes on in that copy (A69, Q49)
  - Given that new work, when it goes up for review, then a new request opens, and the merged one stays as it was [1]
  - Given an approving verdict on the landed work only, when /merge-work is typed, then the new work does not land [1]
  - Must never: new work counts as landed because earlier work of the issue did [1]
  - Must never: the person's yes to the earlier merge lands the new work [1]
- Example: PAY-123 landed on Monday, and its copy went. On Friday the reset link fails again: Mia types /fix-work PAY-123, gets a new copy and a new request, and is asked for her yes again.

## Sources
- [1] person: statement-2026-12-25.md:11
