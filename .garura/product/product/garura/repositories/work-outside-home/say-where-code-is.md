# Feature: Say where the code is

Recommended: R85, from the person

Serves: bi-37   ·   Stage: proposed

## Intent
A team lead says once where each repository of the code is, and every command works there while Garura's files stay in the home [1].

## Context
- Who: a team lead, who edits the project's settings of Garura in the home; no sign-in (A9) [2].
- Depends on: A9, A49, A50, A52, A56.
- Read first: bi-37; the capability's rules.
- Out of scope: fn-choose-where-work-is-kept; fn-stop-on-wrong-code-folder.

## Expectation
- What the person sees and enters: for each repository, a name, its folder as seen from the home, its address, and where its requests open: GitHub, GitLab or on this machine. Two may be left out: the base branch, and what to run once in each new copy [2].
- When it is refused:
  - Say where the code is > a login in the address
  - Start an executor > no base known
- What the product keeps: the repositories of the code [2].
- What it sends: at a command's start, one line with the home, the repository, its copy and its base [3].
- Rules:
  - With one folder for both, the setting is left out [2] and nothing changes but how an issue is named [4].
  - The product model names a repository as it is named here [5] (A49).
  - Requests open where their repository's platform says; the tracker setting says only where issues are (A50).
  - With no base branch given, the repository's host is asked which branch work starts from [7].
  - An address holds no name and password, and no token: git's own sign-in does that [8].
- Acceptance criteria:
  - Given web-app set with its folder, when /fix-work runs in the home, then the branch and the commits are in web-app and the notes are in the home [1] [3]
  - Given no setting, when a command runs, then home and code are the same folder, as before [2] [4]
  - Given issues in Jira and web-app on GitLab, then its request opens on GitLab (A50)
  - Must never: a file of Garura is written into a repository of the code [6]
  - Must never: the product model names a folder or a host of the code [5]
- Example: /fix-work PAY-123 answers "Home: here. Code: web-app, in its own copy for PAY-123, from main."

## Sources
- [1] document: design-2026-12-24-code-apart.md:3-4
- [2] document: design-2026-12-24-code-apart.md:14-23
- [3] document: design-2026-12-24-code-apart.md:8
- [4] document: design-2026-12-24-code-apart.md:98
- [5] document: design-2026-12-24-code-apart.md:24-25
- [6] person: statement-2026-12-24-code-apart.md:12
- [7] document: statement-2026-12-25-what-the-reviews-settled.md:15
- [8] document: statement-2026-12-25-what-the-reviews-settled.md:12
