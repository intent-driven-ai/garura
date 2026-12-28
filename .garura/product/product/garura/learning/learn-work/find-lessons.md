# Feature: Find the lessons in the merged work

Serves: bi-47   ·   Stage: confirmed - 2026-12-28

## Intent
What the merged work left behind, its code, tests and history, is collected as numbered evidence, and a lessons analyst turns it into rules a future run would follow, each citing what it rests on and checked by a script; with nothing to learn from, the run says so plainly [1] [2] [3] [4].

## Context
- Who: the person who types /learn-work names the work [5]; a script collects and checks [5] [6]; the lessons analyst, an agent started fresh, drafts [3].
- Depends on: none.
- Read first: bi-47; the capability's rules.
- Out of scope: putting a drifted doc right; judging whether a lesson is worth keeping; writing a lesson to its place.

## Expectation
- What the person sees and enters:
  - They enter an issue's number, else pull requests as a list or range (17,18-20), else the branch's issue counts; each problem is shown [5].
  - With nothing to learn from, the plain sentence, and nothing to approve [7] [8]. Else nothing until the page [3]; a drifted doc reaches them only through a lesson [9].
  - When the check still fails and the run stops: what fails [6].
- When it is refused:
  - Learn from the work > no issue on the base
  - Collect what happened > not a repository
  - Collect what happened > not merged
  - Collect what happened > merge commit missing
  - Learn from the work > nothing to learn from
  - Check the lessons > no evidence
  - Check the lessons > unknown evidence
  - Check the lessons > not a rule
  - Check the lessons > shared context
  - Check the lessons > an email
  - Check the lessons > still failing
- What the product keeps:
  - The evidence of merged work, as DATA.md names it [2]; among it each drifted doc: the doc, its line, the file it names, stale or "can't tell", and why [10].
  - The lessons, as DATA.md names them [11], with the check's answer beside them [12].
  - With nothing to learn from: the collection, marked empty, and the run's record [13] [8].
- What it sends: nothing [14].
- Rules:

  **Collecting what happened**
  - An issue's merged pull requests come from the tracker, else its status files, else its run records [15] (proven by [16] [17]).
  - It reads the code and the tests the merged work changed, and runs no test [18].
  - It collects every kind of evidence DATA.md names [2] [19] (proven by [20]).
  - A verdict counts only from someone who may write to the repository [21] (proven by [22]).

  **Docs that drifted from the changed code**
  - A doc is the project's README and each page of its docs folder, never the changelog; a doc changed in the work is not judged [23] [24].
  - Stale: the named code changed after the doc. "Can't tell": no commit touches one of them, the history was cut short, or the two commits are not on one line of history [25] [26].
  - Only code is named: a page of text or anything of Garura's own folder is not [24].

  **Nothing to learn from**
  - Empty means no merged commit, no merged pull request, no run record and no short-term context of the issues collected [13] (proven by [27]).
  - With something merged and no run record, the run goes on and says in one line that what the builders left alone or left open is not there to learn from [28] [29] (proven by [30]).

  **Drafting each lesson as a rule**
  - A lesson is a rule, "When <situation>, <do this>, because <reason>" [11] [31].
  - A lesson is about the design, the UX or the ways of working, learned from the code, the tests and what happened [18].
  - One place each: the project's context for a rule later work follows, a decision record for a hard-to-undo choice with none [32].
  - It reconciles each context lesson with what the context gave it: the same rule is dropped, a contradicted page superseded [33].
  - Roles, never names; a one-off is left out, with why; what only the person settles is a question with its proposed answer [34] [35].
  - A line for the release notes is no lesson: the check refuses it, and the run writes nothing to the changelog [36] [1]; /merge-work writes that line (Merge the work and clean up after it).

  **Checking the lessons**
  - It also refuses an issue not collected, a rule written twice, a draft that is no shelf entry, a superseded page outside the project's context, and a record brief with a part missing [4] (proven by [37] [38] [39]).
  - Every problem goes to one new lessons analyst, once in a run; when it still fails, the run stops [6] [40] (proven by [41]).
- Acceptance criteria:

  **Collecting what happened**
  - Given an issue with a merged pull request, when collected, then its commits, tasks, verdicts and approvals are numbered evidence [2] (proven by [20])
  - Given a range holding an open pull request, when collected, then it is named and left out [42] (proven by [43])
  - Given a tracker that cannot list pull requests, when collected, then the status files answer [15] (proven by [17])
  - Must never: a verdict of someone who may not write to the repository becomes evidence [21] (proven by [22])
  - Must never: anything is written to the tracker [14] (proven by [44])
  - Must never: a test is run [18] (not proven by a test)

  **Docs that drifted from the changed code**
  - Given a doc that names a changed file and was last changed before it, when collected, then it is listed as stale [25] (proven by [45])
  - Given a clone whose history was cut short at one of the two commits, when collected, then the doc is "can't tell" [25] (not proven by a test)
  - Must never: a doc changed in the same work is listed [24] (not proven by a test)
  - Must never: the collection changes a doc [14] (not proven by a test)

  **Nothing to learn from**
  - Given an issue with nothing merged, no run record and no short-term context, when collected, then the answer is empty with its sentence [13] (proven by [27])
  - Given an empty collection, when the run starts, then no lessons analyst starts and the run closes with its record [8] (proven by [46])
  - Must never: a lesson is drafted from an empty collection [8] (proven by [46])
  - Must never: an empty collection asks the person anything [8] (not proven by a test)

  **Drafting each lesson as a rule**
  - Given a context page the evidence contradicts, when drafted, then the lesson supersedes it [33] (not proven by a test)
  - Given a full run, when it closes, then it shows what the lessons analyst asked and which tier answered [47] [3] (proven by [48])
  - Must never: the lessons analyst writes a context page or a record [49] (not proven by a test)
  - Must never: a lesson cites a fact the collection lacks [50] (proven by [51])

  **Checking the lessons**
  - Given a lesson with no rule shape, one with no evidence and one citing an unknown fact, when checked, then all three are named at once [4] (proven by [51])
  - Given a lesson whose shelf is Phoenix context or Garura's own, when checked, then it is refused [4] (proven by [52])
  - Given a check that fails twice, when the second lessons analyst hands in, then the run stops and shows what fails [6] (proven by [41])
  - Must never: a lesson with a problem reaches the page [40] [6] (proven by [41])
  - Must never: a third lessons analyst starts in one run [6] (proven by [41])
- Example: /learn-work #42 runs; the review of #57 becomes E4, and the README, which still describes the old booking rules, is listed as stale. L1 reads "When a form takes a date, parse it before comparing it, because a text comparison let a past date through", citing E4 and E9. L3 cites E40 of 31 facts; the check names it, and a second analyst drops L3. /learn-work #51, typed before its pull request merged, says nothing was found to learn from.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-8-to-13.md:9
- [2] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:40-56
- [3] code: garura:core/components/commands/learn-work/SKILL.md:44-49
- [4] code: garura:core/components/commands/learn-work/scripts/lessons.py:225-306
- [5] code: garura:core/components/commands/learn-work/SKILL.md:27-31
- [6] code: garura:core/components/commands/learn-work/SKILL.md:47-49
- [7] code: garura:core/components/commands/learn-work/SKILL.md:53-55
- [8] code: garura:core/components/commands/learn-work/reference/run.yaml:40-64
- [9] code: garura:core/components/commands/learn-work/SKILL.md:120-121
- [10] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:51-57
- [11] code: garura:core/components/commands/learn-work/scripts/lessons.py:20-27
- [12] code: garura:core/components/commands/learn-work/scripts/lessons.py:732-745
- [13] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:59-60
- [14] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:56-58
- [15] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:385-413
- [16] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:214-220
- [17] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:222-226
- [18] person: statement-2026-12-17-c10.md:1
- [19] document: garura:core/components/commands/learn-work/reference/ice.md:36
- [20] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:158-177
- [21] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:445-447
- [22] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:151-156
- [23] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:51-53
- [24] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:661-672
- [25] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:645-659
- [26] document: garura:core/components/commands/learn-work/reference/ice.md:45
- [27] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:206-212
- [28] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:59
- [29] person: Q5
- [30] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:137-149
- [31] document: garura:core/components/commands/learn-work/reference/ice.md:14
- [32] code: garura:core/components/skills/author-lessons/SKILL.md:87-108
- [33] history: garura:57f4aa9c7a7a1bfa84b0e4be199a52db05482344:core/components/skills/author-lessons/SKILL.md:103-113
- [34] code: garura:core/components/skills/author-lessons/SKILL.md:58-76
- [35] code: garura:core/components/skills/author-lessons/SKILL.md:133-137
- [36] document: garura:core/components/commands/learn-work/reference/ice.md:40
- [37] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:197-202
- [38] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:197-203
- [39] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:212-218
- [40] document: garura:core/components/commands/learn-work/reference/ice.md:51
- [41] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:912-919
- [42] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:428-430
- [43] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:192-197
- [44] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:235-239
- [45] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:199-204
- [46] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:310-332
- [47] document: garura:core/components/commands/learn-work/reference/ice.md:50
- [48] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:218-227
- [49] code: garura:core/components/skills/author-lessons/SKILL.md:14-16
- [50] code: garura:core/components/commands/learn-work/scripts/lessons.py:243-248
- [51] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:104-113
- [52] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:204-210
