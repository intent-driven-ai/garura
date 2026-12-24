# Capability: Work on code that lives outside the home

Serves: bi-37   ·   Stage: proposed

A person says once where the code is; every command works in the right repository [1].

**Words:** the *home* holds Garura's files [2]. The *code* is one team repository [1]. An *executor* is one issue in one repository [3].
**For:** a team lead (A9); a developer (A10).
**Out:** where issues are kept (bi-35) [4]; starting executors unasked [5].
**Recommended, approved:** R85 to R90. Proposed by the one who builds it, not asked for [8]: the set-up yes; when a copy goes or stays.
**Never:** uses another folder than the one set [2]; puts Garura's files in the team's code; blames one executor for another [6].

## Rules

- Only code, tests, the line of a changelog the team keeps, and the request (pull or merge) with its comments reach the team's repository [7]; all else stays home [2].
- An issue is done, and closes, when the last repository it needs has landed [3] (A42).
- Each repository has its own test command (A51); /validate-work runs the product from the code [2].
- Where repositories are set, these rules win over other pages on branch, closing and "#<n>" (A44).

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Say where the code is|team lead|repositories (DATA.md)|the repositories|a login in the address: "The address of <repository> holds a login. Take it out; git's own sign-in does it."|
|Keep the repositories an issue needs|the product|a plan or defect's cause|their list|none|
|Reach the code|the product|a repository's name|its folder|not there: "<repository> is not at <folder>. Clone it there, or correct `path` under `code:` in .garura/core/config.yaml."; not a repository: "<folder> is not a git repository."; another repository's clone: "<folder> is a clone of <other>, not of <repository>."; not set: "<name> is not set under `code:` in .garura/core/config.yaml. Name one that is: <repositories>."; typed where the code is: "This folder holds the team's code. Run this from <home>."|
|Allow a set-up command|developer|a yes to the line shown|the yes, kept|no yes: "<repository> runs this in each new copy: <line>. Say yes, or remove `setup`."|
|Start an executor|developer|an issue, a repository|home, repository, copy, base|not set: as in Reach the code; the copy is on another branch: "The copy of <repository> for <issue> is on <branch>, not on <its branch>."; another's branch: "<repository> already has <branch>, which this work did not make."; its repository removed: "<issue> is in <repository>, which is no longer set under `code:` in .garura/core/config.yaml. Those set are <repositories>."; its branch is gone: "<branch> of <issue> is gone and its work has not landed. Bring it back."; no base known: "The host of <repository> names no base branch. Set `base`."; the set-up failed: "Setting up the copy of <repository> for <issue> failed: <program>: <last line>"|
|Check an executor's changes|the product|the copy, what the run left before|this work's changes|changes this work did not make: "The copy of <repository> for <issue> holds changes this work did not make: <files>. Commit them or take them out."|
|Commit to the team's code|the product|files, message|the commit|it holds Garura's files: "This commit holds files of Garura: <files>. They stay in the home. Nothing was committed."|
|Name the issue|the product|issue, repository|its key, number or nothing|none|
|Find an issue's commits|the product|an issue|each repository's commits and request|none|
|Clear a copy|the product|a copy whose work landed|folders gone|unsaved or unpushed work: "The copy of <repository> for <issue> is kept: it holds work not saved or pushed."; files nobody can make again: "The copy of <repository> for <issue> is kept: nobody can make <files> again."|

## Sources
- [1] document: design-2026-12-24-code-apart.md:3-4
- [2] document: design-2026-12-24-code-apart.md:51-64
- [3] person: statement-2026-12-24-code-apart.md:24-25
- [4] person: statement-2026-12-24-code-apart.md:27
- [5] document: design-2026-12-24-code-apart.md:45
- [6] person: statement-2026-12-24-code-apart.md:12
- [7] document: design-2026-12-24-code-apart.md:86
- [8] document: clarifications-2026-12-25.md:20-21
