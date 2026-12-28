# Feature: Open, check and merge pull requests

Serves: bi-49   ·   Stage: confirmed - 2026-12-28

## Intent
A command opens the pull request of a branch, keeps it up to date, reads where it stands, and merges it only while its head is still the commit that was checked, in the same way on GitHub, on GitLab and on this machine, so what lands is what was reviewed [1] [2] [3] [4] [5].

## Context
- Who: the product, for /review-work, /fix-work, /merge-work, /view-work and /learn-work (A10) [2] [3] [4] [6] [7] [8] [9]; a merge comes after the person's yes, unless the project turned that stop off [5] [10]. For the names of changed files, also the quality guard, the rollback plan and the run records [11].
- Depends on: A10.
- Read first: bi-49; the capability's rules; Choose where issues and pull requests are kept; Merge the work and clean up after it.
- Out of scope: the text of a pull request or a comment, whether one is already open on the host, and Garura's own verdict (C7); the ready check, the yes and deleting the branch (C8); what each command does with the changed files (C5 to C8, C19).

## Expectation
- What the person sees and enters:
  - To open: the branch, or the one checked out; the base; a title; a body; a draft or not [2].
  - To change: the number, and a title, a body or a comment [3] [12].
  - To read one: a number, a branch, or none for the branch checked out [4]. To find them all: an issue's number, or a branch [7].
  - To merge: the number, the style, squash, merge or rebase, and the head commit that was checked [5] [8].
- When it is refused:
  - Open a pull request > one open already
  - Open a pull request > no such branch
  - Open a pull request > no other base
  - Reach the tracker > the host could not say or refused
  - Change a pull request > no such local one
  - Find pull requests > neither
  - Merge a pull request > a style it does not know
  - Merge a pull request > the head moved
  - Merge a pull request > not open
  - Merge a pull request > it conflicts
  - Merge a pull request > nothing new
  - Merge a pull request > the base cannot move
- What the product keeps:
  - On the host, the pull request; locally, a file in the issue's folder with the branch, base, title, body, state open, draft, head commit, the time and no comments yet [13] [14].
  - The new title, body or comment on the tracker; locally, in its file, each comment with who, what and when, and the head commit as it is now [15] [16].
  - The merge on the host; its merge commit is read back with the pull request [5].
  - Locally, the pull request as merged; each open local issue its body closes, closed with a comment naming the merge [17] [18].
  - Locally, the commit and the command a pass of the checks was for, so it is not run again [19].
- What it sends:
  - The number and address of the pull request [2].
  - The review, approved, changes requested or none, and why an approval does not count [6].
  - Pass, fail, pending or none, and each check with its state [9].
  - After a merge on this machine, the merge commit, the style used, and why it differs [17].
- Rules:

  **Opening the one pull request of a branch**
  - A local pull request takes the number of the issue in its branch's name, else of the issue its body closes; when that number already has one, it takes the next free number [20] (fn-choose-where-work-is-kept).
  - A local base must be a branch here, other than the branch itself [14].

  **Keeping it up to date**
  - An empty title keeps the one there; a body is changed only when one is given [15] [21].
  - On GitHub the body is changed through the pull request's own issue when the owner and name are known [21].

  **Seeing where it stands**
  - It gives the facts of DATA.md's pull request on the tracker; whether it merges is yes, no or unknown [22].
  - A comment's author may write when GitHub says owner, member or collaborator, or it is the account that runs; on GitLab only a comment holding a review or QA verdict is looked up, and a member who may push counts; unknown when the host does not say [23] [24].
  - A local pull request's head follows its branch while open; whether it merges is worked out by git with no file touched [25] [26].

  **When an approval counts**
  - On GitHub, the host's decision must read approved, and the last review of a writer must approve the head commit [27].
  - On GitLab, an approval counts when the project resets approvals on a push, or when it is newer than the last push; when the host cannot say which came first, it does not count [28].
  - A local pull request has no review of the host: it reads none [25].

  **Finding every pull request of an issue or a branch**
  - A pull request belongs to an issue when its branch is a kind, a slash and the number then a hyphen, or its title or body names the number with a # sign, and no longer number [29].
  - At most 50 come back [7].

  **Its checks**
  - On GitHub, any failed, cancelled or timed-out check is a fail, else any waiting one is pending, else a pass; skipped counts as a pass; no check at all is none [30].
  - On GitLab the head's pipeline decides: success, skipped or manual pass, failed or cancelled fail, any other pending, none when there is none [31].
  - Locally the test command is the one the technical design names; with none, it is none, with a note [19].
  - Locally, when the branch checked out is not the head, it reads fail, "tests not run" [19].

  **Merging only the head that was checked**
  - With no style given, the project's merge style is used [32].
  - On a host the check of the head is the host's own: it merges only if the head is still that commit [5] [33].
  - On GitLab, merge is the host's plain merge [33].

  **Merging on this machine**
  - A squash makes one commit titled with the pull request's number, listing the branch's commits [34].
  - A rebase lands as a merge commit, with a note why: a rebase would give the reviewed commits new ids [35].
  - A base checked out in a folder moves there with its files; else only the branch moves [36].

  **The names of changed files**
  - A list of names is asked for with each name ended by a null, never one per line [11] [37].
  - A change read line by line is asked for with names unquoted and the usual a/ and b/ prefixes, whatever the person set [11].
- Acceptance criteria:

  **Opening the one pull request of a branch**
  - Given a branch on GitHub, when its pull request is opened into main, then its number and address come back [2] (proven by [38])
  - Given branch feature/1-book with an open local pull request, when another is opened for it, then it is refused [14] (proven by [39])
  - Given local branch feature/1-book, when its pull request is opened, then its number is 1 and its head is the branch's last commit [20] (proven by [39])
  - Must never: a local pull request is opened into its own branch or a base that is not here [14] (proven by [39])
  - Must never: a local pull request is opened for a branch that is not here [14] (proven by [39])

  **Keeping it up to date**
  - Given GitHub pull request 8, when its body becomes "new" and a verdict is commented, then both are on the host [21] (proven by [38])
  - Given a local pull request, when its body changes and "Verdict" is commented, then reading it gives the new body and that comment [15] (proven by [39])
  - Must never: a comment goes to a local pull request that is not there [15] (proven by [40])
  - Must never: a local comment on a pull request becomes a commit on the branch it reviews [41] (proven by [42])

  **Seeing where it stands**
  - Given a merged GitHub pull request, when it is read, then it says merged with its merge commit [22] (proven by [43])
  - Given comments by an owner, a stranger and the running account, when they are read, then they are marked may write, may not, may write [23] (proven by [44])
  - Given a local branch with a new commit, when its pull request is read, then the head is that commit [25] (proven by [39])
  - Must never: a host that could not answer is read as no pull request [4] (proven by [45])
  - Must never: a GitLab verdict's author is marked a member when the host did not say [24] (proven by [46])

  **When an approval counts**
  - Given a lead's approval of an older commit, when the pull request is read, then the review is none, naming that commit [27] (proven by [47])
  - Given the same lead's later approval of the head, when it is read, then it is approved [27] (proven by [47])
  - Given a GitLab approval before the last push, when it is read, then it is none, "approved before the last push" [28] (proven by [48])
  - Must never: an approval dismissed, or given by someone who may not write, counts [27] (proven by [47])
  - Must never: a GitLab approval counts when the host cannot tell it from the last push [28] (proven by [48])

  **Finding every pull request of an issue or a branch**
  - Given pull request 7 merged and 9 open for issue 12, and 8 for issue 120, when issue 12's are found, then 9 then 7 come back, and not 8 [29] (proven by [49])
  - Given a branch, when its pull requests are found, then a merged one comes back [7] (proven by [50])
  - Given a local issue with a merged and a newer open pull request, when they are found, then both come back, the newer first [7] (proven by [51])
  - Must never: a pull request whose number only starts with the issue's is counted [29] (proven by [49])
  - Must never: a search with neither an issue nor a branch runs [7] (proven by [52])

  **Its checks**
  - Given one passing and one failing check on GitHub, when they are read, then fail [30] (proven by [53])
  - Given a running GitLab pipeline, when it is read, then pending [31] (proven by [54])
  - Given a local design with a test command that passes, when the checks are read twice on one head, then pass both times, the command run once [19] (proven by [55])
  - Must never: a host error reads as no checks [9] (proven by [53])
  - Must never: a local pass is given for a head that was not checked out [19] (proven by [55])

  **Merging only the head that was checked**
  - Given each style and a checked head, when GitHub pull request 7 is merged, then the host is asked to merge only at that head, in that style [5] (proven by [56])
  - Given GitLab merge request 3, when it is merged as a squash at head abc, then the host is asked for exactly that [33] (proven by [57])
  - Given no style typed, when a merge is asked for, then the project's style is used [32] (proven by [58])
  - Must never: a merge deletes the branch [5] (proven by [56])
  - Must never: a style other than squash, merge or rebase reaches the host [59] (proven by [56])

  **Merging on this machine**
  - Given an open pull request with two commits, when it is squashed, then the base gains one commit, the issue closes and the checked-out branch stays [34] (proven by [60])
  - Given rebase, when it merges, then a merge commit lands with a note [35] (proven by [61])
  - Given a base checked out in another folder, when it merges, then that folder holds the new files and is clean [36] (proven by [62])
  - Must never: a conflict or a moved head moves the base or changes a file [8] (proven by [63])
  - Must never: one pull request merges twice [17] (proven by [60])

  **The names of changed files**
  - Given "src/café au lait.py" changed, a Japanese-named test deleted and a new file, with the person's setting that drops a diff's prefixes, when the quality guard reads the change, then it sees all three, the test as deleted [11] (proven by [64])
  - Given the same change, when /fix-work and an agent's brief read it, then each names the three files and their states [37] (proven by [65])
  - Given a committed change to that file, when the rollback plan and the reviewers read it, then they see its added and removed lines [11] (proven by [66])
  - Must never: a file whose name has a space or a letter outside English goes unseen [11] (proven by [64] [65])
  - Must never: a run record with such a name is counted as other work [11] (proven by [67])
- Example: /review-work opens the clinic's local pull request 1 from feature/1-book into main and comments its verdict on it. /merge-work runs the test command the clinic's design names on that head, keeps the pass, and squashes it into main as "Book a visit (#1)"; issue 1 closes, naming the commit. On GitHub the lead approved commit aaa111 and a fix pushed bbb222: /merge-work reads no approval until the lead approves again. Later, /learn-work finds pull request 7, merged as fff999, for issue 12.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-19-to-26.md:7
- [2] code: garura:core/components/commands/_shared/tracker.py:561-579
- [3] code: garura:core/components/commands/_shared/tracker.py:581-597
- [4] code: garura:core/components/commands/_shared/tracker.py:602-622
- [5] code: garura:core/components/commands/_shared/tracker.py:747-759
- [6] code: garura:core/components/commands/_shared/tracker.py:52-54
- [7] code: garura:core/components/commands/_shared/tracker.py:710-733
- [8] code: garura:core/components/commands/_shared/local_tracker.py:24-26
- [9] code: garura:core/components/commands/_shared/tracker.py:766-782
- [10] person: Q9
- [11] code: garura:core/components/commands/_shared/git_plain.py:1-11
- [12] code: garura:core/components/commands/_shared/tracker.py:735-741
- [13] code: garura:core/components/commands/_shared/local_tracker.py:10-11
- [14] code: garura:core/components/commands/_shared/local_tracker.py:326-348
- [15] code: garura:core/components/commands/_shared/local_tracker.py:350-356
- [16] code: garura:core/components/commands/_shared/local_tracker.py:371-374
- [17] code: garura:core/components/commands/_shared/local_tracker.py:402-421
- [18] code: garura:core/components/commands/_shared/issue_id.py:41
- [19] code: garura:core/components/commands/_shared/local_tracker.py:376-399
- [20] code: garura:core/components/commands/_shared/local_tracker.py:15-17
- [21] code: garura:core/components/commands/_shared/tracker.py:585-592
- [22] code: garura:core/components/commands/_shared/tracker.py:47-51
- [23] code: garura:core/components/commands/_shared/tracker.py:315-319
- [24] code: garura:core/components/commands/_shared/tracker.py:321-345
- [25] code: garura:core/components/commands/_shared/local_tracker.py:314-321
- [26] code: garura:core/components/commands/_shared/local_tracker.py:305-312
- [27] code: garura:core/components/commands/_shared/tracker.py:624-639
- [28] code: garura:core/components/commands/_shared/tracker.py:663-686
- [29] code: garura:core/components/commands/_shared/tracker.py:728-732
- [30] code: garura:core/components/commands/_shared/tracker.py:791-800
- [31] code: garura:core/components/commands/_shared/tracker.py:783-789
- [32] code: garura:core/components/commands/_shared/tracker.py:930
- [33] code: garura:core/components/commands/_shared/tracker.py:760-764
- [34] code: garura:core/components/commands/_shared/local_tracker.py:423-449
- [35] code: garura:core/components/commands/_shared/local_tracker.py:71-76
- [36] code: garura:core/components/commands/_shared/local_tracker.py:451-463
- [37] code: garura:core/components/commands/fix-work/scripts/fix_common.py:70-72
- [38] test: garura:core/components/commands/_shared/test_tracker.py:362-371
- [39] test: garura:core/components/commands/_shared/test_tracker.py:651-668
- [40] test: garura:core/components/commands/_shared/test_tracker.py:743-757
- [41] code: garura:core/components/commands/_shared/local_tracker.py:19-22
- [42] test: garura:core/components/commands/_shared/test_tracker.py:630-639
- [43] test: garura:core/components/commands/_shared/test_tracker.py:304-308
- [44] test: garura:core/components/commands/_shared/test_tracker.py:432-436
- [45] test: garura:core/components/commands/_shared/test_tracker.py:456-464
- [46] test: garura:core/components/commands/_shared/test_tracker.py:438-443
- [47] test: garura:core/components/commands/_shared/test_tracker.py:466-475
- [48] test: garura:core/components/commands/_shared/test_tracker.py:477-496
- [49] test: garura:core/components/commands/_shared/test_tracker.py:329-339
- [50] test: garura:core/components/commands/_shared/test_tracker.py:341-345
- [51] test: garura:core/components/commands/_shared/test_tracker.py:717-724
- [52] test: garura:core/components/commands/_shared/test_tracker.py:358-360
- [53] test: garura:core/components/commands/_shared/test_tracker.py:390-401
- [54] test: garura:core/components/commands/_shared/test_tracker.py:403-406
- [55] test: garura:core/components/commands/_shared/test_tracker.py:726-741
- [56] test: garura:core/components/commands/_shared/test_tracker.py:381-388
- [57] test: garura:core/components/commands/_shared/test_tracker.py:373-379
- [58] test: garura:core/components/commands/_shared/test_tracker.py:785-788
- [59] code: garura:core/components/commands/_shared/tracker.py:752-753
- [60] test: garura:core/components/commands/_shared/test_tracker.py:670-685
- [61] test: garura:core/components/commands/_shared/test_tracker.py:687-693
- [62] test: garura:core/components/commands/_shared/test_tracker.py:695-701
- [63] test: garura:core/components/commands/_shared/test_tracker.py:703-715
- [64] test: garura:core/components/commands/_shared/test_git_names.py:61-66
- [65] test: garura:core/components/commands/_shared/test_git_names.py:68-82
- [66] test: garura:core/components/commands/_shared/test_git_names.py:84-95
- [67] test: garura:core/components/commands/_shared/test_git_names.py:97-101
