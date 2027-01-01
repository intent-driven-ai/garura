# Feature: Record the UAT sign-off

Serves: bi-47   ·   Stage: confirmed - 2026-12-28

## Intent
The person's acceptance of the work goes on the issue as one comment, only when their words are an explicit yes that says what they checked; it names what is still owed, and says so plainly when QA did not pass or never ran [1] [2] [3] [4].

## Context
- Who: the person who typed /learn-work with their sign-off, by their name in the repository's settings or the one they give [5]; the product, a script, collects what is owed [6].
- Depends on: Q11.
- Read first: bi-47; the capability's rules; Give one verdict, say what failed, and show it to a person for their review.
- Out of scope: fixing what is owed, or letting the work go on with a finding (/fix-work, /review-work); running QA again (/validate-work); several repositories (fn-finish-issue-in-every-repository).

## Expectation
- What the person sees and enters:
  - Their words, such as "signed off: I booked a visit", and what they checked; the comment, on the page, before it is posted [5] [7].
  - A "Still owed" part on the page, one line each, or "Nothing is owed." [8].
  - When QA did not pass or never ran: the question whether they sign off despite the verdict, naming it, and that /validate-work or /fix-work comes first otherwise; their answer [9].
- When it is refused:
  - Record the sign-off > no sign-off
  - Record the sign-off > a hedge
  - Record the sign-off > a no
  - Record the sign-off > nothing checked
  - Record the sign-off > no one
  - Record the sign-off > tracker refused
  - Record the sign-off > verdict not a pass
- What the product keeps:
  - The sign-off, as DATA.md names it [2], with the verdict it was given despite, when there is one [10].
  - Each owed line as evidence: what, who accepted it, why and until when [6] [11].
- What it sends: one comment on the issue, as the sign-off holds it [12], with the owed lines [4]; signed off despite the QA verdict, one more line says that this was the person's own choice [3].
- Rules:

  **What counts as a sign-off**
  - A hedge such as "sounds good" or "lgtm", or a "not", is no sign-off [13] (proven by [14]).
  - What was checked is given, or is at least three words after the sign-off [15].
  - It rests on the newest QA verdict, from its run, else its comment [16] (proven by [17]).
  - The same words a second time post nothing [2] (proven by [18]).

  **What is still owed**
  - Acceptances come from the pull request and the issue's record of accepted findings, each counted once [11] (proven by [19]).
  - A quality guard that was off when the change was reviewed is owed too [11] [20] (proven by [21]).

  **Signing off despite the QA verdict**
  - The person must name the verdict they sign off despite; "none" when QA never ran [22] [23] (proven by [24]).
  - With no QA verdict the comment says validate-work has not run on this work (Q11) [3] (proven by [24]).
- Acceptance criteria:

  **What counts as a sign-off**
  - Given a sign-off on a passed QA verdict, when recorded, then one comment holds who, when, what, the words and the verdict [2] (proven by [25])
  - Given a verdict that did not check the hidden tests, when recorded, then the comment says so [12] (proven by [26])
  - Must never: "sounds good" or "whatever you think" is recorded [13] (proven by [27])
  - Must never: a sign-off is recorded without what was checked [2] (proven by [28])

  **What is still owed**
  - Given a finding accepted on the pull request and in the issue's record, when collected, then it is owed once [11] (proven by [19])
  - Given a review run with the quality guard off, when collected, then that is owed [11] (proven by [21])
  - Given an owed finding, when the sign-off is posted, then it lists it as still owed [4] (proven by [29])
  - Must never: an owed finding is left off the page [8] [30] (proven by [31])
  - Must never: one acceptance is owed twice [11] (proven by [19])

  **Signing off despite the QA verdict**
  - Given a failed QA verdict, when the person signs off without naming it, then nothing is posted [22] (proven by [24])
  - Given a failed QA verdict, when the person signs off despite it, then the comment says so [3] (proven by [24])
  - Given no QA verdict, when the person signs off despite none, then the comment says QA has not run (Q11) [3] [22] (proven by [24])
  - Must never: a sign-off despite a verdict is recorded without the person's own words [32] (not proven by a test)
  - Must never: the comment hides that the verdict was not a pass [3] (proven by [24])
- Example: Priya signs off #42, "booked and cancelled a visit"; the comment rests on the QA pass and lists F2, accepted "until the next release", as still owed. QA of #43 failed on one speed number; she says she signs off despite the failure, and the comment names it.

## Sources
- Checked against: garura 21e120780cba8fbee003d39a531bf6346a76429c
- [1] person: statement-2026-12-28-features-8-to-13.md:9
- [2] code: garura:core/components/commands/learn-work/scripts/record_uat.py:177-220
- [3] code: garura:core/components/commands/learn-work/scripts/record_uat.py:118-127
- [4] code: garura:core/components/commands/learn-work/scripts/record_uat.py:128-131
- [5] code: garura:core/components/commands/learn-work/SKILL.md:58-70
- [6] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:48-49
- [7] code: garura:core/components/commands/learn-work/scripts/lessons.py:1126-1131
- [8] code: garura:core/components/commands/learn-work/scripts/lessons.py:1141-1142
- [9] code: garura:core/components/commands/learn-work/SKILL.md:69-70
- [10] code: garura:core/components/commands/learn-work/scripts/record_uat.py:217
- [11] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:643-655
- [12] code: garura:core/components/commands/learn-work/scripts/record_uat.py:118-132
- [13] code: garura:core/components/commands/learn-work/scripts/record_uat.py:50-77
- [14] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:43-47
- [15] code: garura:core/components/commands/learn-work/scripts/record_uat.py:80-84
- [16] code: garura:core/components/commands/learn-work/scripts/record_uat.py:97-115
- [17] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:113-134
- [18] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:163-170
- [19] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:196-207
- [20] history: garura:21e120780cba8fbee003d39a531bf6346a76429c:core/components/commands/learn-work/reference/ice.md:50
- [21] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:154-166
- [22] code: garura:core/components/commands/learn-work/scripts/record_uat.py:191-198
- [23] code: garura:core/components/commands/learn-work/SKILL.md:99-101
- [24] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:150-161
- [25] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:72-85
- [26] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:87-100
- [27] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:136-143
- [28] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:145-148
- [29] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:102-111
- [30] code: garura:core/components/commands/learn-work/SKILL.md:72-80
- [31] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:520-534
- [32] code: garura:core/components/commands/learn-work/SKILL.md:137
