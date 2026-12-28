# Feature: Open issues and keep them up to date

Serves: bi-49   ·   Stage: confirmed - 2026-12-28

## Intent
A command reads, opens, comments on, changes and closes the issues of the work in the same way on every tracker, so an issue always says what the work is and where it stands [1] [2] [3] [4].

## Context
- Who: the product, for a developer's command, such as /shape-work, /fix-work, /merge-work or /learn-work (A10) [2] [3] [4]. For what is approved and not built: a person who reads the plan [5], the person who approved the writes [6], the developer who reported a defect [7], and a team lead, who names the trackers and sets up the project (A9) [8] [9].
- Depends on: A9, A10, Q24.
- Read first: bi-49; the capability's rules; Choose where issues and pull requests are kept.
- Out of scope: which issue a command chooses, whether an issue is needed and which kind a piece of work is given (C4, C6, C11); what a comment says (each command); finding a defect's cause (C6); what the approved writes are and who approves them (C4); what the business intents say (C1).

## Expectation
- What the person sees and enters:
  - To read: a number, a label or words [2].
  - To open: a title, a body, a kind and labels; an empty label is left out [3] [10].
  - To keep it up to date: the issue's number and a comment, a new body, or a close with an optional comment and a reason, completed or not planned [4] [11].
  - R71, approved and not built yet: the defect in the person's words; the story is the one whose work brought it in [7].
  - R72, approved and not built yet: the tracker of the intents and the tracker of the work, in the settings [8].
  - R73, approved and not built yet: each kind with its meaning, when the project is set up [9].
  - R68 and R69, approved and not built yet: nothing beyond the approval of the writes; an item's status changes when its issue closes [5] [6].
- When it is refused:
  - Reach the tracker > the host could not say or refused
  - Read an issue > a local issue with no front matter
  - Change an issue > no such local issue
  - Change an issue > its body on GitHub with no owner and name
- What the product keeps:
  - The issue; locally, as a file (DATA.md, An issue on the tracker) [12].
  - The comment, the body or the closed state on the tracker; locally, comments in their own file, oldest first, each with its time and the name in the machine's git settings [13] [14].
  - R68, approved and not built yet: the item's status in the plan (DATA.md, An item of a plan) [5].
  - R69, approved and not built yet: the record of approved tracker writes, as DATA.md names it [6].
  - R71, approved and not built yet: the filed defect issue, with its parent and its severity (DATA.md, A filed defect issue) [7].
  - R72, approved and not built yet: the trackers of a project; each piece of work with its link to its intent (DATA.md, The trackers of a project) [8].
  - R73, approved and not built yet: the meaning of each kind of work item [9].
- What it sends:
  - On GitHub the new issue is given to the account that runs the command [10]; nothing goes beyond the tracker.
  - R69, approved and not built yet: each approved write to the tracker, once [6].
  - R71, approved and not built yet: the Bug, to the tracker [7].
  - R72, approved and not built yet: the link, on the work's tracker [15].
- Rules:

  **Reading issues**
  - An issue gives its number, title, open or closed, body, address, labels and type; asked for, its comments, oldest first, every page of them [16] [17].
  - A local search gives the open issues sharing a word of three letters or more with the words, the most shared first [18].
  - A local issue a person wrote by hand is read [19].

  **Opening an issue with its kind**
  - On GitHub the kind goes in the issue's type field; where the repository has no types, it becomes a label in small letters instead (Q24) [20].
  - On GitLab the kind is always a label [21].
  - Locally the kind is kept as the type [12] [22].

  **Commenting on an issue, changing it and closing it**
  - On GitHub a close records its reason; GitLab and the local files keep only that it closed [11] [23].
  - On GitLab the closing comment is added first, then the issue closes [11].
  - A local comment keeps its words exactly, also words that look like the start of another comment [24].

  **An item of a plan follows its own issue (R68, approved and not built yet)**
  - The recommendations R68, R69, R71, R72 and R73 were approved on 2026-12-21 [25].
  - R68, approved and not built yet: An issue closed as done makes its item Done; one closed as not planned makes it Dropped [5].
  - R68, approved and not built yet: An item above is never closed because every item under it closed [26].
  - R68: Today Garura does not do this; it did once, and dropped it [27].

  **Each approved write lands once (R69, approved and not built yet)**
  - R69, approved and not built yet: Each write is recorded as made before the next one starts [6].
  - R69, approved and not built yet: A run again after a stop starts at the first write not yet made [6].
  - R69: Today Garura does not do this; it did once, and dropped it [28].

  **A defect under the story that brought it in (R71, approved and not built yet)**
  - R71, approved and not built yet: The parent is a real link of the tracker, never a label [7].
  - R71, approved and not built yet: Each defect has one severity [7] [29].
  - R71: Today a defect is filed with no parent and no severity [3].

  **Work linked to its intent across trackers (R72, approved and not built yet)**
  - R72, approved and not built yet: The link is the tracker's own parent and child link, never a label [15].
  - R72: Today the settings name one tracker, and an older setting of two is read as the tracker of the work [30].

  **What each kind of work item means (R73, approved and not built yet)**
  - R73, approved and not built yet: One meaning for each kind [9].
  - R73: Today no part says what each kind means [31].
- Acceptance criteria:

  **Reading issues**
  - Given an issue with a member's comment, when it is read with comments, then the comment has its author, words, time and member mark [16] (proven by [32])
  - Given one open issue with the label bug among others, when those with that label are listed, then only it comes back [2] (proven by [33])
  - Given local issues "Patients book visits" and "Export the day", when "book a visit" is searched, then only the first comes back [18] (proven by [33])
  - Must never: a host that cannot be reached is read as no issue [2] (proven by [34])
  - Must never: a local issue file with no front matter is read as an empty issue [19] (proven by [35])

  **Opening an issue with its kind**
  - Given a GitHub repository with types, when a Bug is opened, then its type is Bug and its labels are those given [20] (proven by [36])
  - Given a GitHub repository with no types, when a Task is opened, then it carries the label task and no type [20] (proven by [37])
  - Given GitLab, when a Bug is opened, then it carries the label bug [21] (proven by [38])
  - Given a local project, when a Bug is opened, then its file holds the type and the body as given [12] (proven by [39])
  - Must never: a kind is lost because the host has no type field [20] (proven by [37])
  - Must never: the kind's label is added when the issue already carries it [20] (not proven by a test)

  **Commenting on an issue, changing it and closing it**
  - Given a GitHub issue, when it is closed as not planned with no comment, then the host records not planned [11] (proven by [40])
  - Given a local issue, when it is closed with "Landed.", then it reads closed and "Landed." is its comment [23] (proven by [33])
  - Given a local comment that holds a line like a new comment's mark, when the comments are read, then it is one comment, as written [24] (proven by [41])
  - Must never: a comment goes to a local issue that is not there [4] (proven by [33])
  - Must never: a refusal of the host reads as done [13] (proven by [42])

  **An item of a plan follows its own issue (R68, approved and not built yet)**
  - R68, approved and not built yet: Given an item whose issue closes as done, when the plan is read, then the item is Done [5] (not proven by a test)
  - R68, approved and not built yet: Given an item whose issue closes as not planned, when the plan is read, then the item is Dropped [5] (not proven by a test)
  - Must never: R68, approved and not built yet: an item is set Done because the items under it are done [5] [26] (not proven by a test)
  - Must never: R68, approved and not built yet: an item's status changes while its own issue is open [5] (not proven by a test)

  **Each approved write lands once (R69, approved and not built yet)**
  - R69, approved and not built yet: Given three approved writes and a stop after the second, when the run goes again, then only the third is made [6] (not proven by a test)
  - R69, approved and not built yet: Given every write made, when the run goes again, then nothing is sent [6] (not proven by a test)
  - Must never: R69, approved and not built yet: a run again makes an issue a second time [6] (not proven by a test)
  - Must never: R69, approved and not built yet: a write nobody approved is made [6] (not proven by a test)

  **A defect under the story that brought it in (R71, approved and not built yet)**
  - R71, approved and not built yet: Given a defect brought in by the story "Book a visit", when it is filed, then it is a Bug under that story [7] (not proven by a test)
  - R71, approved and not built yet: Given a filed defect, when it is read, then it shows one severity [7] (not proven by a test)
  - Must never: R71, approved and not built yet: a defect is filed with no severity [7] (not proven by a test)
  - Must never: R71, approved and not built yet: a defect hangs under a story by a label only [7] (not proven by a test)

  **Work linked to its intent across trackers (R72, approved and not built yet)**
  - R72, approved and not built yet: Given intents on one tracker and work on another, when a story is filed, then it hangs under its intent [15] (not proven by a test)
  - R72, approved and not built yet: Given one tracker named for both, when a story is filed, then it hangs under its intent on that tracker [15] (not proven by a test)
  - Must never: R72, approved and not built yet: work is filed with no link to the intent it serves [15] (not proven by a test)
  - Must never: R72, approved and not built yet: the link is only a label or a word in the title [15] (not proven by a test)

  **What each kind of work item means (R73, approved and not built yet)**
  - R73, approved and not built yet: Given a team setting up its project, when the set-up runs, then each kind is shown with its meaning [9] (not proven by a test)
  - R73, approved and not built yet: Given a kind Garura files, when a person looks it up, then it has exactly one meaning [9] (not proven by a test)
  - Must never: R73, approved and not built yet: a kind Garura files has no meaning written [9] (not proven by a test)
  - Must never: R73, approved and not built yet: one kind has two meanings [9] (not proven by a test)
- Example: /fix-work reads issue 12 with its comments; on GitLab, 101 comments over two pages all come back. It files "Booked twice" in a project with no tracker, where it is local issue 2, type Bug. On GitHub, /merge-work closes issue 12 with "Landed in abc.", as completed.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-19-to-26.md:7
- [2] code: garura:core/components/commands/_shared/tracker.py:362-466
- [3] code: garura:core/components/commands/_shared/tracker.py:468-495
- [4] code: garura:core/components/commands/_shared/tracker.py:513-534
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:29
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:30
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:32
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:6
- [9] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:35
- [10] code: garura:core/components/commands/_shared/tracker.py:474-479
- [11] code: garura:core/components/commands/_shared/tracker.py:536-549
- [12] code: garura:core/components/commands/_shared/local_tracker.py:7-8
- [13] code: garura:core/components/commands/_shared/tracker.py:261-265
- [14] code: garura:core/components/commands/_shared/local_tracker.py:266-272
- [15] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:34
- [16] code: garura:core/components/commands/_shared/tracker.py:45-46
- [17] code: garura:core/components/commands/_shared/tracker.py:304-312
- [18] code: garura:core/components/commands/_shared/local_tracker.py:252-257
- [19] code: garura:core/components/commands/_shared/local_tracker.py:173-207
- [20] code: garura:core/components/commands/_shared/tracker.py:497-511
- [21] code: garura:core/components/commands/_shared/tracker.py:480-485
- [22] code: garura:core/components/commands/_shared/local_tracker.py:259-264
- [23] code: garura:core/components/commands/_shared/local_tracker.py:277-281
- [24] code: garura:core/components/commands/_shared/local_tracker.py:227-235
- [25] person: statement-2026-12-21-c21-recs.md:1
- [26] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:44
- [27] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:65-66
- [28] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:65
- [29] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:41
- [30] code: garura:core/components/commands/_shared/settings.py:139-142
- [31] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:43
- [32] test: garura:core/components/commands/_shared/test_tracker.py:203-212
- [33] test: garura:core/components/commands/_shared/test_tracker.py:604-618
- [34] test: garura:core/components/commands/_shared/test_tracker.py:456-464
- [35] test: garura:core/components/commands/_shared/test_tracker.py:594-602
- [36] test: garura:core/components/commands/_shared/test_tracker.py:156-161
- [37] test: garura:core/components/commands/_shared/test_tracker.py:163-168
- [38] test: garura:core/components/commands/_shared/test_tracker.py:170-184
- [39] test: garura:core/components/commands/_shared/test_tracker.py:577-587
- [40] test: garura:core/components/commands/_shared/test_tracker.py:186-192
- [41] test: garura:core/components/commands/_shared/test_tracker.py:620-628
- [42] test: garura:core/components/commands/_shared/test_tracker.py:198-201
