# Feature: Show the QA verdict

Serves: bi-25   ·   Stage: proposed

## Intent
The view gives the QA verdict of the work and, for a pass for what was checked, what was not checked, counting only a verdict from someone who may write to the repository.

## Context
- Who: the product, a script, for the person who typed /view-work [1].
- Depends on: A68, Q50.
- Read first: Show where the pull request stands.
- Out of scope: running QA.

## Expectation
- What the person sees and enters: "QA verdict: pass." or "QA verdict: none yet."; under a pass for what was checked, "for what was checked; not checked: <what>" [2].
- When it is refused:
  - Read the tracker > cannot be reached
  - Read the tracker > a writer who may not write to the repository
- What the product keeps: nothing; it reads the QA verdict, as DATA.md names it [3].
- What it sends: nothing.
- Rules:
  - The verdict is read from the pull request's comments, then, once merged, from the issue's, then from the last QA run's record [3] [4] (proven by [5]).
  - Code repositories have their own verdicts [9]; the view shows one, the session's or the first not landed (A68). Q50 asks for all.
  - A verdict counts only when its writer may write to the repository [6] (proven by [7]).
  - The part not checked comes from the newest verdict's "Not checked" line [8] (proven by [5]).
- Acceptance criteria:
  - Given a merged change with "QA verdict for #42: pass" on the issue, when viewed, then "QA verdict: pass." [4] (proven by [5])
  - Given a pass for what was checked that did not check the promised behaviour, when viewed, then it is named as not checked [8] (proven by [5])
  - Given no verdict anywhere, when viewed, then "QA verdict: none yet." [2] (not proven by a test)
  - Given a session in web-app, then web-app's verdict shows (A68)
  - Must never: a verdict written by someone who may not write to the repository is shown [6] (proven by [7])
  - Must never: a pass for what was checked shows without what was not checked [8] [2] (proven by [5])
- Example: QA of #42 checked security alone; the view shows "QA verdict: pass." and "not checked: the promised behaviour."

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/view-work/SKILL.md:38-41
- [2] code: garura:core/components/commands/view-work/scripts/view.py:450-451
- [3] code: garura:core/components/commands/view-work/scripts/view.py:335-345
- [4] code: garura:core/components/commands/view-work/scripts/view.py:23-24
- [5] test: garura:core/components/commands/view-work/scripts/test_view.py:370-388
- [6] code: garura:core/components/commands/_shared/review_record.py:67-69
- [7] test: garura:core/components/commands/view-work/scripts/test_view.py:64-66
- [8] code: garura:core/components/commands/view-work/scripts/view.py:194-201
- [9] person: statement-2026-12-25.md:13
