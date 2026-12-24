# Capability: Keep issues and pull requests on GitHub, GitLab or as plain files in the repository

Serves: bi-35

One setting says where issues and pull requests live: local, GitHub or GitLab; a second one keeps only the issues in Jira; ADO and Linear stop [1] [2]. Where code repositories are set, both say only where issues are; requests follow fn-say-where-code-is (A25). Every command goes through one client [3]. Local keeps them as files and merges with git here [4]. One helper names Garura's places [5].

**For:** a team lead (A9); a developer whose commands use it (A10).
**Out:** what commands write (C4 to C11); merge style (C20); product name (C1); host guessed at install (C12).
**Recommended, approved:** R67 to R73.
**Never:** picks the host from the git remote; deletes a branch on a merge [6] [7].

## Rules

- "There is none" reads as none; a host that could not say, or refused, is an error with its words [8].
- The code goes to the git remote whatever the setting [1].

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Choose where work is kept|team lead|a tracker, the host's owner, name and host|where issues and pull requests live|a tracker it does not know: "<the settings file> says tracker.platform is <value>, and it can be local, github, gitlab, jira, ado or linear."|
|Reach the tracker|the product|a command's call|the answer|a tracker not built yet: "The <tracker> tracker is not built yet: set tracker.platform to local, github or gitlab."; the host could not say or refused: "<the call> failed: <the host's words>"|
|Read an issue|the product|a number, a label or words|the issue, or the open issues|a local issue with no front matter: "<its file> has no front matter between two --- lines"|
|Change an issue|the product|a title, a body, a kind, a comment or a close|the issue|no such local issue: "there is no local issue #<n>"; its body on GitHub with no owner and name: "edit-issue-body needs the owner and name in the config"|
|Open a pull request|the product|branch, base, title, body|its number and address|one open already: "pull request #<n> is already open for <branch>"; no such branch: "the branch <branch> is not in this repository"; no other base: "a pull request needs a base branch other than its own; <base> is the branch itself"|
|Change a pull request|the product|a title, a body or a comment|the pull request|no such local one: "there is no local pull request #<n>"|
|Find pull requests|the product|an issue or a branch|each, newest first|neither: "find-prs needs an issue or a branch"|
|Merge a pull request|the product|number, style, the checked head|the merge commit|a style it does not know: "merge style must be one of squash, merge, rebase"; the head moved: "<branch> moved to <commit> after <commit> was checked"; not open: "pull request #<n> is <a draft, merged or closed>"; it conflicts: "<branch> does not merge into <base>"; nothing new: "<branch> holds nothing that <base> lacks"; the base cannot move: "<base> could not move to the merge, so nothing landed"|
|Read the checks|the product|number|pass, fail, pending or none|none|
|Rename a place|team lead|a place, a folder|its path|a place it does not know: "<the settings file> names the place <word>, which Garura does not know. The places are <the places>."; outside its part: "<the settings file> says the place <word> is <value>, and it must be <where>: the layout of .garura/ is fixed."; two alike: "<the settings file> gives two places of an issue's folder the same name."|
|Find the issue's folder|the product|a number, a key or none|the folder|none|
|Read changed files|the product|a change|each name|none|

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/config.yaml:8-14
- [2] code: garura:core/components/commands/_shared/settings.py:76-83
- [3] code: garura:core/components/commands/_shared/tracker.py:5-14
- [4] code: garura:core/components/commands/_shared/local_tracker.py:2-26
- [5] code: garura:core/components/commands/_shared/places.py:2-15
- [6] test: garura:core/components/commands/_shared/test_tracker.py:113-114
- [7] code: garura:core/components/commands/_shared/tracker.py:644-646
- [8] code: garura:core/components/commands/_shared/tracker.py:49
