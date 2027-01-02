# Capability: The project's context learns from merged work, and a person records the UAT sign-off

Serves: bi-47

A script collects what happened, the tech lead drafts lessons citing it, scripts write each to its place after the yes, and the sign-off goes on the issue in the person's words [1] [2].

**Reads and learns:** it reads three things, in this order [22]. First, the commits of the issue's work, and only what those commits changed, never the whole of the code: the code and the tests, which are read and never run [14] [19], the decision records and the design [16]. Second, the issue's short-term context, which holds the work, the evidence and each decision record made for the issue [16] [22]. Third, the project's context, to find what is missing there. A lesson rests on the first two only. Two things are no source of one: what somebody wrote on the pull request, and the verdicts on the work with the findings that a person accepted, which are read for the sign-off only [23]. With a range, it reads only the commits in that range, and the short-term context of the issues they belong to [32]. It learns patterns, standards and whatever else the project's context can store [18].
**For:** anyone who types it, such as a product owner, a tech lead or a developer [3] [31], for one issue, a range of issues [32], a range of commits or a range of merged pull requests [3] [28].
**Out:** submitting a lesson to Phoenix context; the stop's page; the run's proof (C19) [4].
**Never:** writes to Phoenix context or Garura's own; accepts a decision record; changes or removes a line of the changelog; records a sign-off the person did not give in plain words [4].

## Rules

- /learn-work does not update the product model, and learns nothing related to it [15].
- The command holds the steps, the stop and the checks, and it never calls another command [27]. Scripts collect, check, write and post; the command reads no lesson and judges none [1] (proven by [5]).
- The tech lead does the work of /learn-work, as a sub-agent, and nobody else does [24]: it finds the lessons and drafts them, and after the yes it drafts the decision records [25]. It runs on the model the project's settings name for it, and asks the context for what its role must know [6] [7] (proven by [8]).
- The person is asked once, on one page; the stop is on unless the project turns it off [9] [10].
- A missing pull request or run record stops nothing: the collection names it [11] [12] (proven by [13]).

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Learn from the work|person|issue, range of issues, commits or pull requests, sign-off words|the lessons, where each went, the sign-off|no issue on the base: no message, because it is asked for; nothing to learn from: "Nothing to learn from yet"|
|Collect what happened|product|issue, range of issues, commits or pull requests|the evidence|not a repository: "is not a git repository"; not merged: "not merged; it is left out"; merge commit missing: "pull the base branch and run again"|
|Draft the lessons|tech lead|the evidence, the project's context|the lessons|none|
|Check the lessons|product|the lessons, the evidence|every problem at once|no evidence: "cites no evidence"; unknown evidence: "which the collector did not find"; not a rule: "the rule is not When, do, because"; a point missing: "one of its three points is missing"; the learning too long: "the learning is longer than 160 characters"; shared context: "names Garura's own or the global context"; an email: "holds an email address"; a key or a password: "looks like it holds a key or a password"; the name of a person or a client: "write roles, never people or clients" [29] [30]; still failing: no message, because the run stops and shows what fails|
|Judge the lessons|context tool|the lessons|for each lesson, whether the project should learn it and why, and the kind it is moved to when it was drafted as another one [21]|it can judge none of them: "nobody could say whether the lessons are worth learning, so nothing is learned"; it cannot judge one of them: no message, because the others go on and the page names that one [26]|
|Approve the lessons|person|their words|the yes|not a plain yes: no message, because Garura asks again and writes nothing|
|Write the lessons|product|the lessons, the yes|pages written, or updates waiting|the tool refuses one: no message, because the tool's words are shown|
|Draft the decision records|tech lead|each record's brief|records, proposed|none|
|Record the sign-off|person|their words, who, what was checked|one comment on the issue|no sign-off: "the words hold no sign-off"; a hedge: "it is not a sign-off"; a no: "the words say the work is not signed off"; nothing checked: "does not say what was checked"; no one: "names no person"; verdict not a pass: "sign off despite it"; tracker refused: no message, because the tracker's words are shown|
|Close the learning run|product|the issues of the run, the evidence setting|the run record, and the mark in the folder of each issue of the run [33]|its check fails: no message, because the run closes as incomplete, and its mark is left all the same [34]|

Messages shortened from the code, except two. The design of 2026-12-31 refuses a lesson with a point missing, and one whose learning is too long, and gives no message for either [20]. The two messages in the table only name what is wrong.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:10-13
- [2] history: garura:57f4aa9c7a7a1bfa84b0e4be199a52db05482344:core/components/commands/learn-work/reference/ice.md:5-18
- [3] history: garura:57f4aa9c7a7a1bfa84b0e4be199a52db05482344:core/components/commands/learn-work/reference/ice.md:32-33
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
- [18] person: statement-2026-12-30-learn-work.md:34
- [19] person: Q72
- [20] person: statement-2026-12-31.md:26
- [21] history: garura:21e120780cba8fbee003d39a531bf6346a76429c:core/components/commands/learn-work/scripts/lessons.py:909-918
- [22] person: approved-ice-2027-01-01.md:27-30
- [23] person: statement-2027-01-01.md:20
- [24] person: approved-ice-2027-01-01.md:25
- [25] person: statement-2027-01-01.md:19
- [26] person: statement-2027-01-01.md:22
- [27] person: approved-ice-2027-01-01.md:9
- [28] history: garura:21e120780cba8fbee003d39a531bf6346a76429c:core/components/commands/learn-work/reference/ice.md:30
- [29] person: statement-2027-01-01.md:25
- [30] history: garura:21e120780cba8fbee003d39a531bf6346a76429c:core/components/commands/learn-work/scripts/lessons.py:145-153
- [31] person: Q75
- [32] person: Q76
- [33] person: statement-2027-01-01-2.md:13, 22
- [34] person: Q81
