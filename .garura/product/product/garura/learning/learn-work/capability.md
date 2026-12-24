# Capability: Learn from merged work, append the changelog and record the UAT sign-off

Serves: bi-23, bi-24

A script collects what happened, a lessons analyst drafts lessons citing it, scripts write each to its place on the person's yes, and the sign-off goes on the issue in the person's words [1] [2].

**Reads and learns:** merged code, tests and history, running no test; the design, the UX and the ways of working [14].
**For:** a product owner, a tech lead or a developer, for one issue or a range of merged pull requests [3].
**Out:** submitting a lesson to Phoenix context (C17); the stop's page and the run's proof (C18, C19) [4].
**Never:** writes to Phoenix context or Garura's own; accepts a decision record; changes or removes a line of the changelog; records a sign-off the person did not give in plain words [4].

## Rules

- Scripts collect, check, write, append and post; the command reads no lesson and judges none [1] (proven by [5]).
- The lessons analyst runs on the model the project's settings name for it, and asks the context for what its role must know [6] [7] (proven by [8]).
- The person is asked once, on one page; the stop is on unless the project turns it off [9] [10].
- A missing pull request or run record stops nothing: the collection names it [11] [12] (proven by [13]).

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Learn from the work|person|issue or pull requests, sign-off words|the lessons, where each went, the sign-off|no issue on the base: no message, because it is asked for; nothing to learn from: "Nothing to learn from yet"|
|Collect what happened|product|issue, pull requests|the evidence|not a repository: "is not a git repository"; not merged: "not merged; it is left out"; merge commit missing: "pull the base branch and run again"|
|Draft the lessons|lessons analyst|the evidence|the lessons|none|
|Check the lessons|product|the lessons, the evidence|every problem at once|no evidence: "cites no evidence"; unknown evidence: "which the collector did not find"; not a rule: "the rule is not When, do, because"; shared context: "names Garura's own or the global context"; an email: "holds an email address"; still failing: no message, because the run stops and shows what fails|
|Approve the lessons|person|their words|the yes|not a plain yes: no message, because Garura asks again and writes nothing|
|Write the lessons|product|the lessons, the yes|pages written, or updates waiting|the tool refuses one: no message, because the tool's words are shown|
|Append the changelog|product|the changelog lines|lines added|a rewrite: "would change or remove an existing line; nothing was written"; changed since: "an existing line was changed or removed"; deleted: "the changelog was deleted"|
|Draft the decision records|lessons analyst|each record's brief|records, proposed|none|
|Record the sign-off|person|their words, who, what was checked|one comment on the issue|no sign-off: "the words hold no sign-off"; a hedge: "it is not a sign-off"; a no: "the words say the work is not signed off"; nothing checked: "does not say what was checked"; no one: "names no person"; verdict not a pass: "sign off despite it"; tracker refused: no message, because the tracker's words are shown|
|Put the model right|person|a yes, same page|the model corrected (R82) [15]|no yes: no message, because nothing changes|
|Close the learning run|product|the evidence setting|the run record|its check fails: no message, because the run closes as incomplete|

Messages shortened from the code.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:10-13
- [2] document: garura:core/components/commands/learn-work/reference/ice.md:5-18
- [3] document: garura:core/components/commands/learn-work/reference/ice.md:32-33
- [4] code: garura:core/components/commands/learn-work/SKILL.md:128-134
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
- [15] document: view-executor-definition-and-design.md:508-512
