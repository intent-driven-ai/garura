# Feature: The project's context learns from each piece of merged work

Serves: bi-47   ·   Stage: confirmed - 2027-01-02

## Intent
The project's context learns the patterns, the standards and whatever else it can store from each piece of merged work, and it takes in only lessons that cite what they rest on and that have a yes: the person's, on one page, or the standing yes of a project that turned that stop off [53] [60] [4] [69] [147].

## Context
- Who: the person who types /learn-work names the work [5] and says yes by their typed reply [69]; a script collects and checks [5] [6], and writes the lessons [70]; the tech lead, a sub-agent started fresh, and nobody else, finds the lessons and drafts them [139] [140]; a new one, started fresh for this one job, drafts the decision records [140] [71].
- Depends on: Q6, Q79.
- Read first: bi-47; the capability's rules.
- Out of scope: the sign-off's own words, which only the person gives; submitting a lesson to Phoenix context; accepting a decision record, which is the person's act (C3). For what is approved and not built: deciding an answer inside its issue, and choosing what was learned in use [72].

## Expectation
- What the person sees and enters:
  - They enter an issue's number or a range of issues [155], else a range of commits, named by its first and its last one, else pull requests as a list or range (17,18-20), else the branch's issue counts; each problem is shown [5].
  - With nothing to learn from, the plain sentence, and nothing to approve [7] [8]. Else nothing until the page [3].
  - When the check still fails and the run stops: what fails [6].
  - One page: each lesson under a heading of its own [120], then one short list of where each is written [122]; the sign-off as it would be posted, what is owed, what QA did not check, each open question with its proposed answer, and links; they type yes, or what to change [69] [73].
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
  - Check the lessons > a point missing
  - Check the lessons > the learning too long
  - Check the lessons > shared context
  - Check the lessons > an email
  - Check the lessons > a key or a password
  - Check the lessons > the name of a person or a client
  - Check the lessons > still failing
  - Judge the lessons > it can judge none of them
  - Judge the lessons > it cannot judge one of them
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
  - The mark of /learn-work, in the folder of each issue of the run, as DATA.md names it [159].
  - R33, approved and not built yet: on a yes, the answer in the project's context, with who said yes and their words; on a no, the no [74].
- What it sends: nothing [14].
- Rules:

  **Collecting what happened**
  - An issue's merged pull requests come from the tracker, else its status files, else its run records [15] (proven by [16] [17]).
  - It reads the code and the tests the merged work changed, and runs no test [18] [118]. The message of a commit is no source of a lesson, because it only says which code landed [118].
  - A lesson rests only on what the capability's page names under "Reads and learns" [56] [141]. A doc, such as the project's README or a page of its docs folder, is no source of a lesson [58]; a decision record is one, also when it is kept in that folder [56].
  - It collects every kind of evidence DATA.md names [2] [19] (proven by [20]).
  - A verdict counts only from someone who may write to the repository [21] (proven by [22]).

  **Nothing to learn from**
  - Empty means no merged commit, no merged pull request, no run record and no short-term context of the issues collected [13] (proven by [27]).
  - With something merged and no run record, the run goes on and says in one line that what the builders left alone or left open is not there to learn from [28] [29] (proven by [30]).

  **Drafting each lesson as a rule**
  - A lesson is a rule, "When <situation>, <do this>, because <reason>" [11] [31]. The three points below are for the person. They do not change what the builder reads: this rule, and the recommendation, which says in full what to do [129].
  - For the person who approves it, a lesson says three things: the learning, which is what the project does from now on, in words anybody understands; why it is this kind, and not another; and why the project should learn it, which is what the next builder here gets wrong without it [120] [121].
  - The kinds are a standard, a practice, a design, the meaning of a word, a template and an architecture decision. The kind decides where the lesson is kept [123]. A standard, a design and a template are each kept in the project's context under that name, the meaning of a word is kept there with the domain knowledge, and an architecture decision becomes a decision record [130]. A practice is kept there with the work intelligence [137].
  - A standard is what an industry or a domain agrees to do in the same way, as with coding standards and naming standards. A practice is what a developer can do, and it changes with the people and the work on the project [137]. Today this differs: every rule on how this project builds is kept with the standards, and so are its practices [130].
  - A lesson is a pattern, a guideline, a standard or anything else that the project's context can store [54] [53]. Today the context stores standards, design, domain knowledge, work intelligence and templates [65].
  - What the product does is no lesson, such as what it means that a stop is turned off [63] [117].
  - One place each: the project's context for a rule later work follows, a decision record for a hard-to-undo choice with none [32].
  - The tech lead drafts a fact of the work just done only when it means something to the user, who is the person who typed /learn-work [142] [156], and when neither the project's context nor a decision record or a written standard of the project says it already [143] [63]. A page of that context which the work contradicts is superseded [33].
  - A run brings at most 7 lessons [61] [66]. That is no number to reach: few lessons, or none, is a good result [62]. When none is left, the run says that there is nothing to learn, and why, and asks nothing [67] (proven by [68]).
  - Each lesson holds the specific part of the code that this project needs to follow [119]. It is saved with the lesson, word for word [124]. That part can be a standard, a practice, a design or an architecture [119]. An agent may have written it; it is a lesson all the same, because from then on agents need to know that they must follow it [119].
  - Roles, never names; a one-off is left out, with why; what only the person settles is a question with its proposed answer [34] [35].
  - A line for the release notes is no lesson: the check refuses it, and the run writes nothing to the changelog [36] [1]; /merge-work writes that line (Merge the work and clean up after it).

  **Checking the lessons**
  - It also refuses an issue not collected, a rule written twice, a draft that is no shelf entry, a superseded page outside the project's context, and a record brief with a part missing [4] [136] (proven by [37] [38] [39]).
  - It refuses a lesson with one of its three points missing, and one whose learning is longer than 160 characters, before anybody is asked [125].
  - Every problem goes to one new tech lead, once in a run; when it still fails, the run stops [6] [40] (proven by [41]).
  - When the lessons pass that check, the context tool says of each one whether the project should learn it, and why [132]. It compares the lesson with the project's own context, decision records and written standards, and not with Phoenix context [144]. When the project says it already, the tool may name the page that says so by its title [144]. When a lesson is of another kind than the one it was drafted as, the context tool moves it to that kind; a lesson for a decision record is never moved [133].
  - A lesson that the project should not learn is left out, and no yes writes it [63] [151]. The page names it and says why. What the project says already stands there as a count, with a link to the list [152] (proven by [153]).
  - When the context tool cannot judge one lesson, the others go on. The page names the one that nobody could judge; that lesson is not written, and it does not count as learned [145]. When the tool can judge none of them, the run stops and says so [145] (proven by [135]).
  - A practice that one issue showed is learned at once, after the person's yes [146].

  **One page, one yes**
  - A script makes the page, shown exactly as it is; every line stands on it whole, and the yes writes nothing that the page does not show or link to [80] [81] [122] (proven by [82]).
  - Each lesson stands under a heading of its own, which is the learning. Under it stand only the two reasons, and no story of what happened [120]. A lesson for a decision record shows the same three points [123].
  - Where each lesson is written stands in one short list below the lessons. The list links the whole text of each lesson, with its code [122] [124]. For a decision record it names the project's folder of decision records, and links the brief that the record is drafted from after the yes [122] [131] [71].
  - When the context tool moved a lesson to another kind, the person reads its reason for that [126].
  - A run picked up again after its lessons were judged goes on to this page, and no agent makes them again [80] (proven by [83]).
  - Words that change a lesson go to the tech lead, and the page is made again [84].
  - Nothing on this page is written before a person's yes [147]. A project that turned the stop off gave a standing yes [147]: nobody is asked then, and the lessons are written [85].

  **The lessons, in the project's context**
  - Each lesson becomes one context update of the project's tier, on its shelf, or over the page it supersedes so no twin is added [77] (proven by [87] [88]).
  - The learning is also the title of the lesson's page. Where a lesson only replaces an outdated section, that page keeps its title [127].
  - The person's yes is recorded on the update as their approval, with their words, and the page is then written [89] (proven by [88]).
  - A lesson already written is not proposed again [77] (proven by [91]).

  **A decision record for a hard-to-undo choice**
  - The brief of each record comes from its lesson: the decision, the reasons, the alternatives and what it affects [92] [93].
  - With no lesson for a decision record, nobody starts [78].
  - Each record is drafted after the yes, and also after the standing yes of a project that turned the stop off [147] [154]. It stays proposed until a person accepts it, with a yes of its own [94] [95].

  **An approved answer, moved up to the project's context**
  - R33, approved and not built yet: Only a person moves an answer up, as its own step outside the work; nothing moves up on its own [96].
  - R33, approved and not built yet: Until it moves up, another issue does not find the answer, and may ask again [97].
  - R33, approved and not built yet: Nothing moves from a project to Phoenix context [96].
  - R33: Today a person at a terminal, or a script, can keep an approved answer: they give the context tool the id of the answer, and the tool writes it into the project's context with who approved it, when and its source [98] [99] [100]. That moves it up, but falls short: it asks no yes of its own, keeps neither who moved it nor their words, records no no, shows no answer that waits to move up, and lets a script keep one [98] [100].

  **What the run keeps on record**
  - Evidence off: no record; summary: one short record, with no limit of words [101], and one check; full: a status after each step and a full record [102] [79], which also shows what the tech lead asked the context and which tier answered [47] (proven by [48]).
  - A run that skipped a step, or whose stop the person neither answered nor turned off, closes as incomplete and names it; a sign-off not given is recorded as skipped [103] [104] [105] (proven by [106]).
  - On the issue's branch, what the run wrote is committed by name; on the default branch nothing is, and the reply says so [107]. The run's working files and its status are never committed [107].
  - The run record and the commit of what the run wrote name every issue of the run [160].

  **The mark in the folder of each issue**
  - Decided on 2027-01-01 and 2027-01-02, and not built yet: everything under this heading, and that the run record and the commit name every issue of the run. Today a run over several issues is kept in the folder of one of them only [164].
  - When /learn-work has finished, it leaves its mark in the folder of every issue of the run [159]. Each of these issues then counts as learned from [161].
  - /learn-work has finished when the lessons were written, when there was nothing to learn, or when the person turned the lessons down [162] [169].
  - The mark says that finished work was learned from [165], so an issue whose work has not landed gets none. That is so for an issue of a range whose pull request is not merged and is left out, and for a run that finds nothing to learn from yet. Such an issue stands in Drift once its folder has landed [163].
  - A run that stopped before that leaves no mark [169], because an issue leaves Drift only when /learn-work has finished on it [166]. A run that did finish leaves its mark also when its own check closes it as incomplete [169].
  - The mark reaches the base together with the rest of what the run wrote. On the issue's branch it is committed with it. On the default branch nothing is committed [107], and the person lands the mark together with the lessons [167]. The issue stays in Drift until the mark has landed [167] [168].
  - In Garura's own project, 12 issues were learned from before there was a mark. The change that builds this adds the mark to the folder of each of them, once [159].
- Acceptance criteria:

  **The project's context learned what there was to learn**
  - Given a new function that follows a new coding standard or a new pattern, when /learn-work has run and the person has said yes, then that standard or pattern is in the project's context, in the right category [148] (proven by [157])
  - Given another function with the same pattern, when /learn-work runs again, then there is nothing to learn, and it says so [149] (proven by [158])
  - Must never: the work holds something to learn, and /learn-work does not find it [150] (not proven by a test)
  - Must never: a learning or a fact is put in the wrong category [150] (not proven by a test)

  **An approved answer, moved up to the project's context**
  - R33, approved and not built yet: Given an approved answer in one issue's short-term context, when the product owner says yes to moving it up, then it is in the project's context and the next issue's lookup finds it there [115] (not proven by a test)
  - R33, approved and not built yet: Given a person's no, when the answer is offered, then nothing moves and the no is recorded [74] [115] (not proven by a test)
  - Must never: R33, approved and not built yet: anything moves up a tier without a person's yes [115] (not proven by a test)

  **The mark in the folder of each issue**
  - Given one run over several issues, when it has ended, then each of them counts as learned from [161], and the run record and the commit name them all [160] (not proven by a test)
  - Given a run that had nothing to learn, or whose lessons the person turned down, when it has ended, then each issue of the run counts as learned from [162] (not proven by a test)
  - Given a range in which the pull request of one issue is not merged, when the run has ended, then the folder of that issue holds no mark, and the folder of each other issue of the run holds one [159] [163] (not proven by a test)
  - Given a run that stopped while its lessons still waited for the person's answer, when somebody looks into the folders of its issues, then none of them holds the mark [166] [169] (not proven by a test)
  - Given a run that wrote its lessons and that its own check closed as incomplete, when somebody looks into the folders of its issues, then each of them holds the mark [169] (not proven by a test)
  - Given the 12 issues of Garura's own project that were learned from before there was a mark, when this has been built, then the folder of each of them holds the mark [159] (not proven by a test)
  - Must never: an issue counts as learned from before /learn-work has ended on it [163] [166] (not proven by a test)
- Example: /learn-work #42 runs, and the change of the booking form becomes E4. L1 reads "When a form takes a date, parse it before comparing it, because a text comparison let a past date through", citing E4 and E9, and holds the part of the code that parses the date and then compares it. L2 is the choice of one clock for every visit, for a decision record, and holds the part of the code that reads that clock. L3 cites E40, but the script numbered only 31 facts, so there is no E40. The check says so, and a second tech lead drops L3. On the page L1 stands under the heading "A form turns the date that somebody typed into a real date first. Only then does it check whether that date is in the past." Below it Priya reads why it is a standard: "Forms that take a date are built this way everywhere, not only in this product. It is no practice, because it does not change with the people or the work on this project." Then she reads why the project should learn it: "The next builder would compare the dates as text, and a date in the past would get through." L2 shows the same three points. A short list below says where both are written, and links the whole text of L1 and the brief of L2. Priya types "yes". L1 is written with the project's standards, with its heading as the title, where the next issue's builder finds it, and record 001 is drafted, proposed. Later #58 adds another form that takes a date in the same way; /learn-work #58 finds nothing to learn, says so, and leaves its mark in the folder of #58. /learn-work #51, typed before its pull request merged, says nothing was found to learn from, and leaves no mark.

## Sources
- Checked against: garura 21e120780cba8fbee003d39a531bf6346a76429c
- [1] person: statement-2026-12-28-features-8-to-13.md:9
- [2] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:22-56
- [3] code: garura:core/components/commands/learn-work/SKILL.md:44-49
- [4] code: garura:core/components/commands/learn-work/scripts/lessons.py:293-371
- [5] code: garura:core/components/commands/learn-work/SKILL.md:27-31
- [6] code: garura:core/components/commands/learn-work/SKILL.md:47-49
- [7] code: garura:core/components/commands/learn-work/SKILL.md:53-55
- [8] code: garura:core/components/commands/learn-work/reference/run.yaml:40-57
- [9] code: garura:core/components/commands/learn-work/SKILL.md:118-119
- [11] code: garura:core/components/commands/learn-work/scripts/lessons.py:19-26
- [12] code: garura:core/components/commands/learn-work/scripts/lessons.py:855-864
- [13] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:59-60
- [14] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:56-58
- [15] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:384-412
- [16] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:229-235
- [17] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:237-241
- [18] person: statement-2026-12-17-c10.md:1
- [19] history: garura:21e120780cba8fbee003d39a531bf6346a76429c:core/components/commands/learn-work/reference/ice.md:38
- [20] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:151-166
- [21] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:446-455
- [22] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:33-36
- [27] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:221-227
- [28] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:59
- [29] person: Q5
- [30] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:154-166
- [31] history: garura:21e120780cba8fbee003d39a531bf6346a76429c:core/components/commands/learn-work/reference/ice.md:16
- [32] code: garura:core/components/skills/author-lessons/SKILL.md:106-127
- [33] history: garura:57f4aa9c7a7a1bfa84b0e4be199a52db05482344:core/components/skills/author-lessons/SKILL.md:103-113
- [34] code: garura:core/components/skills/author-lessons/SKILL.md:62-80
- [35] code: garura:core/components/skills/author-lessons/SKILL.md:147-151
- [36] history: garura:21e120780cba8fbee003d39a531bf6346a76429c:core/components/commands/learn-work/reference/ice.md:42
- [37] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:205-210
- [38] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:205-210
- [39] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:220-226
- [40] history: garura:21e120780cba8fbee003d39a531bf6346a76429c:core/components/commands/learn-work/reference/ice.md:52
- [41] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:984-991
- [47] history: garura:21e120780cba8fbee003d39a531bf6346a76429c:core/components/commands/learn-work/reference/ice.md:51
- [48] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:190-200
- [53] person: statement-2026-12-30-learn-work.md:34
- [54] person: statement-2026-12-30-learn-work.md:13
- [56] person: statement-2026-12-30-learn-work.md:19
- [58] person: statement-2026-12-30-learn-work.md:26
- [60] person: statement-2026-12-30-learn-work.md:33
- [61] person: statement-2026-12-28.md:6
- [62] person: issue-1271.md:29
- [63] person: issue-1271.md:28
- [65] code: garura:core/tools/context/judging.py:41
- [66] code: garura:core/components/commands/learn-work/scripts/lessons.py:92
- [67] code: garura:core/components/commands/learn-work/SKILL.md:54-55
- [68] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:551-562
- [69] code: garura:core/components/commands/learn-work/SKILL.md:72-88
- [70] code: garura:core/components/commands/learn-work/SKILL.md:92-95
- [71] code: garura:core/components/commands/learn-work/SKILL.md:96-97
- [72] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:46-53
- [73] code: garura:core/components/commands/learn-work/scripts/lessons.py:52-56
- [74] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:23-27
- [75] code: garura:core/components/commands/learn-work/scripts/lessons.py:398-404
- [76] history: garura:21e120780cba8fbee003d39a531bf6346a76429c:core/components/commands/learn-work/reference/ice.md:46
- [77] code: garura:core/components/commands/learn-work/scripts/lessons.py:39-43
- [78] code: garura:core/components/commands/learn-work/scripts/lessons.py:1177-1206
- [79] code: garura:core/components/commands/learn-work/scripts/lessons.py:786-822
- [80] person: statement-2026-12-28.md:2-9
- [81] code: garura:core/components/commands/learn-work/scripts/lessons.py:1158-1167
- [82] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:617-628
- [83] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:797-813
- [84] code: garura:core/components/skills/author-lessons/SKILL.md:153-156
- [85] code: garura:core/components/commands/learn-work/scripts/lessons.py:386-388
- [87] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:600-612
- [88] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:587-598
- [89] code: garura:core/components/commands/learn-work/scripts/lessons.py:455-464
- [91] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:654-657
- [92] code: garura:core/components/commands/learn-work/scripts/lessons.py:1171-1174
- [93] code: garura:core/components/commands/learn-work/scripts/lessons.py:364-370
- [94] person: Q6
- [95] code: garura:core/components/commands/learn-work/SKILL.md:136
- [96] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:30-34
- [97] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:4-6
- [98] code: garura:core/tools/context/learning.py:124-129
- [99] test: garura:core/tools/context/test_learning.py:353-362
- [100] code: garura:core/tools/context/context.py:25-27
- [101] person: statement-2026-12-28.md:4
- [102] code: garura:core/components/commands/learn-work/SKILL.md:105-113
- [103] history: garura:21e120780cba8fbee003d39a531bf6346a76429c:core/components/commands/learn-work/reference/ice.md:48
- [104] code: garura:core/components/commands/learn-work/reference/run.yaml:1-5
- [105] code: garura:core/components/commands/learn-work/reference/run.yaml:70-73
- [106] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:202-214
- [107] code: garura:core/components/commands/learn-work/SKILL.md:115-116
- [115] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:41-44
- [117] person: issue-1271.md:18
- [118] person: Q72
- [119] person: Q73
- [120] person: statement-2026-12-31.md:22
- [121] person: issue-1248.md:15-17
- [122] person: statement-2026-12-31.md:24
- [123] person: statement-2026-12-31.md:23
- [124] person: statement-2026-12-31.md:11-14
- [125] person: statement-2026-12-31.md:26
- [126] person: statement-2026-12-31.md:27
- [127] person: statement-2026-12-31.md:25
- [129] person: statement-2026-12-31.md:28
- [130] code: garura:core/components/skills/author-lessons/SKILL.md:110-117
- [131] code: garura:core/components/commands/learn-work/scripts/lessons.py:972-986
- [132] code: garura:core/tools/context/judging.py:3-17
- [133] code: garura:core/tools/context/judging.py:184
- [135] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:600-606
- [136] history: garura:57f4aa9c7a7a1bfa84b0e4be199a52db05482344:core/components/commands/learn-work/scripts/lessons.py:142-172
- [137] person: Q74
- [139] person: approved-ice-2027-01-01.md:25
- [140] person: statement-2027-01-01.md:19
- [141] person: statement-2027-01-01.md:20
- [142] person: approved-ice-2027-01-01.md:36
- [143] person: statement-2027-01-01.md:21
- [144] person: statement-2027-01-01.md:23
- [145] person: statement-2027-01-01.md:22
- [146] person: statement-2027-01-01.md:24
- [147] person: approved-ice-2027-01-01.md:13
- [148] person: approved-ice-2027-01-01.md:38
- [149] person: approved-ice-2027-01-01.md:39
- [150] person: approved-ice-2027-01-01.md:20-21
- [151] person: approved-ice-2027-01-01.md:10-11
- [152] code: garura:core/components/commands/learn-work/scripts/lessons.py:1135-1139
- [153] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:845-887
- [154] person: approved-ice-2027-01-01.md:17
- [155] person: Q76
- [156] person: Q77
- [157] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:235-240
- [158] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:242-271
- [159] person: statement-2027-01-01-2.md:22
- [160] person: issue-1303.md:24
- [161] person: issue-1303.md:23
- [162] person: statement-2027-01-01-2.md:13
- [163] person: issue-1256.md:39
- [164] person: issue-1303.md:20
- [165] person: statement-2027-01-01-2.md:5
- [166] person: issue-1256.md:34
- [167] person: Q80
- [168] person: statement-2027-01-01-2.md:12
- [169] person: Q81
