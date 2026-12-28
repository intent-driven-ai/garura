# Feature: Turn a feature into an issue on its own branch

Serves: bi-41   ·   Stage: confirmed - 2026-12-28

## Intent
The feature a person wants to work on gets exactly one issue, found or made once, on one branch named after it that holds what the earlier commands left, and the issue links to its plan; with code repositories set the home gets no branch; the model and the design are never turned into the issue [1] [2] [5] [6] [7] [21].

## Context
- Who: the tech lead or developer who starts the run; the product asks the tracker, or keeps the issue as a file when there is none [3] [4], and does the branch, the commit and the link on its own [5] [6] [7]. For what is approved and not built: a tech lead or developer says yes to a cut into stories (R8) and to each change of the work items (R9) [8] [9].
- Depends on: A47.
- Read first: bi-41; the capability's rules.
- Out of scope: the plan's detail; the plan's own commit, made at the end of the run; pushing the branch, which a later command does; the issue's own words, which stay as they are; running the work items, their order and their status [10]; a chore, a bug or a spike under a story.

## Expectation
- What the person sees and enters:
  - An issue number, or a few words; with neither, the title and summary come from the product's own README [3] [11].
  - Of the branch nothing; without a remote, one line saying the pull was skipped [5].
  - Of the commit nothing; when it stops, the files it names, and they commit them or set them aside [6].
  - R8, approved and not built yet: the epics and stories proposed for the features they want worked on; they say yes, or what to change [8] [12].
  - R9, approved and not built yet: the changes proposed to the work items in one working session, and any feature found during the work; they approve once, or say what to change [9] [13].
- When it is refused:
  - Find the issue > closed
  - Find the issue > missing
  - Find the issue > no match and no summary
  - Find the issue > two equal matches
  - Put the work on its branch > a name outside the rules
  - Put the work on its branch > git refuses
  - Commit the model and the design > off the issue's branch
  - Commit the model and the design > another file
  - Commit the model and the design > a secret
- What the product keeps:
  - The issue of the work [14], with one line in its body: "Plan:" and the link to the plan on the branch [15].
  - The branch, named feature/<the issue's number>-<the title in lower case, joined by hyphens, at most 40 characters> [16] [17].
  - One commit, "docs: the product model and the design for #<n>", with no attribution line [18] [19].
  - R8, approved and not built yet: a work item for each slice and one for each of its features [8].
  - R9, approved and not built yet: the work items, changed; a found feature in the model, its slice and its epic [9] [13].
- What it sends:
  - One new issue, only when none was found [14].
  - After the yes to the plan, the changed body to the tracker; where the tracker cannot change a body, a comment with the link [15].
  - R8 and R9, approved and not built yet: the epics, the stories and the changed work items to the tracker, after the person's yes [12] [9].
- Rules:

  **The issue**
  - The order: the number typed, else the branch's, else the best open title match sharing six tenths of its words, else one new issue [14].
  - A closed issue never matches a title [14].
  - Typed words that match no issue pass no summary, so nothing is created and the run stops: suspected defect D4 [3] [14] [20].

  **The branch**
  - On the issue's branch already, it stays; a branch of that name here or on the remote is switched to; else the default branch is pulled and the branch cut from it [17].
  - With code repositories set, none of this runs: the home stays on the branch it is on (A47), and a repository's is cut when its first task begins [21].
  - It never force-pushes, deletes or moves a branch, and never stashes [17].

  **The commit of what the earlier commands left**
  - What it commits: the files of every product's model, screens and design (the quality bar and the decision records too), the project's notes for Garura, and the earlier commands' run records and questions [18].
  - A file git ignores is never in the way [18].

  **The link to the plan**
  - The link points to the plan on the work's branch, in the project's own host; without a known address, the plan's path and the branch's name [22].
  - A later run replaces its own line, so the body holds one link; an unchanged link changes nothing [15].

  **Vertical slices, one story for each feature**
  - R8, approved and not built yet: The work is always split along a vertical slice: an ordered group of features, from any capabilities, that one person can test end to end on one screen or surface [8] [23].
  - R8, approved and not built yet: Each story is the one issue its feature becomes (C4) [2].
  - R8, approved and not built yet: An epic's title says what a person can see the product do [8].
  - R8, approved and not built yet: A story is written from the intent, context and expectation of its feature and of its capability [24].
  - R8: It was built once and dropped with the plan plays [25].

  **Work items in step with the model**
  - R9, approved and not built yet: The intent and the model change while work goes on, so the work items follow them [26].
  - R9, approved and not built yet: Epics, stories, chores, bugs and spikes are added, moved, renamed and rewritten in one working session, on one approval [9].
  - R9, approved and not built yet: A feature found while the work goes on goes into the product model, its slice and its epic, on one approval [13].
  - R9: It was built once and dropped with the plan plays [27].
- Acceptance criteria:

  **The issue**
  - Given a typed number, when the run starts, then that issue is read and nothing is created [14] (proven by [28])
  - Given a matching open title, when the run starts, then that issue is used [14] (proven by [29])
  - Given no match and a summary, when the run starts, then one issue is created whose one-paragraph body names where the plan is kept [14] (proven by [30])
  - Given two equal matches, when the run starts, then the person picks [14] (proven by [31])
  - Must never: a second issue is created for work that already has one [14] (proven by [28] [29])
  - Must never: a closed issue is used [14] (proven by [32])

  **The branch**
  - Given no branch for the issue, when the work is put on its branch, then it is cut from the default branch [17] (proven by [33])
  - Given the branch exists, when the work is put on it again, then it is switched to, not cut [17] (proven by [33])
  - Given a repository with no remote, when the branch is cut, then the pull is skipped [17] (proven by [34])
  - Given code repositories set, when the plan is made, then none is cut, there or in the home [21] (A47) (not proven by a test)
  - Must never: a branch is cut with a name outside the rules [17] (proven by [35])
  - Must never: the branch is cut by an agent rather than the script [5] (proven by [36])

  **The commit of what the earlier commands left**
  - Given the model and the design left uncommitted, when the run commits them, then they land as one commit and the tree is clean [18] (proven by [19])
  - Given the earlier commands' run records, when the run commits, then they go in the same commit [18] (proven by [37])
  - Given nothing uncommitted, when the run commits, then nothing is committed [18] (proven by [38])
  - Must never: a file outside those places is committed; the run stops and names it [18] (proven by [39])
  - Must never: a file that looks like a secret is committed, or its secret printed [18] (proven by [40])

  **The link to the plan**
  - Given an approved plan, when the issue is marked, then its body gets one line linking to the plan [15] (proven by [41])
  - Given a tracker that cannot change a body, when the issue is marked, then the link goes in a comment [15] (proven by [42])
  - Given an issue kept as a file, when it is marked, then its body names the plan and the branch [22] (proven by [4])
  - Must never: the body holds two links to the plan [15] (proven by [41])
  - Must never: the issue's own words are changed [15] (proven by [41])

  **Vertical slices, one story for each feature**
  - R8, approved and not built yet: Given features that form two slices, when the work is cut, then two epics are made, each with one story for each of its features [8] (not proven by a test)
  - R8, approved and not built yet: Given a feature, when its story is written, then it rests on its feature's and its capability's intent, context and expectation [24] (not proven by a test)
  - Must never: R8, approved and not built yet: a split cuts across a slice, so a piece cannot be tested end to end [23] (not proven by a test)
  - Must never: R8, approved and not built yet: an epic or a story is made before the person's yes [12] (not proven by a test)

  **Work items in step with the model**
  - R9, approved and not built yet: Given a feature page that changed while its story is open, when the work items are brought in step, then the story is rewritten from the new page on one approval [9] [26] (not proven by a test)
  - R9, approved and not built yet: Given a feature found during the work, when it is approved, then it is in the model, its slice and its epic [13] (not proven by a test)
  - Must never: R9, approved and not built yet: a work item changes without the person's approval [9] (not proven by a test)
  - Must never: R9, approved and not built yet: a found feature gets a work item but no page in the model [13] (not proven by a test)
- Example: "patients book their own visits" matches open issue #12, so it is used. Its work goes on feature/12-patients-book-their-own-visits, cut from a freshly pulled main; the screens and the design left uncommitted land there as one commit, and after the yes the issue's body ends with "Plan:" and the link.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:8
- [2] person: answers-c4-2026-12-16.md:1
- [3] code: garura:core/components/commands/shape-work/SKILL.md:28-38
- [4] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:338-360
- [5] code: garura:core/components/commands/shape-work/SKILL.md:46-51
- [6] code: garura:core/components/commands/shape-work/SKILL.md:52-54
- [7] code: garura:core/components/commands/shape-work/SKILL.md:110-111
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:9
- [9] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:16
- [10] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:40
- [11] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:111-121
- [12] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:14
- [13] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:17
- [14] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:142-171
- [15] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:185-207
- [16] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:89-97
- [17] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:124-139
- [18] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:210-295
- [19] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:188-200
- [20] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:111-115
- [21] person: statement-2026-12-25.md:9
- [22] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:174-182
- [23] person: answers-c4-2026-12-16.md:2
- [24] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:10
- [25] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:93
- [26] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/turn-intents-into-work/capability.md:38
- [27] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:65
- [28] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:68-73
- [29] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:88-92
- [30] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:99-109
- [31] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:117-122
- [32] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:82-97
- [33] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:298-304
- [34] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:310-311
- [35] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:306-308
- [36] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:702-709
- [37] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:202-211
- [38] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:265-268
- [39] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:238-247
- [40] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:257-263
- [41] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:145-157
- [42] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:159-163
