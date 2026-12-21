# Feature: Read the checks of a pull request

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A command learns whether a pull request's checks pass, fail, still run or are none; with no tracker, the project's own test command is run on the head, once for each commit.

## Context
- Who: the product, for /merge-work's ready check (A10) [1].
- Depends on: A10.
- Read first: bi-35; the capability's rules.
- Out of scope: what the ready check does with it (C8).

## Expectation
- What the person sees and enters: the number [1].
- When it is refused:
  - Reach the tracker > the host could not say or refused
- What the product keeps: locally, the commit and the command a pass was for, so it is not run again [2].
- What it sends: pass, fail, pending or none, and each check with its state [1].
- Rules:
  - On GitHub, any failed, cancelled or timed-out check is a fail, else any waiting one is pending, else a pass; skipped counts as a pass; no check at all is none [3].
  - On GitLab the head's pipeline decides: success, skipped or manual pass, failed or cancelled fail, any other pending, none when there is none [4].
  - Locally the test command is the one the technical design names; with none, it is none, with a note [2].
  - Locally, when the branch checked out is not the head, it reads fail, "tests not run" [2].
- Acceptance criteria:
  - Given one passing and one failing check on GitHub, when they are read, then fail [3] (proven by [5])
  - Given a running GitLab pipeline, when it is read, then pending [4] (proven by [6])
  - Given a local design with a test command that passes, when the checks are read twice on one head, then pass both times, the command run once [2] (proven by [7])
  - Must never: a host error reads as no checks [1] (proven by [5])
  - Must never: a local pass is given for a head that was not checked out [2] (proven by [7])
- Example: the clinic's design names its test command; /merge-work's ready check runs it on pull request 1 and keeps the pass.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/tracker.py:661-677
- [2] code: garura:core/components/commands/_shared/local_tracker.py:364-387
- [3] code: garura:core/components/commands/_shared/tracker.py:686-695
- [4] code: garura:core/components/commands/_shared/tracker.py:678-684
- [5] test: garura:core/components/commands/_shared/test_tracker.py:354-365
- [6] test: garura:core/components/commands/_shared/test_tracker.py:367-370
- [7] test: garura:core/components/commands/_shared/test_tracker.py:682-697
