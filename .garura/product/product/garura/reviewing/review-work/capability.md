# Capability: Review the committed work and give it a verdict by rule, without merging

Serves: bi-8, bi-15, bi-16, bi-17

Committed work goes up as one pull request, and reviewers who did not write it give one verdict by rule [1].

**For:** a developer or a tech lead, on the issue's branch [2].
**Out:** fixing a finding (/fix-work); merging (/merge-work) [3] [4].
**Never:** merges, approves or closes the pull request; force-pushes; does a failed reviewer's work [4].

## Rules

- Each reviewer is a new agent in a fresh context and reads no other's answer [5] (proven by [6]).
- Nothing of the hidden eval reaches a reviewer [7] (proven by [8]).
- Files Garura's own install laid are not reviewed, scanned or guarded, only counted [9] (proven by [10]).
- Its reviewers judge engineering standards, security, performance, web accessibility and the technical design, through the context tool: issue, project, then Phoenix context [11] [12] [15].
- It works on GitHub, GitLab, or with a project file when there is no host [13] (proven by [14]).
- A fix with no plan and no task list is reviewed too, as fn-review-fix-without-plan says; that page wins over the others there (A61).

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Review the work|developer, tech lead|issue, part, depth|the pull request, one verdict|no issue: "/shape-work comes first"; not clean: "commit or set them aside first"; open task: "finish them with /build-work"; unknown part: "the task list does not list" it; no task: "run /shape-work first"; nothing ahead: "nothing to review"; on the base: "not on the issue's branch"|
|Build the body|the product|plan, task list|title, body|no title: "the plan has no title"; another issue: "the plan of #<m>, not of #<n>"|
|Open the pull request|the product|title, base, body|the pull request|push refused: no message, because the host's words are shown; off target: "points at another base", and it goes on|
|Check the models|the product|the models|ok|same: "the builder's own model"; second: "the reviewer's model"|
|Hand over the change|the product|merge base, criteria|the reviewers' inputs|empty: "no diff"; nothing new: "Fix a finding, or accept it"; no patterns: "nothing was scanned"|
|Decide the verdict|the product|reports, guard, scan|verdict, comment|missing: "the report is missing"; earlier: "of an earlier review"; label: "an unknown label"; guard: "the floor guard could not run"; stopped: "There is no verdict"|
|Post the verdict|the product|comment, pull request|one comment|posted: "already on the pull request"; host refused: no message, because the host's words are shown|
|Keep the records|the product|the run's records|one commit|a secret: "looks like a secret"|
|Accept a finding|developer, tech lead|ids, reason, end date|the acceptance|no ids: "name the findings"; no reason: "needs a reason"; unknown: "no finding <id>"; not must-fix: "need not be fixed"; no review: "run /review-work first"; no end date: "add the day it ends"; bad date: "at most a year away"; wrong branch: "switch to <branch>"; nobody: "no one is named"|

Messages shortened from the code.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/review-work/SKILL.md:1-6
- [2] document: garura:core/components/commands/review-work/reference/ice.md:34
- [3] code: garura:core/components/commands/review-work/SKILL.md:131-134
- [4] history: garura:a6d0b21f:core/components/commands/review-work/SKILL.md:146-150
- [5] code: garura:core/components/commands/review-work/SKILL.md:75-76
- [6] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:92-102
- [7] code: garura:core/components/commands/review-work/scripts/reviewer_inputs.py:89-100
- [8] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:79-91
- [9] code: garura:core/components/commands/_shared/garura_install.py:1-12
- [10] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:220-237
- [11] code: garura:core/components/commands/_shared/handoff.py:329-355
- [12] document: answers-c3-2026-12-16.md:1
- [13] code: garura:core/components/skills/open-pr/scripts/open_pr.py:21-23
- [14] test: garura:core/components/skills/open-pr/scripts/test_open_pr.py:64-74
- [15] document: statement-2026-12-17-c7.md:1
