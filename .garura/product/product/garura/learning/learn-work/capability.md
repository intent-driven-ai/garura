# Capability: The project's context learns from merged work, and a person records the UAT sign-off

Serves: bi-47

A script collects what happened, a lessons analyst drafts lessons citing it, scripts write each to its place on the person's yes, and the sign-off goes on the issue in the person's words [1] [2].

**Reads and learns:** it learns from the code and the tests that the merged work changed, running no test [14] [19]; from the decision records and the design for the issue [16]; from the issue's short-term context [16]; and from what reviewers wrote on the pull request [17]. It learns patterns, standards and whatever else the project's context can store [18].
**For:** a product owner, a tech lead or a developer, for one issue or a range of merged pull requests [3].
**Out:** submitting a lesson to Phoenix context; the stop's page; the run's proof (C19) [4].
**Never:** writes to Phoenix context or Garura's own; accepts a decision record; changes or removes a line of the changelog; records a sign-off the person did not give in plain words [4].

## Rules

- /learn-work does not update the product model, and learns nothing related to it [15].
- Scripts collect, check, write and post; the command reads no lesson and judges none [1] (proven by [5]).
- The lessons analyst runs on the model the project's settings name for it, and asks the context for what its role must know [6] [7] (proven by [8]).
- The person is asked once, on one page; the stop is on unless the project turns it off [9] [10].
- A missing pull request or run record stops nothing: the collection names it [11] [12] (proven by [13]).

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Learn from the work|person|issue or pull requests, sign-off words|the lessons, where each went, the sign-off|no issue on the base: no message, because it is asked for; nothing to learn from: "Nothing to learn from yet"|
|Collect what happened|product|issue, pull requests|the evidence|not a repository: "is not a git repository"; not merged: "not merged; it is left out"; merge commit missing: "pull the base branch and run again"|
|Draft the lessons|lessons analyst|the evidence|the lessons|none|
|Check the lessons|product|the lessons, the evidence|every problem at once|no evidence: "cites no evidence"; unknown evidence: "which the collector did not find"; not a rule: "the rule is not When, do, because"; a point missing: "one of its three points is missing"; the learning too long: "the learning is longer than 160 characters"; shared context: "names Garura's own or the global context"; an email: "holds an email address"; still failing: no message, because the run stops and shows what fails|
|Judge the lessons|context tool|the lessons|for each lesson, whether the project should learn it and why, and the kind it is moved to when it was drafted as another one [21]|it cannot judge: "nobody could say whether the lessons are worth learning, so nothing is learned"|
|Approve the lessons|person|their words|the yes|not a plain yes: no message, because Garura asks again and writes nothing|
|Write the lessons|product|the lessons, the yes|pages written, or updates waiting|the tool refuses one: no message, because the tool's words are shown|
|Draft the decision records|lessons analyst|each record's brief|records, proposed|none|
|Record the sign-off|person|their words, who, what was checked|one comment on the issue|no sign-off: "the words hold no sign-off"; a hedge: "it is not a sign-off"; a no: "the words say the work is not signed off"; nothing checked: "does not say what was checked"; no one: "names no person"; verdict not a pass: "sign off despite it"; tracker refused: no message, because the tracker's words are shown|
|Close the learning run|product|the evidence setting|the run record|its check fails: no message, because the run closes as incomplete|

Messages shortened from the code, except two. The design of 2026-12-31 refuses a lesson with a point missing, and one whose learning is too long, and gives no message for either [20]. The two messages in the table only name what is wrong.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:10-13
- [2] document: garura:core/components/commands/learn-work/reference/ice.md:5-18
- [3] document: garura:core/components/commands/learn-work/reference/ice.md:32-33
- [4] code: garura:core/components/commands/learn-work/SKILL.md:127-134
- [5] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:174-184
- [6] code: garura:core/config.yaml:148-149
- [7] code: garura:core/components/commands/learn-work/SKILL.md:45-48
- [8] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:108-118
- [9] code: garura:core/components/commands/learn-work/SKILL.md:65-76
- [10] code: garura:core/config.yaml:129
- [11] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:323-336
- [12] person: Q5
- [13] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:136-148
- [14] person: statement-2026-12-17-c10.md:1
- [15] person: statement-2026-12-30-learn-work.md:32
- [16] person: statement-2026-12-30-learn-work.md:19
- [17] person: statement-2026-12-30-learn-work.md:25
- [18] person: statement-2026-12-30-learn-work.md:34
- [19] person: Q72
- [20] person: statement-2026-12-31.md:26
- [21] history: garura:21e120780cba8fbee003d39a531bf6346a76429c:core/components/commands/learn-work/scripts/lessons.py:909-918
