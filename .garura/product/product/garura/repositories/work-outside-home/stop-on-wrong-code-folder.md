# Feature: Stop on a wrong code folder

Recommended: R86, from the person

Serves: bi-37   ·   Stage: proposed

## Intent
When the folder of the code is not the one set, the run stops and says so, and uses no other [1].

## Context
- Who: a developer, whose command stops; a team lead, who corrects the setting (A9, A10) [2].
- Depends on: A9, A10, A39, A58, A59.
- Read first: bi-37; the capability's rules; fn-say-where-code-is.
- Out of scope: fn-judge-executor-by-own-changes.

## Expectation
- What the person sees and enters: one line that names the repository, the folder and what to do [2].
- When it is refused:
  - Reach the code > not there
  - Reach the code > not a repository
  - Reach the code > another repository's clone
  - Reach the code > not set
  - Reach the code > typed where the code is
  - Start an executor > the copy is on another branch
  - Start an executor > its repository removed
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - The folder is right when it is there, is a git repository, and is a clone of the address set [2].
  - A copy is right when it is on the branch of its issue [3].
  - Another folder than the one set is refused, whoever gives it [4].
- Acceptance criteria:
  - Given web-app set to a folder that is not there, when a command starts, then it stops with that refusal [2]
  - Given a folder that is a clone of old-web, when web-app is asked for, then it stops and names both [2]
  - Given the copy for PAY-123 on main, when its executor goes on, then it stops and names both branches [3]
  - Given a command typed in a copy or in the team's own folder, then it stops and says from which folder to run it [5]
  - Given PAY-123 works in web-app and only api is set now, when it goes on, then it stops, and api is not taken [6]
  - Must never: the home, or any other folder, is used in place of the one set [1] [4]
  - Must never: a run that stops here has changed a file, a branch or a request [1]
- Example: A developer moved the clone of web-app. /fix-work PAY-123 says so, and where to correct it.

## Sources
- [1] document: design-2026-12-24-code-apart.md:3-4
- [2] document: design-2026-12-24-code-apart.md:67-69
- [3] document: design-2026-12-24-code-apart.md:70
- [4] document: design-2026-12-24-code-apart.md:52
- [5] document: statement-2026-12-25-what-the-reviews-settled.md:16
- [6] document: statement-2026-12-25-what-the-reviews-settled.md:17
