# Feature: Merge the work and clean up after it

Serves: bi-45   ·   Stage: confirmed - 2026-12-28

## Intent
The merge lands exactly the commit that was checked, in the project's style, with its line in the changelog; then the checkout is on the pulled base, the branch is gone, the issue is closed and the merge is on record, unless that would lose work [1] [2].

## Context
- Who: the product, a script [2] [3] [4]; a team lead, who sets the style of a merge once in the project's settings of Garura, with no sign-in [5] [6].
- Depends on: A9, Q12.
- Read first: bi-45; the capability's rules; Approve the merge, with a rollback plan ready.
- Out of scope: files left out; the review's own record; releasing a version; code repositories (fn-finish-issue-in-every-repository, fn-give-session-own-copy). For what is approved and not built: where an issue sits in a plan [7].

## Expectation
- What the person sees and enters:
  - That it landed, its merge commit, and that it recovered when the host erred [2] [8]; that the branch is gone and the issue closed, or what is still left [3] [9].
  - In the reply also: what is owed, the rollback command and where the plan is, and that /validate-work is next [10].
  - The changelog line, on the page where they approve the merge; "changelog: <words>" puts their own words in its place [11] [12] (proven by [13]).
  - In the project's settings: squash, merge or rebase [5] [14].
  - R25, approved and not built yet: the ready issues to group, or the ones proposed because they touch the same files or area and have no order between them; the designs of all the grouped issues, in one step [15].
- When it is refused:
  - Merge > not accepted
  - Merge > no check
  - Merge > newer head
  - Merge > not ready
  - Merge > no yes
  - Merge > new work
  - Merge > host refused
  - Merge > closed
  - Tidy up > no merge id
  - Tidy up > kept
  - Tidy up > still there
  - Tidy up > issue open
  - Tidy up > base not pulled
  - Tidy up > base push refused
  - Keep the record > a secret
  - Keep the record > no branch
  - Keep the record > push refused
  - Append the changelog > a rewrite
  - Append the changelog > changed since
  - Append the changelog > deleted
- What the product keeps:
  - The merge, as DATA.md names it [8].
  - The approval of a merge and the rollback plan at every setting; the record of a merge run at "summary" and "full", as DATA.md names them [4] [16].
  - The changelog line added, and those already there [17].
  - The style, in the project's settings of Garura [5].
  - R25, approved and not built yet: the group of issues in one change, as DATA.md names it [18].
- What it sends:
  - The merge, to the host [8].
  - The close of the issue, "Landed on <base> in <merge commit>", when the pull request did not close it [19].
  - One commit on the base, "docs(runs): merge-work run for #<n>", pushed without force [20].
  - R25, approved and not built yet: one pull request that names every issue in the group [18].
- Rules:

  **The style of a merge**
  - With no style, a style it does not know, or no settings at all, work lands as a squash [21] [22].

  **The line in the changelog**
  - The style is Keep a Changelog: each line "- <text> (<ref>)" under Added, Changed, Deprecated, Removed, Fixed or Security, inside the Unreleased part [17] [23].
  - A missing changelog is started with its header, save in a code repository [24]; a missing Unreleased part goes above the first version; a missing section goes in the standard order [17] (proven by [25] [26]).
  - A line already under Unreleased is skipped and named [17] (proven by [27]).
  - The file keeps its own line endings [28] (proven by [29]).
  - /merge-work writes the change's line, before the review; /learn-work writes none [30] [11].
  - The line is one that a user of the product understands (Q12), in the words and the shape the project's page on release notes gives, else the issue's title [11].
  - A change no user notices gets no line, with the reason; a line the work wrote itself is kept; two branches that each added a line keep both [11] (proven by [31] [32] [33]).
  - When the step refuses, the run stops and says why; nobody edits the changelog by hand to make it pass [34].

  **The merge itself**
  - The host gets the checked commit, so a push in between lands nothing [35] (proven by [36]).
  - After a host error the pull request's state decides: merged, it goes on and says it recovered; still open, it stops and deletes nothing [35] (proven by [37] [38]).
  - The merge commit is read again until the host gives it, never recorded empty [35] (proven by [39]).
  - An already merged pull request is not merged again; the tidy-up is finished [35] (proven by [40]).
  - When time passed, the check is run again into a new file, never over the one the person said yes to [2].

  **After the merge**
  - The base is pulled, fast-forward only, in another worktree when it is checked out there [3] (proven by [41]).
  - A branch is deleted only when all it holds landed; one with later commits is kept and named [3] (proven by [42] [43]).
  - A fork's remote branch is left alone; the base and the default branch are never deleted [3] (proven by [44] [45]).
  - A remote that does not answer is never read as a deleted branch [3] (proven by [46]).

  **What stays on record**
  - At "off" the yes and the plan are committed alone [16] (proven by [47]).
  - At "summary" the record holds the command's own words, with no limit [48]; at "full" a status follows each step [4] (proven by [49]).
  - At "summary" and "full", a run whose check fails is incomplete, and the reply says so [4].
  - A refused push, or no remote, leaves the record committed here, and the reply says so [10].

  **Several ready issues in one change**
  - R25, approved and not built yet: Only issues with no order between them are grouped [50].
  - R25, approved and not built yet: Each commit names one issue, and the commits of each issue stay apart [15] [50].
  - R25, approved and not built yet: Grouping never moves an issue between plans, slices or epics [15] [50].
  - R25, approved and not built yet: The one merge closes every issue in the group [50].
  - R25: Today one run lands one issue and closes it [51].
- Acceptance criteria:

  **The style of a merge**
  - Given the style rebase, when the settings are read, then the merge style is rebase [21] (proven by [52])
  - Given no settings, when the settings are read, then the merge style is squash [21] (proven by [53])
  - Given the style "octopus", when the settings are read, then the merge style is squash [21] (proven by [54])
  - Must never: a merge lands in a style other than squash, merge or rebase [21] [55] (proven by [54])
  - Must never: a style it does not know stops the merge [21] (proven by [54])

  **The line in the changelog**
  - Given a changelog with released versions, when a line is added, then every old line is still there, in order [17] (proven by [56])
  - Given an added line, when verified against the last commit, then only lines were added [57] (proven by [58])
  - Given a line there, when added again, then it is skipped [17] (proven by [27])
  - Must never: an existing line is changed or removed [17] (proven by [59])
  - Must never: a trial run writes the file [17] (proven by [60])
  - Must never: a line is written in a code repository that keeps no changelog [24] (not proven by a test)

  **The merge itself**
  - Given a ready check and a yes, when merged, then it lands in the project's style [35] (proven by [61])
  - Given a host error after the host merged, when read again, then it is reported merged [35] (proven by [37])
  - Given a merged pull request, when run again, then nothing merges twice [35] (proven by [40])
  - Must never: a failed merge is reported as merged [35] (proven by [38])
  - Must never: a commit pushed after the check lands [35] (proven by [36])

  **After the merge**
  - Given a merge, when tidied, then the base is pulled, the branch is gone in both places and the issue closed [3] (proven by [61])
  - Given a branch that got a commit after the merge, when tidied, then it is kept and named [3] (proven by [42])
  - Given an issue the host closed, when tidied, then it is left alone [19] (proven by [62])
  - Must never: the base or the default branch is deleted [3] (proven by [45])
  - Must never: a same-named branch on the remote is deleted for a fork [3] (proven by [44])

  **What stays on record**
  - Given the setting "off", when it lands, then the yes and the plan are committed on the base [16] (proven by [47])
  - Given "full", when the run ends, then the status and the record are there [4] (proven by [49])
  - Must never: a record that holds a secret is committed [20] (proven by [63])
  - Must never: a failed run check is called done [4] (not proven by a test)

  **Several ready issues in one change**
  - R25, approved and not built yet: Given three ready bugs a developer names, when one run lands them, then there is one branch, one pull request and one review, and each bug is closed after the merge [64] (not proven by a test)
  - R25, approved and not built yet: Given a grouped change, when its commits are read, then each commit names exactly one of the issues [64] (not proven by a test)
  - R25, approved and not built yet: Given two bugs under two stories of a plan, when they land in one change, then each stays under its own story [64] (not proven by a test)
  - Must never: R25, approved and not built yet: an issue of the group is left open after the merge [50] (not proven by a test)
  - Must never: R25, approved and not built yet: an issue that must come after another is grouped with it [50] (not proven by a test)
- Example: a team set the style to squash. The host times out merging #42; read again it shows merged as 9c1e4d2, and the run says it recovered. The changelog holds "- Patients book a free time by themselves. (#42)", main is pulled, the branch goes, #42 closes, and at "summary" the record says what landed, 9c1e4d2 and that F2 is owed, and is pushed to main.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-8-to-13.md:5
- [2] code: garura:core/components/commands/merge-work/SKILL.md:99-114
- [3] code: garura:core/components/commands/merge-work/scripts/merge_run.py:28-33
- [4] code: garura:core/components/commands/merge-work/SKILL.md:122-135
- [5] code: garura:core/config.yaml:205-206
- [6] person: statement-2026-12-28-features-8-to-13.md:21
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-several-issues/feature.md:40-42
- [8] code: garura:core/components/commands/merge-work/scripts/merge_run.py:433-464
- [9] code: garura:core/components/commands/merge-work/scripts/merge_run.py:465-505
- [10] code: garura:core/components/commands/merge-work/SKILL.md:134-141
- [11] document: garura:core/components/commands/merge-work/reference/ice.md:59
- [12] code: garura:core/components/commands/merge-work/SKILL.md:80-81
- [13] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:264-276
- [14] document: garura:README.md:258
- [15] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-several-issues/feature.md:4-11
- [16] code: garura:core/components/commands/merge-work/scripts/merge_run.py:611-628
- [17] code: garura:core/components/commands/merge-work/scripts/changelog.py:22-27
- [18] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-several-issues/feature.md:23-25
- [19] code: garura:core/components/commands/merge-work/scripts/merge_run.py:298-320
- [20] code: garura:core/components/commands/merge-work/scripts/merge_run.py:586-608
- [21] code: garura:core/components/commands/_shared/tracker.py:182-188
- [22] code: garura:core/components/commands/merge-work/scripts/merge_run.py:21-23
- [23] code: garura:core/components/commands/merge-work/scripts/changelog.py:22-24
- [24] person: statement-2026-12-25.md:19
- [25] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:39-45
- [26] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:59-63
- [27] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:65-69
- [28] code: garura:core/components/commands/merge-work/scripts/changelog.py:125-137
- [29] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:124-136
- [30] person: statement-2026-12-28-features-8-to-13.md:9
- [31] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:249-257
- [32] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:258-263
- [33] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:428-438
- [34] code: garura:core/components/commands/merge-work/SKILL.md:28-30
- [35] code: garura:core/components/commands/merge-work/scripts/merge_run.py:16-27
- [36] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:473-485
- [37] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:634-644
- [38] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:645-653
- [39] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:654-660
- [40] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:666-675
- [41] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:676-687
- [42] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:515-524
- [43] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:525-533
- [44] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:549-559
- [45] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:560-568
- [46] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:542-548
- [47] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:604-627
- [48] person: statement-2026-12-28.md:4
- [49] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:1005-1022
- [50] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-several-issues/feature.md:28-31
- [51] code: garura:core/components/commands/merge-work/SKILL.md:3
- [52] test: garura:core/components/commands/_shared/test_tracker.py:46-54
- [53] test: garura:core/components/commands/_shared/test_tracker.py:58-60
- [54] test: garura:core/components/commands/_shared/test_tracker.py:63-64
- [55] code: garura:core/components/commands/_shared/tracker.py:77
- [56] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:47-57
- [57] code: garura:core/components/commands/merge-work/scripts/changelog.py:341-354
- [58] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:96-116
- [59] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:75-79
- [60] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:118-121
- [61] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:587-603
- [62] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:628-633
- [63] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:1023-1031
- [64] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-land-several-issues/feature.md:35-37
