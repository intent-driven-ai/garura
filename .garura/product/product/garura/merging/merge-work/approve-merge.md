# Feature: Approve the merge, with a rollback plan ready

Serves: bi-45   ·   Stage: confirmed - 2026-12-28

## Intent
Before anything lands, the person reads one page of what will land, its verdict, what nobody checked, what is owed and how to take it back, and the merge waits for their explicit yes; a must-fix finding goes with it only when they name it and give a reason [1] [2] [3].

## Context
- Who: a developer or a tech lead types their answer [2] [3]; the product, a script, writes the page and the plan to take the merge back [2] [4].
- Depends on: none.
- Read first: bi-45; bi-44; the capability's rules; Show the findings to a person for their review.
- Out of scope: the files nobody can place; a failing check or a conflict, which nobody accepts; a release, because Garura deploys nothing [4]; an issue in several repositories (fn-finish-issue-in-every-repository).

## Expectation
- What the person sees and enters:
  - One page, whole [5]: the title and base, the style and how many commits, that the branch is deleted and the issue closed, the verdict and the checks, what nobody checked, what is owed, the line the changelog gets [36], the rollback part, every open question in full, and links to the pull request and the whole plan [6] [7] (proven by [8]).
  - In the rollback part, every sign to roll back on, everything the revert leaves behind and what to do for it [9] [5] (proven by [10] [11]).
  - To go on with a must-fix finding they type "accept F1, F2 because <why>", and "until <date>" when one needs an end date [3] (proven by [12]).
- When it is refused:
  - Approve the merge > vague
  - Merge > no yes
  - Merge > new work
  - Accept findings at the merge > refused
  - Approve the merge > approved alone
  - Keep the rollback plan > comment refused
- What the product keeps:
  - The person's words as typed, who and when, and the page they said yes to [13] [14].
  - The acceptance, on the pull request and in the issue's record of accepted findings [3].
  - The rollback plan, as DATA.md names it [15] [16].
- What it sends: nothing until the yes. An acceptance, as one comment on the pull request [3]. After the merge, the whole rollback plan as one comment on the pull request, once [16] (proven by [17]).
- Rules:

  **The page and the yes**
  - A script writes the page and another checks it; it is shown exactly as it is [2] [7] (proven by [8]).
  - "Sounds good" or "whatever you think" is no yes; the page is asked again [2].
  - A yes to another page, or to older work, is no yes [14] (proven by [18]).
  - With the stop off there is no page [2] (Q9).

  **Accepting a finding by name**
  - "Approved" or "yes" alone accepts nothing; nobody fills in an id or a reason for the person [3] (proven by [19]).
  - Accepting the findings on this page is itself the answer to it: no second yes is asked, and the merge goes on with them owed [3].
  - Then the checks are waited for and checked again; it merges only when that check finds it ready, and a finding left must be fixed or accepted too [3].
  - Accepted findings stay owed, in /view-work and at the sign-off; a quality guard that was off is owed too [20] (proven by [21] [22]).
  - An acceptance past its end date blocks again [20] (proven by [23]).

  **The plan to take the merge back**
  - When: two to four signs, from how the design says the running product is watched, else the planned features' "Must never" lines, then a failing test or build on the base [4] (proven by [24] [25]).
  - Not undone: a migration, deleted data, a published interface, packages, settings, infrastructure, each with what else to do or "not known: decide before you merge" [4] (proven by [26]).
  - The command fits how it landed: squash, merge commit or rebase [27] (proven by [28]).
  - How long: a line of the repository that says so, else "not measured" [4] (proven by [29]).
  - It is kept at every setting of the records, naming the real merge commit [16] (proven by [30]).
- Acceptance criteria:

  **The page and the yes**
  - Given the stop on and a ready change, when the page is shown, then the merge waits for the yes [2] (proven by [31])
  - Given a yes, then a new commit pushed, when merged, then nothing lands [14] (proven by [18])
  - Must never: the merge happens with the stop on and no yes on record [14] (proven by [32])
  - Must never: a page the check refused is shown [2] (proven by [8])

  **Accepting a finding by name**
  - Given F1 and F2 accepted with a reason, when checked, then the change is ready and both are owed [20] (proven by [21])
  - Given a guard that was off, when checked, then it is owed and blocks nothing [20] (proven by [22])
  - Must never: an acceptance only in a file of the branch, or from someone who may not write, counts [33] (proven by [34])
  - Must never: a plain "approved" accepts a finding [3] (proven by [19])

  **The plan to take the merge back**
  - Given a change with a migration, when planned, then the page names it as not undone [4] (proven by [10])
  - Given a squash merge, when it lands, then the plan names its merge commit [16] (proven by [30])
  - Must never: a time is invented [4] (proven by [25])
  - Must never: a change that could not be read is called clean [4] (proven by [35])
- Example: the page of #42 reads "Approve: merge "Monthly statements" into main": a squash merge of 6 commits, checks passing, F2 to fix or accept, and a migration that a revert does not undo, "not known: decide before you merge". The person types "accept F2 because the old report goes next month", and that is their answer: the change is checked again, and it lands with F2 owed.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-8-to-13.md:5
- [2] code: garura:core/components/commands/merge-work/SKILL.md:69-84
- [3] code: garura:core/components/commands/merge-work/SKILL.md:86-95
- [4] code: garura:core/components/commands/_shared/rollback.py:14-24
- [5] person: statement-2026-12-28.md:2
- [6] code: garura:core/components/commands/merge-work/scripts/merge_run.py:47-51
- [7] document: garura:core/components/commands/merge-work/reference/ice.md:51-52
- [8] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:741-749
- [9] code: garura:core/components/commands/_shared/rollback.py:336-348
- [10] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:724-739
- [11] test: garura:core/components/commands/_shared/test_rollback.py:184-199
- [12] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:779-791
- [13] code: garura:core/components/commands/merge-work/scripts/merge_run.py:611-628
- [14] code: garura:core/components/commands/merge-work/scripts/merge_run.py:383-399
- [15] code: garura:core/components/commands/_shared/rollback.py:312-333
- [16] code: garura:core/components/commands/merge-work/scripts/merge_run.py:341-364
- [17] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:836-853
- [18] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:492-514
- [19] test: garura:core/components/commands/merge-work/scripts/test_run_manifest.py:25-42
- [20] code: garura:core/components/commands/merge-work/scripts/ready_check.py:25-29
- [21] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:348-356
- [22] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:357-362
- [23] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:372-375
- [24] test: garura:core/components/commands/_shared/test_rollback.py:82-100
- [25] test: garura:core/components/commands/_shared/test_rollback.py:110-116
- [26] test: garura:core/components/commands/_shared/test_rollback.py:117-143
- [27] code: garura:core/components/commands/_shared/rollback.py:275-282
- [28] test: garura:core/components/commands/_shared/test_rollback.py:160-165
- [29] test: garura:core/components/commands/_shared/test_rollback.py:177-183
- [30] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:813-835
- [31] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:579-586
- [32] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:486-491
- [33] code: garura:core/components/commands/merge-work/scripts/ready_check.py:228-229
- [34] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:426-436
- [35] test: garura:core/components/commands/_shared/test_rollback.py:148-152
- [36] code: garura:core/components/commands/merge-work/SKILL.md:80-81
