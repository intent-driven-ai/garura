# Feature: Stop on a wrong code folder

Recommended: R86, from the person

Serves: bi-37   ·   Stage: confirmed - 2026-12-24

## Intent
When the folder of the code is not the one that was set, the run stops and says so, and nothing else is used in its place [1].

## Context
- Who: a developer, whose command stops; a team lead, who corrects the setting (A9, A10) [2].
- Depends on: A9, A10, A39.
- Read first: bi-37; the capability's rules; fn-say-where-code-is.
- Out of scope: changes in a copy that are not the work's (fn-judge-executor-by-own-changes).

## Expectation
- What the person sees and enters: one line that names the repository and the folder, and says what to do when the folder is missing [2].
- When it is refused:
  - Reach the code > not there
  - Reach the code > not a repository
  - Reach the code > another repository's clone
  - Reach the code > a repository or folder not set
  - Start an executor > the copy is on another branch
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - The folder is right when it is there, is a git repository, and is a clone of the address set [2].
  - A copy is right when it is on the branch of its issue [3].
  - Another folder than the one set is refused, also when a person or an agent gives it [4].
  - The check comes before any change to the code [1].
- Acceptance criteria:
  - Given web-app set to a folder that is not there, when a command starts, then it stops with that refusal [2]
  - Given a folder that is a clone of old-web, when web-app is asked for, then it stops and names both [2]
  - Given the copy for PAY-123 on main, when its executor goes on, then it stops and names both branches [3]
  - Must never: the home, or any other folder, is used in place of the one set [1] [4]
  - Must never: a run that stops here has changed a file, a branch or a request [1]
- Example: A developer moved the clone of web-app. /fix-work PAY-123 says it is not at ../web-app and where to correct that; she corrects it and types the command again.

## Sources
- [1] document: design-2026-12-24-code-apart.md:3-4
- [2] document: design-2026-12-24-code-apart.md:67-69
- [3] document: design-2026-12-24-code-apart.md:70
- [4] document: design-2026-12-24-code-apart.md:52
