# Feature: Update the project context and the product model on a person's yes

Serves: bi-47   ·   Stage: confirmed - 2026-12-28

## Intent
The person sees on one page, in full, what their yes writes where; on a plain yes the lessons go where every later issue's lookup finds them, hard-to-undo choices become proposed decision records, and the product model says what the product does now [1] [2] [3].

## Context
- Who: the person who typed /learn-work, by their typed reply [2]; the product, a script, writes the lessons [3]; a new lessons analyst, started fresh for this one job, drafts the decision records [4].
- Depends on: A14, A22, Q6, Q33.
- Read first: bi-47; the capability's rules; Find the lessons in the merged work; Show all of a project's work in one panel.
- Out of scope: the sign-off's own words, which only the person gives; submitting a lesson to Phoenix context; accepting a decision record, which is the person's act (C3); the panels, which only show the drift [5]. For what is approved and not built: deciding an answer inside its issue, and choosing what was learned in use [6].

## Expectation
- What the person sees and enters:
  - One page: what the yes writes where, the lessons by place, the sign-off as it would be posted, what is owed, what QA did not check, each open question with its proposed answer, and links; they type yes, or what to change [2] [7].
  - In the reply: the strongest lesson first, which pages the project's context now holds and each lesson that still waits, each decision record that waits for them, the sign-off, and what is owed [8].
  - R82: what the model does not say yet about the merged work, on that same page beside the lessons, and their yes [9] (A22).
  - R33, approved and not built yet: the approved answer that waits to move up, and their yes or no, with their words [10].
- When it is refused:
  - Approve the lessons > not a plain yes
  - Write the lessons > the tool refuses one
  - Put the model right > no yes
  - Close the learning run > its check fails
- What the product keeps:
  - The person's words as typed, who and when, or that the stop was skipped [11] [12].
  - For each lesson, its context update, the page it goes to, the page it supersedes and whether it was written [13].
  - Each decision record, proposed, in the project's folder of decision records, and the list of them for the run [14].
  - The record of a learning run, as DATA.md names it [15]; the approval at every setting [12].
  - R82: the changed or added parts of the model [16].
  - R33, approved and not built yet: on a yes, the answer in the project's context, with who said yes and their words; on a no, the no [10].
- What it sends: nothing.
- Rules:

  **One page, one yes**
  - A script makes the page, shown exactly as it is; every line stands on it whole, and the yes writes nothing it does not show [17] [18] (proven by [19]).
  - A run picked up again after its lessons were judged goes on to this page, and no agent makes them again [17] (proven by [20]).
  - Words that change a lesson go to the lessons analyst, and the page is made again [21].
  - With the stop off nobody is asked [22]. Nothing on this page is written before a person's yes, so the lessons then wait and the model stays as it is. Today this differs: with the stop off the lessons are written and the model is changed, because Garura takes the stop turned off as a standing yes [59].

  **The lessons, in the project's context**
  - Each lesson becomes one context update of the project's tier, on its shelf, or over the page it supersedes so no twin is added [13] (proven by [23] [24]).
  - The person's yes is recorded on the update as their approval, with their words, and the page is then written [25] (proven by [24]).
  - With the stop off nobody said yes: the update waits for a person and nothing is written [26] (not proven by a test of today).
  - A lesson already written is not proposed again [13] (proven by [27]).

  **A decision record for a hard-to-undo choice**
  - The brief of each record comes from its lesson: the decision, the reasons, the alternatives and what it affects [28] [29].
  - With no lesson for a decision record, nobody starts [14].
  - Every record waits for a person's yes [30] [31].

  **The product model, put right after work landed (R82, built)**
  - R82: /learn-work finds what the model does not say yet, a missing part or a page that is out of date [32] [9] [33].
  - R82: The model is put right only on the person's yes [34] [16] [36].
  - R82, decided and not built yet: In a project that turned the stop off nobody is asked, so the model stays as it is and the lines stay in Drift [34] (Q33) [35].
  - R82: It works today, because /learn-work now starts a product manager for it, which it did not do when this was recommended [5]: one says which page is wrong or missing, and after the yes a new one changes the pages the person approved [33] [36] (proven by [37]).

  **An approved answer, moved up to the project's context**
  - R33, approved and not built yet: Only a person moves an answer up, as its own step outside the work; nothing moves up on its own [38].
  - R33, approved and not built yet: Until it moves up, another issue does not find the answer, and may ask again [39].
  - R33, approved and not built yet: Nothing moves from a project to Phoenix context [38].
  - R33: Today a person at a terminal, or a script, can keep an approved answer: they give the context tool the id of the answer, and the tool writes it into the project's context with who approved it, when and its source [40] [41] [42]. That moves it up, but falls short: it asks no yes of its own, keeps neither who moved it nor their words, records no no, shows no answer that waits to move up, and lets a script keep one [40] [42].

  **What the run keeps on record**
  - Evidence off: no record; summary: one short record, with no limit of words [43], and one check; full: a status after each step and a full record [44] [15].
  - A run that skipped a step, or whose stop the person neither answered nor turned off, closes as incomplete and names it; a sign-off not given is recorded as skipped [45] [46] [47] (proven by [48]).
  - On the issue's branch, what the run wrote is committed by name; on the default branch nothing is, and the reply says so [49].
- Acceptance criteria:

  **One page, one yes**
  - Given lessons, an owed finding and a question, when the page is made, then it holds all of them [7] (proven by [50])
  - Given "sounds good" or "whatever you think", when the stop is on, then nothing is written [2] (proven by [51])
  - Given the stop off, when the run goes on, then the skip is recorded [22] (proven by [51])
  - Must never: anything is written to the project's context before a plain yes while the stop is on [52] (proven by [53])
  - Must never: the page is reworded before it is shown [2] (proven by [50])

  **The lessons, in the project's context**
  - Given a plain yes, when written, then a later issue's lookup finds the lesson in the project's context [25] (proven by [24])
  - Given a lesson that supersedes a page, when written, then that page changes and no second page is added [13] (proven by [23])
  - Given lessons that fail their check, when proposed, then nothing is proposed [13] (not proven by a test of today)
  - Must never: a page of the project's context is written without a plain yes [26] (proven by [54])
  - Must never: anything is written to Phoenix context or Garura's own [3] (proven by [54])

  **A decision record for a hard-to-undo choice**
  - Given a lesson for a decision record and the person's yes, when the records are drafted, then one record is there, proposed [14] (proven by [37])
  - Given no lesson for a decision record, when the step runs, then no agent starts [14] (not proven by a test)
  - Must never: a record is written before the person's yes [4] [55] (proven by [37])
  - Must never: a record is marked accepted [31] (proven by [37])

  **The product model, put right after work landed (R82, built)**
  - R82: Given merged work whose feature is not in the model, when the person types /learn-work and says yes, then the model holds the feature [9] [36] (not proven by a test)
  - R82: Given merged work that made a page untrue, when the person says yes, then the page says what the product does now [32] [16] [36] (not proven by a test)
  - R82, decided and not built yet: Given a project that turned the stop off, when /learn-work runs, then the model stays as it was [34] [35] (not proven by a test)
  - Must never: R82: the model changes before the person's yes [34] [36] (not proven by a test)
  - Must never: R82: a no changes a page [34] [56] (not proven by a test)

  **An approved answer, moved up to the project's context**
  - R33, approved and not built yet: Given an approved answer in one issue's short-term context, when the product owner says yes to moving it up, then it is in the project's context and the next issue's lookup finds it there [57] (not proven by a test)
  - R33, approved and not built yet: Given a person's no, when the answer is offered, then nothing moves and the no is recorded [10] [57] (not proven by a test)
  - Must never: R33, approved and not built yet: anything moves up a tier without a person's yes [57] (not proven by a test)

  **What the run keeps on record**
  - Given a full run, when it is recorded, then the record holds each lesson, where it went and the evidence it rests on [15] (proven by [58])
  - Given a run that skipped any step but the sign-off, when checked, then it closes as incomplete and names that step [45] [46] (proven by [48])
  - Given a run on the default branch, when it ends, then nothing is committed [49] (not proven by a test)
  - Must never: the run's working files or its status are committed [49] (not proven by a test)
  - Must never: a run with a step missing closes as done [45] [46] (proven by [48])
- Example: the page lists L1 for the project's context and L3, the choice of one clock for every visit, for a decision record; Priya types "yes". L1 is written on the project's review shelf, where the next issue's builder finds it, and record 001 is drafted, proposed. A page of the model still says two reminders are sent, and on the same yes it says one.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-8-to-13.md:9
- [2] code: garura:core/components/commands/learn-work/SKILL.md:72-87
- [3] code: garura:core/components/commands/learn-work/SKILL.md:91-94
- [4] code: garura:core/components/commands/learn-work/SKILL.md:95-97
- [5] document: view-executor-definition-and-design.md:511-512
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:46-53
- [7] code: garura:core/components/commands/learn-work/scripts/lessons.py:55-58
- [8] code: garura:core/components/commands/learn-work/SKILL.md:120-121
- [9] document: view-executor-definition-and-design.md:508-509
- [10] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:23-27
- [11] code: garura:core/components/commands/learn-work/scripts/lessons.py:333-339
- [12] document: garura:core/components/commands/learn-work/reference/ice.md:44
- [13] code: garura:core/components/commands/learn-work/scripts/lessons.py:39-43
- [14] code: garura:core/components/commands/learn-work/scripts/lessons.py:1340-1369
- [15] code: garura:core/components/commands/learn-work/scripts/lessons.py:660-700
- [16] document: view-executor-definition-and-design.md:509
- [17] person: statement-2026-12-28.md:2-9
- [18] code: garura:core/components/commands/learn-work/scripts/lessons.py:1322-1331
- [19] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:652-663
- [20] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:709-726
- [21] code: garura:core/components/skills/author-lessons/SKILL.md:139-142
- [22] code: garura:core/components/commands/learn-work/scripts/lessons.py:321-323
- [23] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:494-506
- [24] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:481-492
- [25] code: garura:core/components/commands/learn-work/scripts/lessons.py:394-403
- [26] history: garura:57f4aa9c7a7a1bfa84b0e4be199a52db05482344:core/components/commands/learn-work/scripts/lessons.py:34-42
- [27] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:549-552
- [28] code: garura:core/components/commands/learn-work/scripts/lessons.py:1334-1336
- [29] code: garura:core/components/commands/learn-work/scripts/lessons.py:295-301
- [30] person: Q6
- [31] code: garura:core/components/commands/learn-work/SKILL.md:138
- [32] document: view-executor-definition-and-design.md:497
- [33] code: garura:core/components/commands/learn-work/SKILL.md:53-55
- [34] document: view-executor-definition-and-design.md:501-502
- [35] person: Q33
- [36] code: garura:core/components/commands/learn-work/SKILL.md:98-99
- [37] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:254-272
- [38] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:30-34
- [39] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:4-6
- [40] code: garura:core/tools/context/learning.py:124-129
- [41] test: garura:core/tools/context/test_learning.py:353-362
- [42] code: garura:core/tools/context/context.py:25-27
- [43] person: statement-2026-12-28.md:4
- [44] code: garura:core/components/commands/learn-work/SKILL.md:105-113
- [45] document: garura:core/components/commands/learn-work/reference/ice.md:47
- [46] code: garura:core/components/commands/learn-work/reference/run.yaml:1-5
- [47] code: garura:core/components/commands/learn-work/reference/run.yaml:84-87
- [48] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:229-241
- [49] code: garura:core/components/commands/learn-work/SKILL.md:116-118
- [50] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:274-288
- [51] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:222-228
- [52] code: garura:core/components/commands/learn-work/scripts/lessons.py:346-357
- [53] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:540-545
- [54] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:530-538
- [55] document: garura:core/components/commands/learn-work/reference/ice.md:41
- [56] code: garura:core/components/commands/learn-work/SKILL.md:84-87
- [57] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/memory/fn-promote-page/feature.md:41-44
- [58] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:638-663
- [59] document: garura:core/components/commands/learn-work/reference/ice.md:12, 43
