# Feature: Allow a repository's set-up command

Recommended: R87, from a document

Serves: bi-37   ·   Stage: proposed

## Intent
A repository's set-up command runs on a developer's machine only after they saw it and said yes [1].

## Context
- Who: a developer, who starts an executor in the home (A10). The one who builds Garura proposes this yes; the product owner did not ask for it [4].
- Depends on: A10, A53, A54.
- Read first: the capability's rules; fn-say-where-code-is; fn-give-executor-own-copy.
- Out of scope: setting the command (fn-say-where-code-is).

## Expectation
- What the person sees and enters: before the first copy of a repository is made, the exact line and the repository's name; they answer yes or no [1].
- When it is refused:
  - Allow a set-up command > no yes
  - Start an executor > the set-up failed
- What the product keeps: the yes, for that repository and that line, on this machine only [1]; whether the set-up ended well (A53).
- What it sends: nothing.
- Rules:
  - Nothing is made before the yes [1], and no setting turns it off [4].
  - A changed line is asked again [1]; an unchanged one is not, on that machine (A54).
  - The command runs once in each new copy [2], and in the folder where landed work is checked, after the same yes [5]. One that failed runs again at the next start (A53).
  - A failure names the program and its last line, never the whole command, which may hold a password [3].
- Acceptance criteria:
  - Given web-app sets a command nobody allowed on this machine, when an executor starts, then the line and the name web-app are shown, and nothing is made [1]
  - Given a yes on this machine, when web-app's next copy is made, then the command runs in it and nobody is asked [1] [2]
  - Given a line changed after the yes, when an executor starts, then it is asked again [1]
  - Given a set-up that failed, when the executor starts again, then it runs again (A53)
  - Must never: a yes given on one machine counts on another [1]
  - Must never: the message of a failure shows the whole command, or a password from its last line [3]
- Example: web-app sets "npm ci". Mia's first fix there shows that line; she says yes, and her next fixes in web-app start with no question.

## Sources
- [1] document: statement-2026-12-25-what-the-reviews-settled.md:6-7
- [2] document: design-2026-12-24-code-apart.md:22
- [3] document: statement-2026-12-25-what-the-reviews-settled.md:8-9
- [4] document: clarifications-2026-12-25.md:20-22
- [5] person: statement-2026-12-25.md:13
