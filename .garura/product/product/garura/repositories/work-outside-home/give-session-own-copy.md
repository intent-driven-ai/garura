# Feature: Give each session its own copy of the code

Recommended: R87, from the person

Serves: bi-49   ·   Stage: confirmed - 2026-12-28

## Intent
Each session that works on an issue in a repository, an executor, has its own copy of that code, set up only with a yes, cleared once its work landed, and judged only by its own changes, so no session touches or answers for another's work [1] [2] [3] [4] [5].

## Context
- Who: a developer, who starts an executor in the home (A10) [6]; the product, when a developer's /merge-work ends [2] and when it checks a developer's run [7]. The one who builds Garura proposes the yes to a set-up command and the clearing of a copy; the product owner did not ask for them [8] [9].
- Depends on: A10, A39, A41, A46, A47, A48, A49, A53, A54, A55, A57, A59, A62, A71, Q46, Q51.
- Read first: bi-49; the capability's rules; Say once where the team's code is.
- Out of scope: starting executors unasked [6]; setting the set-up command (fn-say-where-code-is); one issue in several repositories (C27); the branch on the host (fn-merge-and-clean-up); whether the changes are good (/review-work).

## Expectation
- What the person sees and enters:
  - To start: an issue, and a repository when needed (--code api) [6]; the start line names copy and base [2].
  - Before the first copy of a repository is made: the exact set-up line and the repository's name; they answer yes or no [3].
  - After a landing: which build folders went with the copy [4], or why it is kept [10].
  - At a check: only the files of a change that is not the work's [11].
- When it is refused:
  - Start an executor > not set
  - Start an executor > its repository removed
  - Start an executor > the copy is on another branch
  - Start an executor > another's branch
  - Start an executor > its branch is gone
  - Allow a set-up command > no yes
  - Start an executor > the set-up failed
  - Clear a copy > unsaved or unpushed work
  - Clear a copy > files nobody can make again
  - Clear a copy > the issue is not closed
  - Check an executor's changes > changes this work did not make
  - Commit to the team's code > it holds Garura's files
- What the product keeps:
  - The copy, until its work landed [2]; the issue's part in one repository [6].
  - The yes to a set-up command, for that repository and that line, on this machine only [3]; whether the set-up ended well (A53).
  - A run's uncommitted changes (DATA.md, The session of an executor) [12].
- What it sends: a line for each change in the home its agents did not make, also by hand: named, not blamed [7].
- Rules:

  **A copy for each executor**
  - An issue whose repository is no longer set stops, before any choice (A59).
  - The repository is the one typed, else the session's, else the issue's only one, else the product's when its model lists one, else the only one set, else asked once [6] (A49).
  - The cause of a defect names one repository [6] (A48); a fix in two: fn-finish-issue-in-every-repository.
  - The branch is cut when the first work in that repository begins, from the newest base, not when the plan is made [13].
  - A lost branch with unlanded work stops the run [14] [15]; after a landing a new one starts from the newest base, and the run says so [15] [16].

  **The yes to a set-up command (A54)**
  - Nothing is made before the yes [3], and no setting turns it off [8].
  - A changed line is asked again [3]; an unchanged one is not, on that machine (A54).
  - The command runs once in each new copy [17], and in the folder where landed work is checked, after the same yes [18]. One that failed runs again at the next start (A53).
  - A failure names the program and its last line, never the whole command, which may hold a password [19].

  **Clearing the copy of landed work (A71)**
  - The copy goes also while another repository of the issue waits (A71, Q51).
  - The last repository's copy stays while the issue could not be closed [20]; the next /merge-work clears it (A62).
  - It is kept when it holds a file git does not know that neither the set-up nor a build tool made, or a changed secret file of the set-up [4] [10].
  - What a build tool made, such as node_modules or dist, goes with the copy, and its folders are named [4] [10].

  **Judged by its own changes (R88)**
  - In the code, a check reads only the executor's own copy [7].
  - In the home, a run answers for its own records in the issue's folder and what its agents wrote [7] (A46).
  - What one issue's executors share, such as the plan, is only added to or ticked, one writer at a time (A46).
  - A run commits only its own records, on the home's current branch; a home with no git keeps files (A47).
  - One run at a time changes a product's model [7] (Q46).
  - With the code apart, the install lets background sessions write in the home: one line in the coding tool's settings, said, not asked. It is the one exception to the rule of fn-install-garura that the team's coding tool settings change only on the person's yes, which is R39, approved and not built yet [7] (A41).
- Acceptance criteria:

  **A copy for each executor**
  - Given PAY-123 in web-app and PAY-130 in api, then each has its own copy and branch [2]
  - Given an approved plan, when api's first task begins, then its branch is cut then, from the newest base [13]
  - Given two repositories and nothing that says which, then the person is asked once [6]
  - Given a lost branch with unlanded work, then its executor stops and makes no new one [14]
  - Given PAY-123's landed copy is gone, then more work starts in a new one, from the newest base [16]
  - Must never: two executors share a copy [2]
  - Must never: a branch this work did not make is used [14]

  **The yes to a set-up command (A54)**
  - Given web-app sets a command nobody allowed on this machine, when an executor starts, then the line and the name web-app are shown, and nothing is made [3]
  - Given a yes on this machine, when web-app's next copy is made, then the command runs in it and nobody is asked [3] [17]
  - Given a line changed after the yes, when an executor starts, then it is asked again [3]
  - Given a set-up that failed, when the executor starts again, then it runs again (A53)
  - Must never: a yes given on one machine counts on another [3]
  - Must never: the message of a failure shows the whole command, or a password from its last line [19]

  **Clearing the copy of landed work (A71)**
  - Given a landed copy with nothing unsaved, when /merge-work ends, then it is gone, and its branch with it [20]
  - Given a landed copy with a build's folder, when it is cleared, then both are gone and the folder is named [4]
  - Given a landed copy with a password file somebody put there, when cleared, then it is kept and the file named [4]
  - Given the last landing left the issue open, when /merge-work ends, then the copy stays and the person reads why [20]
  - Given an issue in web-app and api, when web-app alone landed, then its copy goes at once (A71, Q51)
  - Must never: a copy with unsaved or unpushed work is removed [2]
  - Must never: a file that neither git, the set-up nor a build tool can give back is removed [10]

  **Judged by its own changes (R88)**
  - Given two executors, of one issue or two, when one is checked, then its result leaves out the other's changes and records [5] (A46)
  - Given another run or a person wrote in the home, when this run is checked, then it passes, naming that change [7]
  - Given a file in the copy this work did not change, when checked, then the run stops and names it [11]
  - Must never: a run fails for another executor's change [5] [7]
  - Must never: a Garura file is in the team's code history [21]
- Example: web-app sets "npm ci". Mia's first fix there, PAY-123, shows that line; she says yes, and her next fixes in web-app start with no question. PAY-130 works in api at the same time and writes notes in the home; PAY-123's check names them and passes. When PAY-123 lands, its copy goes, and the folder "dist" with it. PAY-130's copy holds a local database, so it stays.

## Sources
- [1] person: statement-2026-12-28-features-19-to-26.md:11
- [2] document: design-2026-12-24-code-apart.md:7-12
- [3] document: statement-2026-12-25-what-the-reviews-settled.md:6-7
- [4] document: statement-2026-12-25-what-the-reviews-settled.md:10-11
- [5] document: design-2026-12-24-code-apart.md:9
- [6] document: design-2026-12-24-code-apart.md:31-48
- [7] document: design-2026-12-24-code-apart.md:74-77
- [8] document: clarifications-2026-12-25.md:20-22
- [9] document: clarifications-2026-12-25.md:20-21
- [10] document: clarifications-2026-12-25.md:23-25
- [11] document: design-2026-12-24-code-apart.md:71
- [12] document: design-2026-12-24-code-apart.md:36
- [13] person: statement-2026-12-25.md:9
- [14] document: statement-2026-12-25-what-the-reviews-settled.md:13-14
- [15] document: clarifications-2026-12-25.md:5-6
- [16] person: statement-2026-12-25.md:11
- [17] document: design-2026-12-24-code-apart.md:22
- [18] person: statement-2026-12-25.md:13
- [19] document: statement-2026-12-25-what-the-reviews-settled.md:8-9
- [20] person: statement-2026-12-25.md:12
- [21] document: design-2026-12-24-code-apart.md:86-102
