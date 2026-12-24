# Feature: Say where the code is

Recommended: R80, from the person

Serves: bi-36   ·   Stage: confirmed - 2026-12-24

## Intent
A team lead says once where each repository of the code is, and every command works there while Garura's files stay in the home [1].

## Context
- Who: a team lead, who edits the project's settings of Garura in the home; no sign-in (A9) [2].
- Depends on: A9, A24, A25, A27.
- Read first: bi-36; the capability's rules.
- Out of scope: where issues are kept (fn-choose-where-work-is-kept); checking the folder (fn-stop-on-wrong-code-folder).

## Expectation
- What the person sees and enters: for each repository, a name, its folder as seen from the home, its address, and where its requests open: GitHub, GitLab or on this machine. Two more may be left out: the base branch, and what to run once in each new copy [2].
- When it is refused: never.
- What the product keeps: the repositories of the code [2].
- What it sends: at a command's start, one line with the home, the repository, its copy and its base [3].
- Rules:
  - With one folder for both, the setting is left out [2] and nothing changes but how an issue is named [4].
  - A repository the product model names has the same name here: that is how a product points to its code. The model holds no folder and no host [5]. The model lists the product's repositories (A24).
  - Requests open where their repository's platform says; the tracker setting then says only where issues are (A25).
  - With no base branch given, work starts from the default branch of the repository's host (A27).
- Acceptance criteria:
  - Given web-app set with its folder, when /fix-work runs in the home, then the branch and the commits are in web-app and the notes are in the home [1] [3]
  - Given no setting, when a command runs, then home and code are the same folder, as before [2] [4]
  - Given issues in Jira and web-app on GitLab, then its request opens on GitLab (A25)
  - Must never: a file of Garura is written into a repository of the code [6]
  - Must never: the product model names a folder or a host of the code [5]
- Example: A shop's team sets web-app and api, both beside the home. /fix-work PAY-123 answers "Home: here. Code: web-app, in its own copy for PAY-123, from main."

## Sources
- [1] document: design-2026-12-24-code-apart.md:3-4
- [2] document: design-2026-12-24-code-apart.md:14-23
- [3] document: design-2026-12-24-code-apart.md:8
- [4] document: design-2026-12-24-code-apart.md:98
- [5] document: design-2026-12-24-code-apart.md:24-25
- [6] person: statement-2026-12-24-code-apart.md:12
