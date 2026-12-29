# Feature: Check that the change is ready to merge

Serves: bi-45   ·   Stage: confirmed - 2026-12-28

## Intent
Before anything lands, a commit with no verdict is reviewed, a branch that is behind gets its base, and a script, never a judgment, lists all that stands in the way; when the review asks for changes nothing lands, and the run says what to fix [1].

## Context
- Who: the product, a script, which decides and checks [2] [3]; /review-work's steps, as a run of their own [4]; a developer or a tech lead, who reads what is in the way [5].
- Depends on: A73.
- Read first: bi-45; bi-44; the capability's rules; Review the work with agents who did not write it, and give one verdict by rule.
- Out of scope: how the review is done, which is /review-work's; fixing what is found, which is /fix-work's; accepting a finding (Approve the merge, with a rollback plan ready); resolving a conflict, which is the person's. For what is approved and not built: changing a plan's items [6]; reviewing the docs' words, the lint's other rules, and the guides an install lays into a project [7].

## Expectation
- What the person sees and enters:
  - Why the head is or is not reviewed, in one line [4] [8].
  - Each blocker, worst first, with what to do, such as /fix-work or /build-work; each verdict that does not count, and why [9] [2].
  - When the base moved on: nothing when it merges cleanly; on a conflict, which base, and that the person resolves it [3].
  - When the review asks for changes: each must-fix finding in plain words, and the two ways on: fix them with /fix-work --finding and the ids, then /merge-work again; or accept them [5] [10].
  - R24, approved and not built yet: when a plan's branch lands, the evidence of the landing, before the merge [11] [12].
  - R27, approved and not built yet: when the check of the docs fails, each page and each command that disagree [13].
- When it is refused:
  - Check it is ready > closed
  - Check it is ready > draft
  - Check it is ready > changes asked
  - Check it is ready > changes on the host
  - Check it is ready > no approval
  - Check it is ready > checks fail
  - Check it is ready > checks running
  - Check it is ready > conflict
  - Check it is ready > not pushed
  - Check it is ready > open task
  - Check it is ready > cannot run
  - Bring the branch up to date > conflict
  - Bring the branch up to date > fork
  - Bring the branch up to date > push refused
  - Merge > not accepted
  - Merge > not ready
- What the product keeps:
  - Whether this head must be reviewed, and why [8].
  - The ready check, as DATA.md names it [14]; the new head of a branch that got its base [15].
  - The must-fix findings no person accepted, each with its id, label, place and what is wrong [16].
  - R24, approved and not built yet: the evidence of a plan's landing, as DATA.md names it [12].
- What it sends: the updated branch, to the host [15]; nothing of this run into the review's briefs [4].
- Rules:

  **A commit with no verdict**
  - The review is a run of its own, with its own start, depth, briefs, stop and record; when it stops, this run stops with its words [4] [17].
  - A head is not reviewed again when its verdict approves it, every must-fix finding of its verdict was accepted, or a person approved this exact commit on the host [8] (proven by [18]).
  - A head whose verdict asks for changes is not reviewed again until it changes [8] (proven by [19]).
  - Run records committed after a verdict leave it standing; any other later commit needs a new review [8] [20] (proven by [18]).
  - A change that has landed already needs no review [8] (proven by [21]).

  **What must hold before the merge**
  - Only a marked comment from someone who may write to the repository is a verdict; it counts for the commit it names, and for later commits that only add run records or merge the base [22] (proven by [23] [24]).
  - A person's approval on the host counts only for the head [22] (proven by [25]).
  - With code repositories set, only an open task of the repository that lands blocks (A73).
  - No checks at all, and no task list, block nothing [2].

  **A branch that is behind**
  - The base is merged in, never rebased, and the push carries no force [15] (proven by [26]).
  - A conflict stops the merge of the base and pushes nothing [15] (proven by [27]).
  - It runs when the branch is behind and nothing else blocks it, or only must-fix findings do [3].
  - The run waits until no check is running, at most half an hour, then checks again [3] [28].
  - With no remote, the base is merged and nothing is pushed [15] (proven by [29]).

  **A review that asks for changes**
  - With the stop on and only must-fix findings in the way, the page says so first and the person may accept them there [5] [16].
  - With the stop off, the run stops here and points to /review-work --accept [5] (proven by [30]).
  - A failing check or a conflict is never accepted away [16] (proven by [31]).
  - The merge itself refuses while a must-fix finding stands that no person accepted [32] (proven by [33]).

  **When a plan's branch lands**
  - R24, approved and not built yet: Every commit that reaches the base was reviewed once; a skipped commit is reviewed in the landing [11] [34].
  - R24, approved and not built yet: What a pull request already reviewed is not reviewed again [34].
  - R24, approved and not built yet: Open items never hold the plan back; each is named [11] [34].
  - R24, approved and not built yet: A disagreement between the plan, its items and the commits stops the landing until it is fixed [34].
  - R24, approved and not built yet: The test and lint run made after the base was brought in is cited, not run again [11].

  **Docs and command pages in step with the change**
  - R27, approved and not built yet: A change that adds, renames, retires or changes a command brings the docs and command pages that describe it, in that same change, and a check fails the change while they disagree [35] [36].
  - R27, approved and not built yet: A check holds the names, the set and the count: a page naming a command that does not exist, a command no page names, a count that is not the count there is [36] [35].
  - R27, approved and not built yet: The check runs with the project's normal lint, not as a separate thing to remember [36] [35].
  - R27, approved and not built yet: What each changed command does is read in the review, with the change [36] [35].
- Acceptance criteria:

  **A commit with no verdict**
  - Given no pull request or no verdict, when decided, then the head is reviewed [8] (proven by [37])
  - Given an approved head and then a new commit of code, when decided, then it is reviewed again [8] (proven by [18])
  - Given a verdict that asks for changes on this head, when decided, then it is not reviewed again [8] (proven by [19])
  - Must never: one commit is reviewed twice [8] (proven by [18])
  - Must never: anything of this run goes into a reviewer's brief [4] (not proven by a test)

  **What must hold before the merge**
  - Given an approving verdict on the head and passing checks, when checked, then it is ready [2] (proven by [38])
  - Given a conflict, an open task or an unpushed commit, when checked, then each blocks [2] (proven by [39])
  - Must never: a check that could not run is read as ready [9] (proven by [40])
  - Must never: a comment that only says "verdict approved" approves [22] (proven by [41])

  **A branch that is behind**
  - Given a branch behind its base, when updated, then the base is merged in, pushed, and the checks are waited for [3] (proven by [26])
  - Given a merge of the base that conflicts, when updated, then nothing is pushed [15] (proven by [27])
  - Must never: the branch is rebased or pushed with force [15] (proven by [26])
  - Must never: a branch from a fork is pushed here [15] (not proven by a test)

  **A review that asks for changes**
  - Given a verdict with F1 and F2 must-fix, when checked, then both are named as to be fixed or accepted [16] (proven by [42])
  - Given the stop off and a must-fix finding, when checked, then nothing can be accepted here [16] (proven by [30])
  - Must never: anything lands over a finding no one accepted [32] (proven by [33])
  - Must never: the run fixes a finding [43] (not proven by a test)

  **When a plan's branch lands**
  - R24, approved and not built yet: Given every commit came in through a reviewed pull request, when the branch lands, then each is listed with it and none is reviewed again [44] (not proven by a test)
  - R24, approved and not built yet: Given one commit no pull request reviewed, when the branch lands, then it is listed as skipped and reviewed before the merge [44] (not proven by a test)
  - R24, approved and not built yet: Given an item marked Done whose issue is open, when the branch lands, then the landing names it and nothing is merged [44] (not proven by a test)
  - Must never: R24, approved and not built yet: a commit no review read reaches the base [34] (not proven by a test)
  - Must never: R24, approved and not built yet: the landing merges while the plan, its items and the commits disagree [34] (not proven by a test)

  **Docs and command pages in step with the change**
  - R27, approved and not built yet: Given a change that renames a command, when the lint runs while a docs page still names the old name, then the lint fails and names the page [45] (not proven by a test)
  - R27, approved and not built yet: Given a change that adds a command no page names, when the lint runs, then it fails and names the command [45] (not proven by a test)
  - R27, approved and not built yet: Given a command page with a count of commands, when a command is retired and the count is not changed, then the lint fails [45] (not proven by a test)
  - Must never: R27, approved and not built yet: a change lands while a page names a command that does not exist [35] [45] (not proven by a test)
  - Must never: R27, approved and not built yet: a command is added or renamed with no page changed in the same change [35] (not proven by a test)
- Example: the head of #42 has no verdict, so /review-work's steps post one. Main moved on by two commits while it waited; main is merged into feature/42-statements, pushed, and the run checks again. The review found F1, a Required finding about an export that skips a column, so nothing merges: "/fix-work --finding F1, then /merge-work again".

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-8-to-13.md:5
- [2] code: garura:core/components/commands/merge-work/scripts/ready_check.py:17-43
- [3] code: garura:core/components/commands/merge-work/SKILL.md:61-63
- [4] code: garura:core/components/commands/merge-work/SKILL.md:40-46
- [5] code: garura:core/components/commands/merge-work/SKILL.md:57-59
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-plan-with-evidence/feature.md:40-42
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-keep-docs-in-step/feature.md:41-43
- [8] code: garura:core/components/commands/merge-work/scripts/ready_check.py:11-15
- [9] code: garura:core/components/commands/merge-work/SKILL.md:50-67
- [10] document: garura:core/components/commands/merge-work/reference/ice.md:58
- [11] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-plan-with-evidence/feature.md:4-10
- [12] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-plan-with-evidence/feature.md:24-25
- [13] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-keep-docs-in-step/feature.md:25-26
- [14] code: garura:core/components/commands/merge-work/scripts/ready_check.py:202-204
- [15] code: garura:core/components/commands/merge-work/scripts/ready_check.py:335-363
- [16] code: garura:core/components/commands/merge-work/scripts/ready_check.py:38-41
- [17] document: garura:core/components/commands/merge-work/reference/ice.md:12
- [18] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:309-322
- [19] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:323-333
- [20] document: garura:core/components/commands/merge-work/reference/ice.md:50
- [21] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:334-359
- [22] code: garura:core/components/commands/merge-work/scripts/ready_check.py:19-24
- [23] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:416-425
- [24] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:259-272
- [25] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:440-460
- [26] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:273-293
- [27] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:294-304
- [28] code: garura:core/components/commands/merge-work/scripts/ready_check.py:379-391
- [29] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:945-954
- [30] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:376-379
- [31] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:363-371
- [32] code: garura:core/components/commands/merge-work/scripts/merge_run.py:402-407
- [33] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:380-386
- [34] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-plan-with-evidence/feature.md:28-31
- [35] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-keep-docs-in-step/feature.md:29-32
- [36] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-keep-docs-in-step/feature.md:4-12
- [37] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:303-308
- [38] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:204-209
- [39] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:242-249
- [40] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:313-341
- [41] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:407-415
- [42] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:342-347
- [43] code: garura:core/components/commands/merge-work/SKILL.md:147
- [44] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-plan-with-evidence/feature.md:35-37
- [45] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-keep-docs-in-step/feature.md:36-38
