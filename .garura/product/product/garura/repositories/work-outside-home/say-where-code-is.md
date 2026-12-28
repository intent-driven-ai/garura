# Feature: Say once where the team's code is

Recommended: R85, from the person

Serves: bi-49   ·   Stage: confirmed - 2026-12-28

## Intent
A team lead says once where each repository of the team's code is; from then on every command works there, stops when the folder is not the one set, names an issue only where its id means something, and finds an issue's commits again, while Garura's files stay in the home [1] [2] [3].

## Context
- Who: a team lead, who edits the project's settings of Garura in the home, with no sign-in (A9) [4]; a developer, whose command stops or finds the commits (A10) [5] [3]; a product owner, a designer or a tech lead, who types /specify-product, /design-ux or /design-tech in the home [6]; the product, for every command that writes to the code [3].
- Depends on: A9, A10, A39, A43, A44, A45, A49, A50, A52, A56, A58, A59, A60, Q43.
- Read first: bi-49; the capability's rules; fn-choose-where-work-is-kept; fn-give-session-own-copy.
- Out of scope: a copy for the work, which only building and fixing make (fn-give-session-own-copy); whose changes a run answers for (fn-give-session-own-copy); what is learned from the commits (C10); every request of an issue in one repository (fn-merge-checked-pull-request).

## Expectation
- What the person sees and enters:
  - In the settings, for each repository: a name, its folder as seen from the home, its address, and where its requests open, GitHub, GitLab or on this machine. Two may be left out: the base branch, and what to run once in each new copy [4].
  - When a folder is wrong, one line that names the repository, the folder and what to do [5].
  - With a command, an issue's number or key; the home already knows its commits [3]. The id stands, or not, in the branch, the commits and the request [3].
  - While designing, nothing more than without repositories.
- When it is refused:
  - Say where the code is > a login in the address
  - Start an executor > no base known
  - Reach the code > not there
  - Reach the code > not a repository
  - Reach the code > another repository's clone
  - Reach the code > not set
  - Reach the code > typed where the code is
  - Start an executor > the copy is on another branch
  - Start an executor > its repository removed
- What the product keeps:
  - The repositories of the code [4].
  - For each repository of the issue: its branch, base, start, commits, request and landing (DATA.md, An issue's part in one repository) [7].
  - The model, the screens and the design, in the home [8].
- What it sends:
  - At a command's start, one line with the home, the repository, its copy and its base [9].
  - To the code, the issue's key, its number, or no id [3].
- Rules:

  **Where each repository is**
  - With one folder for both, the setting is left out [4] and nothing changes but how an issue is named [10].
  - The product model names a repository as it is named here [11] (A49).
  - Requests open where their repository's platform says; the tracker setting says only where issues are (A50).
  - With no base branch given, the repository's host is asked which branch work starts from [12].
  - An address holds no name and password, and no token: git's own sign-in does that [13].

  **A wrong folder (R86)**
  - The folder is right when it is there, is a git repository, and is a clone of the address set [5].
  - A copy is right when it is on the branch of its issue [14].
  - Another folder than the one set is refused, whoever gives it [15].

  **An issue is named only where its id means something (R89)**
  - Issues in Jira: the key, such as PAY-123 [3] [16].
  - An issue on GitHub or GitLab, in the same repository as the code: its number [3].
  - Otherwise no id; with home and code apart, the branch then has none either [3].
  - In one folder the branch keeps the number, because Garura finds the issue by it (A43, Q43).
  - This one rule decides for commits, titles, texts of requests and comments [3]; "#<n>" on another page means the id it gives (A44).
  - A project with local issues and a git host stops writing #1 there [3]. With no git host the number stays: it points at nothing else (A43, Q43).

  **An issue's commits (R90)**
  - What the home keeps is committed there, and names no folder of anyone's machine [7].
  - /learn-work, /view-work and /merge-work read the commits and the request from the home [3], never by a branch's number (A45).
  - /view-work shows, for each repository the issue needs, the branch, the request and whether it landed [17].
  - An issue is done when every repository it needs has landed; a commit after a landing opens that repository again [18] [19]. When it closes: fn-finish-issue-in-every-repository.

  **Reading the code while designing**
  - Each repository that is set is read in the folder where the team keeps it, as it stands there [6].
  - Nothing there is changed: no file and no branch [6].
- Acceptance criteria:

  **Where each repository is**
  - Given web-app set with its folder, when /fix-work runs in the home, then the branch and the commits are in web-app and the notes are in the home [2] [9]
  - Given no setting, when a command runs, then home and code are the same folder, as before [4] [10]
  - Given issues in Jira and web-app on GitLab, then its request opens on GitLab (A50)
  - Must never: a file of Garura is written into a repository of the code [8]
  - Must never: the product model names a folder or a host of the code [11]

  **A wrong folder (R86)**
  - Given web-app set to a folder that is not there, when a command starts, then it stops with that refusal [5]
  - Given a folder that is a clone of old-web, when web-app is asked for, then it stops and names both [5]
  - Given the copy for PAY-123 on main, when its executor goes on, then it stops and names both branches [14]
  - Given a command typed in a copy or in the team's own folder, then it stops and says from which folder to run it [20]
  - Given PAY-123 works in web-app and only api is set now, when it goes on, then it stops, and api is not taken [21]
  - Must never: the home, or any other folder, is used in place of the one set [2] [15]
  - Must never: a run that stops here has changed a file, a branch or a request [2]

  **An issue is named only where its id means something (R89)**
  - Given PAY-123 in Jira, when its fix is committed, then the branch is fix/PAY-123-<a few words> and the commit says "Issue: PAY-123" [16]
  - Given issue 42 on GitHub in the repository of the code, when its work is committed, then the commit names #42 [3]
  - Given one folder, issues kept as files and code on GitHub, when work is committed, then the commit has no number, and the branch keeps it [3] (A43)
  - Given home and code apart and an id that means nothing there, when a branch is cut, then it has no number [3]
  - Must never: a commit or a request on a host holds a number that is no issue, or another issue, of that repository [3]
  - Must never: a commit and its request follow different rules [3]

  **An issue's commits (R90)**
  - Given commits that name no issue, when /learn-work runs for the issue, then it reads exactly those commits [3]
  - Given an issue in web-app and api, when /view-work shows it, then the branch, the request and the landing of both show [17]
  - Given web-app landed and api not, when the issue is asked for, then it is not done, and still open [18] [19]
  - Given a commit in web-app after it landed, when the issue is asked for, then web-app is open again [19]
  - Must never: a commit the home does not keep for the issue is counted as its own [3]
  - Must never: a folder of a person's machine stands in what is committed [7]

  **Reading the code while designing**
  - Given web-app and api set, when /design-tech runs, then the technology each already uses is read from its own folder [6]
  - Given a folder that stands on a branch of the team, when a design command reads it, then it reads that branch as it stands [6]
  - Must never: a design command changes a file or a branch of the team's folder [6]
  - Must never: a page of the model, the screens or the design is written into the code [8]
- Example: A clinic keeps its issues in Jira and its code in web-app and api, beside the home. /fix-work PAY-123 answers "Home: here. Code: web-app, in its own copy for PAY-123, from main." When a developer has moved the clone of web-app, the same command says so, and where to correct it. For PAY-140, web-app landed on Monday and api on Wednesday: the issue is done on Wednesday, and /learn-work reads the commits of both. Another clinic keeps its issues on GitHub in the home's repository and its code in another: the commit names no issue, and the home knows which it was. When Priya types /design-tech, it reads web-app and api, and both folders are as she left them.

## Sources
- [1] person: statement-2026-12-28-features-19-to-26.md:11
- [2] document: design-2026-12-24-code-apart.md:3-4
- [3] document: design-2026-12-24-code-apart.md:80-83
- [4] document: design-2026-12-24-code-apart.md:14-23
- [5] document: design-2026-12-24-code-apart.md:67-69
- [6] person: statement-2026-12-25.md:16
- [7] document: design-2026-12-24-code-apart.md:35
- [8] person: statement-2026-12-24-code-apart.md:12
- [9] document: design-2026-12-24-code-apart.md:8
- [10] document: design-2026-12-24-code-apart.md:98
- [11] document: design-2026-12-24-code-apart.md:24-25
- [12] document: statement-2026-12-25-what-the-reviews-settled.md:15
- [13] document: statement-2026-12-25-what-the-reviews-settled.md:12
- [14] document: design-2026-12-24-code-apart.md:70
- [15] document: design-2026-12-24-code-apart.md:52
- [16] document: design-2026-12-24-code-apart.md:10
- [17] document: statement-2026-12-25-what-the-reviews-settled.md:22
- [18] person: statement-2026-12-24-code-apart.md:24-25
- [19] document: design-2026-12-24-code-apart.md:44
- [20] document: statement-2026-12-25-what-the-reviews-settled.md:16
- [21] document: statement-2026-12-25-what-the-reviews-settled.md:17
