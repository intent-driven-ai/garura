# Feature: The project's context learns from each piece of merged work

Serves: bi-47   ·   Stage: confirmed - 2026-12-30

## Intent
The project's context learns the patterns, the standards and whatever else it can store from each piece of merged work, and it takes in only lessons that cite what they rest on and that a person said yes to on one page [53] [60] [4] [69].

## Context
- Who: the person who types /learn-work names the work [5] and says yes by their typed reply [69]; a script collects and checks [5] [6], and writes the lessons [70]; the lessons analyst, an agent started fresh, drafts [3]; a new one, started fresh for this one job, drafts the decision records [71].
- Depends on: Q6.
- Read first: bi-47; the capability's rules.
- Out of scope: the sign-off's own words, which only the person gives; submitting a lesson to Phoenix context; accepting a decision record, which is the person's act (C3). For what is approved and not built: deciding an answer inside its issue, and choosing what was learned in use [72].

## Expectation
- What the person sees and enters:
  - They enter an issue's number, else pull requests as a list or range (17,18-20), else the branch's issue counts; each problem is shown [5].
  - With nothing to learn from, the plain sentence, and nothing to approve [7] [8]. Else nothing until the page [3].
  - When the check still fails and the run stops: what fails [6].
  - One page: what the yes writes where, the lessons by place, the sign-off as it would be posted, what is owed, what QA did not check, each open question with its proposed answer, and links; they type yes, or what to change [69] [73].
  - In the reply: the strongest lesson first, which pages the project's context now holds and each lesson that still waits, each decision record that waits for them, the sign-off, and what is owed [9].
  - R33, approved and not built yet: the approved answer that waits to move up, and their yes or no, with their words [74].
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
  - Approve the lessons > not a plain yes
  - Write the lessons > the tool refuses one
  - Close the learning run > its check fails
- What the product keeps:
  - The evidence of merged work, as DATA.md names it [2].
  - The lessons, as DATA.md names them [11], with the check's answer beside them [12].
  - With nothing to learn from: the collection, marked empty, and the run's record [13] [8].
  - The person's words as typed, who and when, or that the stop was skipped [75] [76].
  - For each lesson, its context update, the page it goes to, the page it supersedes and whether it was written [77].
  - Each decision record, proposed, in the project's folder of decision records, and the list of them for the run [78].
  - The record of a learning run, as DATA.md names it [79]; the approval at every setting [76].
  - R33, approved and not built yet: on a yes, the answer in the project's context, with who said yes and their words; on a no, the no [74].
- What it sends: nothing [14].
- Rules:

  **Collecting what happened**
  - An issue's merged pull requests come from the tracker, else its status files, else its run records [15] (proven by [16] [17]).
  - It reads the code and the tests the merged work changed, and runs no test [18] [118]. The message of a commit is no source of a lesson, because it only says which code landed [118].
  - A lesson rests only on what the capability's page names under "Reads and learns" [56] [57]. A doc, such as the project's README or a page of its docs folder, is no source of a lesson [58]; a decision record is one, also when it is kept in that folder [56].
  - It collects every kind of evidence DATA.md names [2] [19] (proven by [20]).
  - A verdict counts only from someone who may write to the repository [21] (proven by [22]).

  **Nothing to learn from**
  - Empty means no merged commit, no merged pull request, no run record and no short-term context of the issues collected [13] (proven by [27]).
  - With something merged and no run record, the run goes on and says in one line that what the builders left alone or left open is not there to learn from [28] [29] (proven by [30]).

  **Drafting each lesson as a rule**
  - A lesson is a rule, "When <situation>, <do this>, because <reason>" [11] [31].
  - A lesson is a pattern, a guideline, a standard or anything else that the project's context can store [54] [53]. Today the context stores standards, design, domain knowledge, work intelligence and templates [65].
  - What the product does is no lesson, such as what it means that a stop is turned off [63] [117].
  - One place each: the project's context for a rule later work follows, a decision record for a hard-to-undo choice with none [32].
  - It reconciles each context lesson with what the project holds: what its context, a decision record or a standard already says is no lesson [63], and a contradicted page is superseded [33].
  - A run brings at most 7 lessons [61] [66]. That is no number to reach: few lessons, or none, is a good result [62]. When none is left, the run says that there is nothing to learn, and why, and asks nothing [67] (proven by [68]).
  - Each lesson shows the specific part of the code that this project needs to follow [119], and why [64]. That part can be a standard, a practice, a design or an architecture [119]. An agent may have written it; it is a lesson all the same, because from then on agents need to know that they must follow it [119].
  - Roles, never names; a one-off is left out, with why; what only the person settles is a question with its proposed answer [34] [35].
  - A line for the release notes is no lesson: the check refuses it, and the run writes nothing to the changelog [36] [1]; /merge-work writes that line (Merge the work and clean up after it).

  **Checking the lessons**
  - It also refuses an issue not collected, a rule written twice, a draft that is no shelf entry, a superseded page outside the project's context, and a record brief with a part missing [4] (proven by [37] [38] [39]).
  - Every problem goes to one new lessons analyst, once in a run; when it still fails, the run stops [6] [40] (proven by [41]).

  **One page, one yes**
  - A script makes the page, shown exactly as it is; every line stands on it whole, and the yes writes nothing it does not show [80] [81] (proven by [82]).
  - A run picked up again after its lessons were judged goes on to this page, and no agent makes them again [80] (proven by [83]).
  - Words that change a lesson go to the lessons analyst, and the page is made again [84].
  - With the stop off nobody is asked [85]. Nothing on this page is written before a person's yes, so the lessons then wait. Today this differs: with the stop off the lessons are written, because Garura takes the stop turned off as a standing yes [86].

  **The lessons, in the project's context**
  - Each lesson becomes one context update of the project's tier, on its shelf, or over the page it supersedes so no twin is added [77] (proven by [87] [88]).
  - The person's yes is recorded on the update as their approval, with their words, and the page is then written [89] (proven by [88]).
  - With the stop off nobody said yes: the update waits for a person and nothing is written [90] (not proven by a test of today).
  - A lesson already written is not proposed again [77] (proven by [91]).

  **A decision record for a hard-to-undo choice**
  - The brief of each record comes from its lesson: the decision, the reasons, the alternatives and what it affects [92] [93].
  - With no lesson for a decision record, nobody starts [78].
  - Every record waits for a person's yes [94] [95].

  **An approved answer, moved up to the project's context**
  - R33, approved and not built yet: Only a person moves an answer up, as its own step outside the work; nothing moves up on its own [96].
  - R33, approved and not built yet: Until it moves up, another issue does not find the answer, and may ask again [97].
  - R33, approved and not built yet: Nothing moves from a project to Phoenix context [96].
  - R33: Today a person at a terminal, or a script, can keep an approved answer: they give the context tool the id of the answer, and the tool writes it into the project's context with who approved it, when and its source [98] [99] [100]. That moves it up, but falls short: it asks no yes of its own, keeps neither who moved it nor their words, records no no, shows no answer that waits to move up, and lets a script keep one [98] [100].

  **What the run keeps on record**
  - Evidence off: no record; summary: one short record, with no limit of words [101], and one check; full: a status after each step and a full record [102] [79].
  - A run that skipped a step, or whose stop the person neither answered nor turned off, closes as incomplete and names it; a sign-off not given is recorded as skipped [103] [104] [105] (proven by [106]).
  - On the issue's branch, what the run wrote is committed by name; on the default branch nothing is, and the reply says so [107].
- Acceptance criteria:

  **Collecting what happened**
  - Given an issue with a merged pull request, when collected, then its commits, tasks, verdicts and approvals are numbered evidence [2] (proven by [20])
  - Given a range holding an open pull request, when collected, then it is named and left out [42] (proven by [43])
  - Given a tracker that cannot list pull requests, when collected, then the status files answer [15] (proven by [17])
  - Must never: a verdict of someone who may not write to the repository becomes evidence [21] (proven by [22])
  - Must never: anything is written to the tracker [14] (proven by [44])
  - Must never: a test is run [18] (not proven by a test)
  - Must never: a lesson rests on a doc that is no decision record [58] [56] (not proven by a test)

  **Nothing to learn from**
  - Given an issue with nothing merged, no run record and no short-term context, when collected, then the answer is empty with its sentence [13] (proven by [27])
  - Given an empty collection, when the run starts, then no lessons analyst starts and the run closes with its record [8] (proven by [46])
  - Must never: a lesson is drafted from an empty collection [8] (proven by [46])
  - Must never: an empty collection asks the person anything [8] (not proven by a test)

  **Drafting each lesson as a rule**
  - Given a context page the evidence contradicts, when drafted, then the lesson supersedes it [33] (not proven by a test)
  - Given a full run, when it closes, then it shows what the lessons analyst asked and which tier answered [47] [3] (proven by [48])
  - Given a drafted lesson that says what the product does, or what the project's context, a decision record or a standard of the project already says, when the page is made, then the yes does not write that lesson [63] (not proven by a test)
  - Given a lesson, when it stands on the page, then it shows the specific part of the code that this project needs to follow, and why [119] [64] (not proven by a test)
  - Must never: the lessons analyst writes a context page or a record [49] (not proven by a test)
  - Must never: a lesson cites a fact the collection lacks [50] (proven by [51])

  **Checking the lessons**
  - Given a lesson with no rule shape, one with no evidence and one citing an unknown fact, when checked, then all three are named at once [4] (proven by [51])
  - Given a lesson whose shelf is Phoenix context or Garura's own, when checked, then it is refused [4] (proven by [52])
  - Given a check that fails twice, when the second lessons analyst hands in, then the run stops and shows what fails [6] (proven by [41])
  - Must never: a lesson with a problem reaches the page [40] [6] (proven by [41])
  - Must never: a third lessons analyst starts in one run [6] (proven by [41])

  **One page, one yes**
  - Given lessons, an owed finding and a question, when the page is made, then it holds all of them [73] (proven by [108])
  - Given "sounds good" or "whatever you think", when the stop is on, then nothing is written [69] (proven by [109])
  - Given the stop off, when the run goes on, then the skip is recorded [85] (proven by [109])
  - Must never: anything is written to the project's context before a plain yes while the stop is on [110] (proven by [111])
  - Must never: the page is reworded before it is shown [69] (proven by [108])

  **The lessons, in the project's context**
  - Given a plain yes, when written, then a later issue's lookup finds the lesson in the project's context [89] (proven by [88])
  - Given a lesson that supersedes a page, when written, then that page changes and no second page is added [77] (proven by [87])
  - Given lessons that fail their check, when proposed, then nothing is proposed [77] (not proven by a test of today)
  - Must never: a page of the project's context is written without a plain yes [90] (proven by [112])
  - Must never: anything is written to Phoenix context or Garura's own [70] (proven by [112])

  **A decision record for a hard-to-undo choice**
  - Given a lesson for a decision record and the person's yes, when the records are drafted, then one record is there, proposed [78] (proven by [113])
  - Given no lesson for a decision record, when the step runs, then no agent starts [78] (not proven by a test)
  - Must never: a record is written before the person's yes [71] [114] (proven by [113])
  - Must never: a record is marked accepted [95] (proven by [113])

  **An approved answer, moved up to the project's context**
  - R33, approved and not built yet: Given an approved answer in one issue's short-term context, when the product owner says yes to moving it up, then it is in the project's context and the next issue's lookup finds it there [115] (not proven by a test)
  - R33, approved and not built yet: Given a person's no, when the answer is offered, then nothing moves and the no is recorded [74] [115] (not proven by a test)
  - Must never: R33, approved and not built yet: anything moves up a tier without a person's yes [115] (not proven by a test)

  **What the run keeps on record**
  - Given a full run, when it is recorded, then the record holds each lesson, where it went and the evidence it rests on [79] (proven by [116])
  - Given a run that skipped any step but the sign-off, when checked, then it closes as incomplete and names that step [103] [104] (proven by [106])
  - Given a run on the default branch, when it ends, then nothing is committed [107] (not proven by a test)
  - Must never: the run's working files or its status are committed [107] (not proven by a test)
  - Must never: a run with a step missing closes as done [103] [104] (proven by [106])
- Example: /learn-work #42 runs, and the review of #57 becomes E4. L1 reads "When a form takes a date, parse it before comparing it, because a text comparison let a past date through", citing E4 and E9, and shows the part of the code that parses the date and then compares it. L2 is the choice of one clock for every visit, for a decision record, and shows the part of the code that reads that clock. L3 cites E40 of 31 facts; the check names it, and a second analyst drops L3. The page lists L1 and L2, and Priya types "yes". L1 is written on the project's review shelf, where the next issue's builder finds it, and record 001 is drafted, proposed. /learn-work #51, typed before its pull request merged, says nothing was found to learn from.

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
- [46] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:310-332
- [47] document: garura:core/components/commands/learn-work/reference/ice.md:50
- [48] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:218-227
- [49] code: garura:core/components/skills/author-lessons/SKILL.md:14-16
- [50] code: garura:core/components/commands/learn-work/scripts/lessons.py:243-248
- [51] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:104-113
- [52] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:204-210
- [53] person: statement-2026-12-30-learn-work.md:34
- [54] person: statement-2026-12-30-learn-work.md:13
- [56] person: statement-2026-12-30-learn-work.md:19
- [57] person: statement-2026-12-30-learn-work.md:25
- [58] person: statement-2026-12-30-learn-work.md:26
- [60] person: statement-2026-12-30-learn-work.md:33
- [61] person: statement-2026-12-28.md:6
- [62] person: issue-1271.md:29
- [63] person: issue-1271.md:28
- [64] person: issue-1271.md:30
- [65] code: garura:core/tools/context/judging.py:38
- [66] code: garura:core/components/commands/learn-work/scripts/lessons.py:92
- [67] code: garura:core/components/commands/learn-work/SKILL.md:54-55
- [68] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:310-322
- [69] code: garura:core/components/commands/learn-work/SKILL.md:72-87
- [70] code: garura:core/components/commands/learn-work/SKILL.md:91-94
- [71] code: garura:core/components/commands/learn-work/SKILL.md:95-97
- [72] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:46-53
- [73] code: garura:core/components/commands/learn-work/scripts/lessons.py:55-58
- [74] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:23-27
- [75] code: garura:core/components/commands/learn-work/scripts/lessons.py:333-339
- [76] document: garura:core/components/commands/learn-work/reference/ice.md:44
- [77] code: garura:core/components/commands/learn-work/scripts/lessons.py:39-43
- [78] code: garura:core/components/commands/learn-work/scripts/lessons.py:1340-1369
- [79] code: garura:core/components/commands/learn-work/scripts/lessons.py:660-700
- [80] person: statement-2026-12-28.md:2-9
- [81] code: garura:core/components/commands/learn-work/scripts/lessons.py:1322-1331
- [82] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:652-663
- [83] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:709-726
- [84] code: garura:core/components/skills/author-lessons/SKILL.md:139-142
- [85] code: garura:core/components/commands/learn-work/scripts/lessons.py:321-323
- [86] document: garura:core/components/commands/learn-work/reference/ice.md:12, 43
- [87] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:494-506
- [88] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:481-492
- [89] code: garura:core/components/commands/learn-work/scripts/lessons.py:394-403
- [90] history: garura:57f4aa9c7a7a1bfa84b0e4be199a52db05482344:core/components/commands/learn-work/scripts/lessons.py:34-42
- [91] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:549-552
- [92] code: garura:core/components/commands/learn-work/scripts/lessons.py:1334-1336
- [93] code: garura:core/components/commands/learn-work/scripts/lessons.py:295-301
- [94] person: Q6
- [95] code: garura:core/components/commands/learn-work/SKILL.md:138
- [96] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:30-34
- [97] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:4-6
- [98] code: garura:core/tools/context/learning.py:124-129
- [99] test: garura:core/tools/context/test_learning.py:353-362
- [100] code: garura:core/tools/context/context.py:25-27
- [101] person: statement-2026-12-28.md:4
- [102] code: garura:core/components/commands/learn-work/SKILL.md:105-113
- [103] document: garura:core/components/commands/learn-work/reference/ice.md:47
- [104] code: garura:core/components/commands/learn-work/reference/run.yaml:1-5
- [105] code: garura:core/components/commands/learn-work/reference/run.yaml:84-87
- [106] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:229-241
- [107] code: garura:core/components/commands/learn-work/SKILL.md:116-118
- [108] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:274-288
- [109] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:222-228
- [110] code: garura:core/components/commands/learn-work/scripts/lessons.py:346-357
- [111] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:540-545
- [112] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:530-538
- [113] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:254-272
- [114] document: garura:core/components/commands/learn-work/reference/ice.md:41
- [115] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:41-44
- [116] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:638-663
- [117] person: issue-1271.md:18
- [118] person: Q72
- [119] person: Q73
