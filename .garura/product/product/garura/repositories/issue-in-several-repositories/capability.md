# Capability: Take one issue through each repository it needs

Serves: bi-49   ·   Stage: confirmed - 2026-12-28

An issue that needs several repositories is planned once, worked in one session for each repository, and closed when the last of them has landed [1] [2] [5].

**Words:** the *home*, the *code* and an *executor* are those of "Work on code that lives outside the home".
**For:** a developer or a tech lead (A10); the person who signs the work off.
**Out:** opening the sessions, which the person or the orchestrator does (fn-follow-work-until-landed).
**Recommended, approved:** R92, built and confirmed [10].
**Never:** builds another repository's task [3]; closes an issue while a repository it needs waits [5]; counts an old landing for new work [6].

## Rules

- A session has one issue in one repository [3].
- A repository's own test and build command run for it, when the design gives them [8]; else the design's one (A67).
- A review and a landing of one repository, and the next command there, look only at its own tasks (A73).
- Where home and code are one folder, nothing of this changes anything [9].
- Where code repositories are set, these rules win over another command's page (A44).

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Split the work by repository|the product|a plan's tasks and checkpoints|the repository of each; the list the issue needs|one names none, where several are set: "<task> has no repository; name the one it works in: <repositories>"|
|Build a repository's tasks|developer|an issue, a repository|its tasks, one commit each|only waiting tasks are left: "Nothing can start: <task> waits on <task> of <repository>."|
|Close the issue|the product|a landing|the issue, closed|another repository waits: "<issue> stays open: its work in <repositories> has not landed yet."|
|Go on after a landing|developer|an issue that landed|a new request; a new copy and branch, when the landed copy is gone|none|
|Check a repository's work|tester, tech lead, developer|an issue, a repository|that repository's QA verdict|nothing was built there: "There is no copy of <repository> for <issue> yet: the command that starts the work makes it."; the set-up line has no yes: no message, because the line is shown and asked, as before a new copy; its set-up failed: "Setting up what landed in <repository> failed, so it cannot be checked."|
|Rest the sign-off on every repository|the product|each repository's QA verdict|the worst of them, and those nobody checked|verdict not a pass: as in Record the sign-off|

## Sources
- [1] person: statement-2026-12-24-code-apart.md:24-25
- [2] person: statement-2026-12-25.md:7
- [3] person: statement-2026-12-25.md:8
- [5] person: statement-2026-12-25.md:10
- [6] person: statement-2026-12-25.md:11
- [8] person: statement-2026-12-25.md:14
- [9] person: statement-2026-12-25.md:21
- [10] person: statement-2026-12-28-confirmed.md:3-13
