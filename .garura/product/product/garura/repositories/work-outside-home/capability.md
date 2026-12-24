# Capability: Work on code that lives outside the home

Serves: bi-36   ·   Stage: confirmed - 2026-12-24

A person says once where the code is; every command then keeps Garura's files in the home and works on the code in the right repository [1].

**Words:** the *home* holds Garura's files; commands are typed there [2]. The *code* is one repository of the team [1]. An *executor* is one issue in one repository [3]. A *request* is a pull or merge request [1].
**For:** a team lead (A9); a developer whose commands work on the code (A10).
**Out:** where issues are kept (bi-35) [4]; starting executors by itself [5].
**Recommended, approved:** R80 to R85.
**Never:** uses another folder than the one set [2]; puts Garura's files in the team's code; blames one executor for another [6].

## Rules

- With home and code in one folder, only how an issue is named changes (fn-name-issue-where-id-means) [7].
- Only code, tests, the line of a changelog the team keeps, and the request with its comments reach the team's repository [8]; all else stays in the home [9].
- An issue is done, and closes, when the last repository it needs has landed, never at the first landing [3] (A17).
- Each repository has a test command of its own (A26); /validate-work runs the product from the code [9].
- Where another command's page takes the issue from the branch, closes it at the merge or writes "#<n>", these rules win once code repositories are set (A19).
- Lines the design does not word are ours (A14).

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Say where the code is|team lead|the facts of each repository, as DATA.md names them|the repositories the commands work in|none|
|Keep the repositories an issue needs|the product|the approved plan, or the cause of a defect|the list of repositories|none|
|Reach the code|the product|a repository's name|its folder|not there: "<repository> is not at <folder>. Clone it there, or correct `path` under `code:` in .garura/core/config.yaml."; not a repository: "<folder> is not a git repository."; another repository's clone: "<folder> is a clone of <its repository>, not of <the repository set>."; a repository or folder not set: "<what was given> is not set under `code:` in .garura/core/config.yaml. Name one that is: <the repositories>."|
|Start an executor|developer|an issue, a repository|the home, the repository, its copy, its base|a repository or folder not set: as in Reach the code; the copy is on another branch: "The copy of <repository> for <issue> is on <branch>, not on <the issue's branch>."; the set-up failed: "Setting up the copy of <repository> for <issue> failed: <command>: <its last line>"|
|Check an executor's changes|the product|the copy, what the run left before|the changes of this work|changes this work did not make: "The copy of <repository> for <issue> holds changes this work did not make: <files>. Commit them or take them out."|
|Commit to the team's code|the product|the files of the work, the message|the commit|it holds Garura's files: "This commit holds files of Garura: <files>. They stay in the home. Nothing was committed."|
|Name the issue|the product|the issue, where its issues are kept, the repository|its key, its number or nothing|none|
|Find an issue's commits|the product|an issue|its commits and its request in each repository|none|
|Clear a copy|the product|an issue that landed in a repository|the copy gone|it holds unsaved or unpushed work: "The copy of <repository> for <issue> is kept: it holds work that is not saved or not pushed."|

## Sources
- [1] document: design-2026-12-24-code-apart.md:3-4
- [2] document: design-2026-12-24-code-apart.md:51-52
- [3] person: statement-2026-12-24-code-apart.md:24-25
- [4] person: statement-2026-12-24-code-apart.md:27
- [5] document: design-2026-12-24-code-apart.md:45
- [6] person: statement-2026-12-24-code-apart.md:12
- [7] document: design-2026-12-24-code-apart.md:98
- [8] document: design-2026-12-24-code-apart.md:86
- [9] document: design-2026-12-24-code-apart.md:55-64
