# Changelog

## Unreleased

**Changed**
- In the panel of `/view-orchestrator`, Drift lists each finished issue on which nobody has run `/learn-work`, and a line goes by itself once it has run. Done lately lists the last 7 issues closed as done, and no pull requests. `/learn-work` marks every issue of a run as learned from, also when it covers several. Issues that were learned from before this release have no mark and show in Drift again: set a start date with `since:` under `drift:` in `.garura/core/config.yaml` to leave older ones out (#1256, #1303)
- `/learn-work` does one thing: it finds what the work can teach the project that the project's context does not say yet, and puts it in the right category. The tech lead reads the commits, then the issue's notes, then the project's context. A practice is learned from one issue, and what is written on a pull request is no source any more. You can name a range of issues: `--issues 12-15` (#1295)
- `/learn-work` says of each learning three things before you approve it: what the project does from now on, why it is a standard, a practice or another kind, and why the project should learn it. The code to follow is saved with the learning, and the page links it. A practice is kept with the work intelligence (#1248)
- `/learn-work` teaches the project's context only and leaves the product model alone. Each lesson shows the piece of code to follow. It learns from the code and its tests, the decision records, the design and the issue's notes, and it no longer offers what a decision record or a standard says already (#1271)
- /learn-work finds what the next builder must know, kind by kind, and not general rules (#1240)
- No limit of words on what a person approves or reads: a page holds everything in full, and a judged `/learn-work` run goes on to its page (#1247)
- Before anything is built you read one analysis of the change, and say yes to it. For a fix it is short: what is wrong and why, which commit and issue it came from, what will change, and the tests. No setting skips it, and `human.fix-work` is no longer read. At the last page of `/specify-product` it has seven parts (#1249)
- `/specify-product` changes only what you asked for and shows one short page: what is asked and why, and what each business intent, capability and feature said and says now. A bug changes nothing in the product model, and `/fix-work` starts from the lines it breaks (#1277)
- The last page of `/specify-product` says why a change is needed and where that reason stands, and shows every changed line in the tree of the product model. What a line said before, and what is gone, is red. The product manager guesses nothing: what no source says is a question to you (#1282)
- One yes to that page also confirms its features, and you can refuse one in the same reply, with your reason (#1283)

**Fixed**
- One lesson that the project knows already no longer stops a whole `/learn-work` run. When nobody can judge a lesson, the page names it and the others are learned (#1246)
- `/fix-work` no longer refuses an analysis because the name of a script stands inside the name of its test (#1286)
- The last page of `/specify-product` shows the change you approve, and no other part of the product (#1262)
- A page of `/specify-product` that is shown again says in plain lines what is different, a line of a "Must not" list keeps its heading, and a correction no longer gets stuck (#1280)

## v3.1.0 — Garura becomes 11 commands (25 December 2026)

Tag: [`v3.1.0`](https://github.com/intent-driven-ai/garura/tree/v3.1.0).

**Garura becomes 11 commands (#1084).** The plays, the loops and the compiler that built them are gone; each command is a small hand-written skill, one for each step of the work.

**Added**
- The 11 commands: `/specify-product`, `/design-ux`, `/design-tech`, `/shape-work`, `/build-work`, `/fix-work`, `/review-work`, `/merge-work`, `/validate-work`, `/learn-work` and `/view-work`.
- `depth` (`light`, `standard`, `deep`) as a preset for nine settings: what a run writes down about itself, who reviews what, who writes the tests, what the hidden tests cover, the doubt check on risky work and more.
- Every merge has a rollback plan: the signs to watch, the steps, and what a revert does not undo.
- Issues and pull requests as local files, for a project with no GitHub or GitLab.

- You see the screens before you say yes to them: drawn in text at `light`, as wireframes to click through in a browser at `standard`, and as designed pages at `deep`. Open `design/ux/index.html` with a double-click (#1104).
- A team keeps its issues in Jira, while its code and its pull or merge requests stay on GitHub or GitLab. An issue is named by its key, such as `PAY-123`, and you see each write to Jira before it is sent (#1203).
- Garura can stand in a folder of its own, apart from the team's code: name each code repository once under `code:`, and every command works in the right one. Several sessions work at once, each in its own copy, and one issue can be built in several repositories (#1206, #1155).
- Two side panels in Claude Code: `/view-executor` shows each task of an issue in the session that does the work, and `/view-orchestrator` shows all of a project's sessions and makes that session run the work (#1199).

**Changed**
- An agent that saw none of the reasoning checks the product model, the screens, the design and the plan once at `standard` too; at `deep` it stays twice (#1104).
- At `deep` the approach to risky work is doubted twice, each time by a new reviewer, and you still say yes once. `checks.doubt-check` takes `off`, `once` and `twice`, and `screen-flows` takes `off`, `wires`, `wireframes` and `designed`; a config that says `on` keeps working (#1104).
- An executor does its work to its end: tests, reviews by fresh reviewers, the pull request, the merge and the install. The orchestrator only orchestrates (#1216).
- `/learn-work` needs no pull request: it learns from the commits of an issue and from its notes, and brings the project's context and product model up to date with what was built (#1194, #1198).
- A commit or a request names an issue only where its number means the same (#1207).
- `/merge-work` commits what is left over, has the change reviewed, and merges on one yes.
- The product model is a folder of plain pages, `product/`, with every rule traced to the line that asked for it.
- "Memory" is now called "context". One agent gathers the pages a run needs; the others read copies.
- Phoenix context's folder on a machine is now `~/.phoenix/core/context` and its repository `phoenix-context`; both said "memory". A machine or a project that has the old ones keeps working with nothing to do, and a re-install writes the new ones into the project's settings (#1103).

**Fixed**
- A risk you approved is not asked again while it has not changed (#1209).
- A run closes as done when an agent reads back a file it made itself (#1210).
- Work on an issue always leaves its notes, also when no command does it (#1196).
- The public installer no longer replaces a project's own `CLAUDE.md`; it writes `CLAUDE.md.new` beside it.
- A project that updates from v3.0.0 can start every command: the old `evidence:` block of its config becomes a comment, and the setting of today is added (#1100).
- The old plays and agents no longer stay beside the new commands after an update: they move, unchanged, to `.garura/before-11-commands/` (#938).

**Removed**
- Every play and loop of v3.0.0, and the skills, agents and tools only they used. v3.0.0 still installs with `--version v3.0.0`.

## v3.0.0 — Garura becomes the reference implementation of IDSD (7 October 2026)

Tag: [`v3.0.0`](https://github.com/intent-driven-ai/garura/releases/tag/v3.0.0). The first release from the `intent-driven-ai` organization.

**What it set out to do:** make Garura the working reference for Intent-Driven Software Development — not one tool that follows the method, but the place the method is defined, run, and checked. That meant three things: rebuild the command set around how a product actually gets made, let plays run on their own inside fixed walls, and write the doctrine down so it matches what ships.

**What it delivered:**

- **A new command set — 30 plays.** Garura was realigned around how a product gets made (#434):
  - Product: `/vision`, `/understand`, `/shape`, `/roadmap`
  - Design: `/ux`, `/agentic`, `/marketing`, `/arch`, `/quality`, `/run`, `/measure`
  - Build: `/grill`, `/implement`, `/validate`, `/launch`, `/deploy`, plus `/fix-bug` and `/refactor`
  - Change: `/start-change`, `/commit-change`, `/propose-change`, `/review-change`, `/merge-change`
  - Steering: `/next`, `/focus`, `/learn`
  - Building Garura itself: `/install-garura`, `/uninstall-garura`, `/play-creator`, `/play-editor`
- **Plays that run on their own, inside fixed walls (ADR 025).** Each play's steps and gates are fixed; inside each step the agent works toward a goal it can check. Every play now knows when it is done — a machine-checked stop condition (#464) — runs its quality checks for real (#462), and stamps which session ran it (#463). Approval gates can be switched off by config, except the two that cannot be undone: merging to `main` and deploying always wait for a person (#467).
- **The product model is edited directly.** Plays that write the product model change it on the feature branch; git is the draft and the pull request is the review (ADR 026, #498, #500).
- **A sturdier change chain.** Git and GitHub work runs in scripts, not agents (#484). Run records are committed and pushed by the play itself (#491, #493). `/review-change` was rebuilt to sort a change into kinds of work and judge each against committed sources, never against the change itself (#443), grounding several kinds at once (#496), with a severity scan that no longer mistakes prose for code (#454).
- **Better product work.** The UX lens carries user flows and names the object on each screen (#548). Personas and journeys became first-class (#550). A slice is drawn and shown to the product owner before approval (#552). `/next` reads the product model and finishes one slice before starting another (#533). New: `/focus`, the issue-side view of what to work on, and a rule that no play recommends anything it cannot back (#531).
- **Installing.** The one-line installer now installs the **latest release** by default, a named release with `--version v3.0.0`, or unreleased work with `--version main`; it records the installed version and shows *from → to* on upgrade (#568). `/install-garura` gained `--scope` for installing part of Garura (#478) and no longer copies the meta plays (#546). Codex CLI installs were fixed (#503, #504, #505). The repository moved to `intent-driven-ai/garura`, and every link moved with it (#584).
- **The doctrine, written to match what ships.**
  - *Intent* has its own document; IDD's eight principles, anti-patterns, decision checklist, and hypotheses each have theirs; IDSD is the dual-intent system; and a new reference-implementation document shows how Garura builds each part (#456).
  - ICE is the model of the work, and PCAM — Perception, Cognition, Action, Manifestation — is the design of the tool that drives it (ADR 027).
  - The lifecycle is five loops, each defined by the intent it must meet (ADR 028, #596).
  - Six work-item types for the tracker: Business Intent, Feature, Story, Bug, Chore, Spike (#585).
  - The architecture document and glossary describe the system as it runs (#571, #581).
  - Six new decision records: ADR 023 to ADR 028.
- **How work on Garura is tracked.** The work-tracking model is written into the repository, so every session inherits it (#516, #519), and a building session reviews its own work against guidelines it writes itself (#526).

**Known issues at the tag:**

- The play linter passes 26 of 30 plays. The four that fail are the plays used to build Garura itself — `install-garura`, `uninstall-garura`, `play-creator`, `play-editor` — which are not compiled from an intent source, so they have no fingerprint or standard close.
- ADR 028 is decided but not yet built: no loop runs its plays by itself yet (#594), `/grill` still needs a slice that `/measure` stamped *realized* (#595), and design still runs per slice.
- `/review-change` cannot close as completed: its done-check looks for a file the play never writes (#536).
- `/merge-change` records an empty merge commit id (#579), and stops with an error when a change has no review folder yet (#583).

Full notes: [GitHub release v3.0.0](https://github.com/intent-driven-ai/garura/releases/tag/v3.0.0) · [v2.0.0...v3.0.0](https://github.com/intent-driven-ai/garura/compare/v2.0.0...v3.0.0)

## v2.0.0 — IDSD maturity model v2 (31 May 2026)

Tag: [`v2.0.0`](https://github.com/intent-driven-ai/garura/releases/tag/v2.0.0) on commit `4917f2f8`. This is a snapshot of main taken just before the ProductOS command-model realignment (#434).

**What it set out to do:** make Intent-Driven Software Development the way Garura works, not just a document about it. Every play is compiled from an intent (Intent · Context · Expectation), builders are kept apart from the people and agents who judge their work, and the product-to-merge path runs end to end on one Garura identity.

**What it delivered:**
- **28 intent-driven plays** covering product and discovery (`specify`, `define`, `design`, `decode`, `codify`, `enrich`, `grill-me`), architecture (`arch`), building (`prepare`, `implement`, `validate`, `enhance`, `fix-it`, `refactor`) and shipping (`commit-code`, `create-pr`, `review-pr`, `merge-pr`, `ship`).
- **IDSD guardrails:** the ICE model across the plays, implementers and testers split into separate agents, a context-isolated judge with evals generated from intent constraints, and one standard close report for every play.
- **Memory:** long-term memory organised as standards, formats and knowledge, with a layered resolution protocol and a brownfield bootstrap.
- **Tooling:** a component linter, GitLab support and a curl-based installer.
- **Identity:** the Meridian name retired, with plays using bare names.

**Known issues at the tag:** the component linter reports 66 errors, mostly missing sections or frontmatter fields. A few are broken references: `implement` names a `test-writer` agent that isn't shipped, and `distill` names a skill that was renamed.

Full notes: [GitHub release v2.0.0](https://github.com/intent-driven-ai/garura/releases/tag/v2.0.0) · [v0.9.0...v2.0.0](https://github.com/intent-driven-ai/garura/compare/v0.9.0...v2.0.0)
