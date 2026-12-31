# Garura Glossary

What each word means in Garura, for the people and agents who work on it. A word that is not here
names something Garura no longer has; Garura's own decision records in `docs/adr/` say what replaced it.

## The parts

| Word | What it means | Where it lives |
|------|---------------|----------------|
| **Command** | One step of the work that a person types, such as `/build-work`. It is a hand-written skill of at most 150 lines that says when and in what order things happen, where the person is asked, and what gets written. There are 11 (ADR 073). | `core/components/commands/<name>/SKILL.md` |
| **Command intent** | The `reference/ice.md` beside each command: its Intent (goal, limits, fails if), its Context (who runs it, what it reads and writes) and its Expectation (scenarios, each `- Scenario: S<n> — ...`, each one checkable). A change to what a command guarantees is made here first. | `core/components/commands/<name>/reference/ice.md` |
| **Command check** | The shared script that confirms every scenario of a command's intent is named in a step of its `SKILL.md` and in a test. There is no compiler (ADR 074). | `core/components/commands/_shared/check_command.py` |
| **Skill** | A worker that holds the practice for one piece of work, such as writing failing tests or cutting tasks. A person never types it; a command or an agent uses it. It never asks the person anything. At most 250 lines. | `core/components/skills/<verb>-<object>/SKILL.md` |
| **Agent** | A persona that works in a fresh context because something must stay unseen by it. Each agent file has a **Never receives** list, and the command passes it nothing on that list. An agent never starts another agent. At most 120 lines. | `core/components/agents/<domain>-<role>.md` |
| **Wake** | Calling an agent again in the same conversation for its next brief, instead of starting a new one. Its front matter says when: `always`, `never`, or `at <tokens>`. Only an agent in the middle of its job is woken; a finished job gets a new agent. | `wake:` in `core/components/agents/<domain>-<role>.md` |
| **Handoff** | `handoff.md`, what an agent writes to itself when it stops in the middle of its job: what it did, what it knows that no file holds, what it was about to do, which files matter. A new agent of its role goes on from it. | `.garura/project/issues/<n>/context/<command>/<role>/handoff.md` |
| **Script** | Mechanical work a machine does the same way every time: a check, an index, a count, a git or tracker call. Each script has a test. | `scripts/` beside a command or skill |
| **Admin tool** | `install-garura` and `uninstall-garura`, which put Garura into a project and take it out. They are not commands and are never installed. | `core/components/plays/` |
| **Shared files** | Code and text several commands use: the tracker client, the task-file reader, the floor guard, the command check and the rule for asking a person. Installed beside the skills. | `core/components/commands/_shared/`, `core/components/skills/_shared/` |
| **Tracker client** | The one script every command uses to read and write issues and pull requests, where `tracker.platform` says: files in the project (`local`, the default), GitHub or GitLab. | `commands/_shared/tracker.py` |
| **tracker.platform** | The setting that says where issues and pull requests are kept: `local`, `github` or `gitlab`; `local` when nothing is set. | `.garura/core/config.yaml` |
| **tracker.issues** | The setting for a team that keeps its issues in another place than its pull requests: `jira`. `ado` and `linear` are not built yet. An issue is then known by its key, such as PAY-123. | `.garura/core/config.yaml` |

## Steps of doneness

The steps a piece of work passes through, each finished by one command: requirement scoped
(`specify-product`), UX designed (`design-ux`), technical design with the quality bar and ADRs
(`design-tech`), stories ready (`shape-work`), developed and unit-tested (`build-work`), reviewed
(`merge-work`, or `review-work` alone), merged (`merge-work`), validated (`validate-work`), knowledge updated and UAT
recorded (`learn-work`). `fix-work` and `view-work` run at any time. Deploy and release have no
command yet.

## Context

| Word | What it means |
|------|---------------|
| **Context** | What an agent decides from: Garura's engineering practice and standards, the project's own knowledge, and the issue's working notes. Called "memory" before ADR 076. |
| **Context tool** | The one way context is found, gathered for a run, updated and cited. Only the context-gatherer agent and the commands' scripts call it. Its guide is installed as `.claude/rules/garura-context.md`. Source: `core/tools/context/`. |
| **Practice pages** | The pages of context one run reads: the must pages of its command, which a script copies when the run starts, and the ones the gatherer adds. The copies are in `.garura/project/issues/<n>/context/<command>/pages/`, and `gather.json` beside them says where each came from and who it is for. |
| **Context gatherer** | The agent `context-gatherer`. Each command that reads practice pages starts it once. It chooses, from the command's list, the pages this work needs, and has them copied. |
| **Short-term context** | The current issue's own folder, `.garura/project/issues/<n>/`. It holds the practice pages gathered for its runs too. A lookup reads only the issue being worked. Every context write goes here. |
| **Project context** | The project's own context, in `.garura/core/context/` and the folder of the product the work is on. A project starts with none. |
| **Phoenix context** | The global context, one copy per machine, downloaded by the tool the first time a command needs it. |
| **Lookup order** | Short-term, then project, then Phoenix context; the first tier that answers wins, and the answer names it. |
| **Context update** | A drafted answer to something no tier answers. It waits in the issue's short-term context until a person approves it. Moving it up a tier is a promotion a person makes on purpose. |
| **Shelf** | A folder of knowledge files on one subject, such as `knowledge/review/`. |
| **Practice file** | A knowledge or standards file that holds engineering practice in Garura's own words, with no frontmatter. At least one command, skill or agent must ask for it (ADR 077). |

## The product model

What `specify-product` writes under `<product>` (`.garura/product/product/<name>/`), in the IDSD v4 shape (ADR 075). It says what the
product must do and for whom, never how to build it. One repository may hold several products, each in a folder of its own named
after it; the product the work is on is the one named first after a command, else the one the issue keeps, else the only one.

| Word | What it means |
|------|---------------|
| **Product model** | The files under `<product>`: the README, the sources, one page per business intent, domain, capability and feature, `DATA.md`, `ASSUMPTIONS.md`, `QUESTIONS.md` and `_index.yaml`. |
| **README** | The model's front page: the intents, the tree, the people, the rules for the whole product, the decisions, "Not asked for, may be needed", and the open questions. |
| **Source** | What the person gave, kept byte for byte with its issue, in `context/sources/` (an older model also has a `sources/` folder of its own). Every rule cites a line of a source. |
| **Business intent** | What a person wants from the product: its outcome, why, who asks for it (a persona), a measurable proof it is met, what must not happen, its stage, and the source lines it came from. |
| **Domain** | The field the product works in, one page each. |
| **Capability** | A group of things a person can do, one page each, with its **Actions table**. |
| **Actions table** | On each capability page: each action, who does it, what they give, what they get back, and when it is refused with the exact message. It is the product's interface in plain words. |
| **Feature** | One thing a person does inside a capability, one page each. The page holds its own Intent, Context and Expectation; there is no separate ICE page. |
| **Feature page: Intent** | One sentence: what the feature achieves for the person, and the limit it keeps. |
| **Feature page: Context** | Who acts and how they prove who they are, what the feature depends on, what to read first, and what is out of scope. |
| **Feature page: Expectation** | The input allowed, each refusal and its message, what the product keeps, what it sends, the rules, at most five acceptance criteria, at least two "Must never" lines, and one example. |
| **Acceptance criterion** | A Given / When / Then line on a feature page for what must work. |
| **"Must never" line** | A line on a feature page for what must not happen. |
| **Criterion id** | The name of one such line: `<feature-id>/criterion-<n>` or `<feature-id>/never-<n>`, numbered by order on the page. Tests, the hidden eval and verdicts all use it. |
| **DATA.md** | Each thing the product keeps, its facts, its states and who changes them. |
| **Stage** | Where a part stands: `proposed`, `confirmed` (only after the person's explicit yes), `superseded` or `dropped`. |
| **Trace or ask** | Every rule, number and limit of the product model cites the source line that says it. What no source says is a question to the person; a new assumption is refused. A tag such as `(A7)` marks an assumption from before, which stays until a change reaches it. |
| **Supersede** | When the person states a decision, each part it replaces shrinks to a stub of at most five lines naming what replaced it and why, and every page still stating the old rule is rewritten. |
| **`_index.yaml`** | Every part of the model, its parent, the intents it serves and its stage. |

## The work

| Word | What it means |
|------|---------------|
| **Places** | Where Garura keeps its work, all under `.garura/`, read from the `places` block of `.garura/core/config.yaml` by `_shared/places.py`. Texts name them by their words: `<product>` (the product model), `<ux>` (screens and the design system) and `<arch>` (the design, the quality bar and the decision records in `<arch>/adr/`) under `.garura/product/`; and inside an issue's folder `.garura/project/issues/<n>/`: `<specs>` (plan and task list), `<evidence>` (run records and proofs, and the hidden eval in `<evidence>/eval/`), `<checkpoint>` (the status of each command and stop), `<context>` (briefs, hand-ins, what was gathered) and `<review>` (review comments and verdicts). A command never changes the project's `CLAUDE.md`: what it adds goes into `.garura/CLAUDE.md`. |
| **Issue** | The one tracker issue for a change. `shape-work` finds it or creates it with a short body. |
| **Branch** | One per issue: `feature/<n>-<slug>`, or `fix/<n>-<slug>` for a defect. |
| **Task plan** | `<specs>/plan.md` (`.garura/project/issues/<n>/specs/plan.md`): one block per task (what it delivers, the criteria it covers, its check, what it needs, its size and risk) and per checkpoint. |
| **Task list** | `<specs>/todo.md`: one checklist line per task and checkpoint, ticked by the command that finishes it. |
| **Checkpoint** | A point every two or three tasks where the full check runs before work goes on. |
| **Technical design** | `<arch>/DESIGN.md` (`.garura/product/arch/<name>/DESIGN.md`), written by `design-tech`: the stack, the structure, the storage, one interface per action, the error codes, the tests and the risks. |
| **UX design** | `<ux>` (`.garura/product/ux/<name>/`), written by `design-ux`: the source of each flow and the page a script draws from it, `index.html`, a design-system page and the open questions; or `SCREENS.md`, every screen listed and drawn in text. |
| **Wires, wireframes, designed pages** | The three ways a person sees the screens before they say yes, by `screen-flows`: drawn in text (light), grey pages to click through in a browser (standard), or the same pages with the design system (deep). |
| **Quality bar** | `<arch>/CONSTRAINTS.md`: the floor, the enforced checks (each with its tool and command), what is measured but not yet enforced, and the exceptions with an owner and an expiry. |
| **Floor guard** | A script that stops a change that weakens the quality bar by any of five moves: skipping or deleting a test, adding a suppression comment, leaving a stub, lowering a threshold, or adding an exception. |
| **Hidden eval** | A check of each planned feature, one file per feature with a scenario for each criterion and "Must never" line, written by `shape-work` into `<evidence>/eval/` (`.garura/project/issues/<n>/evidence/eval/`). No builder, test writer or reviewer ever reads it. `validate-work` runs it by script with no agent and no score. At light there is none, also for risky work; `checks.hidden-tests` turns it on. |
| **Step library** | The fixed sentences an eval step may use for one kind of product, so a script can run each step exactly. A step outside it fails. |
| **Fresh-eyes review** | A review by an agent that sees only the work, what it must meet and fixed questions, never the author's reasoning. `checks.fresh-review` says how many rounds (once at standard, twice at deep, none at light), or that it reads only what is risky. |
| **Doubt check** | Before the code of risky work, a fresh-eyes reviewer gets the approach, in three to five sentences, and the contract it must meet, and looks for what is wrong with it. The person then says yes once, knowing what it found. `checks.doubt-check` says how often: once at standard, twice at deep, each time a new reviewer, and not at light. |
| **Rollback plan** | What `merge-work` shows before the yes and keeps after the merge, in `.garura/project/issues/<n>/evidence/rollback.md` and on the pull request: the signs that say to take the change back, the exact command with the merge commit, what a revert does not undo, and how long it takes when the repository says so. It covers the code, not a release. |
| **Verdict** | The result `review-work` or `validate-work` posts once on the pull request or issue, decided by a written rule, not a judgment of mood. |
| **Executor panel** | The side panel `/view-executor` opens in the session that does the work: the issue as six phases (Product, Spec, Design, Code, Validate, Run) and their tasks, each in a state that rests on proof. |
| **Orchestrator panel** | The side panel `/view-orchestrator` opens in the session that runs the project's work: Now, Next, Done lately, Reported lately, Drift and Later. That session only orchestrates: on the person's word it starts a session for each group of issues, and it tests, reviews and merges nothing. |
| **Executor** | The session that does one piece of work to its end: design, build, tests, reviews, fixes, pull request, merge, what follows it, and closing the issues. |
| **Reviewer** | An executor of its own kind: an agent an executor starts in a fresh context to review work it did not make. The roles are `code-reviewer`, `security-auditor`, `coverage-reviewer` and `fresh-eyes-reviewer`. It never sees how the work was made, and the panels show it while it runs. |
| **Drift** | Landed work the product model does not say yet: a part it names that the model lacks, or a page it made untrue that nobody changed since. |
| **UAT sign-off** | The product owner's acceptance, recorded on the issue by `learn-work` only on an explicit yes, with who, when, what they checked and the QA verdict it rests on. |
| **Lesson** | A rule drawn from what was built by `learn-work`: "When X, do Y, because Z", citing the evidence it rests on. The person who approves it reads three things: the learning, why it is this kind, and why the project should learn it. The context tool says whether it is worth learning. |
| **Shelf** | One of the five folders a lesson goes to in the project's context: `standards` (what an industry or a domain agrees to do in the same way, and the project follows), `design` (how this project is put together, and why), `domain-knowledge` (what the words and rules of the business mean here), `work-intelligence` (practices: what a developer can do, which changes with the people and the work on the project, seen on two issues or more) and `templates` (the shape something comes back in). |

## People and settings

| Word | What it means |
|------|---------------|
| **Human stop** | A point where a command waits for the person. Each has an `on`/`off` key under `human:` in `.garura/core/config.yaml`; with it off, the command says that the stop was skipped and goes on. |
| **Depth** | `light`, `standard` or `deep`: the preset that gives every setting left on `auto` its value. |
| **Setting** | One choice in the config about how much a run does: `evidence`, a `checks.*` line or `screen-flows`. What a person set wins over the depth. |
| **Risky part** | A feature or a task that touches sign-in, permissions, secrets, money, deletion, or health or identity records. At light it gets the standard values, alone, of every setting that is not about the whole run (`evidence`, `checks.fresh-review`, `checks.hidden-tests`, `checks.doubt-check` and `checks.quality-guard` are). |
| **Quality guard** | The setting `checks.quality-guard`: whether the floor guard runs. With it off, what nobody looked at stays owed. |
| **Explicit yes** | A reply that says yes. "Sounds good", "whatever you think" and silence are not one. |
| **Ask once** | A command gathers every question it cannot answer and asks them together, each with a proposed answer and what it rests on. `specify-product`'s interview mode, for thin input, is the one exception. |
| **Models** | Which model does which job, under `models:` in the config: one for each step of each role that thinks (`<role>-<step>`, such as `tech-lead-ask`, `product-manager-design` or `defect-analyst-design`, opus by default), test writer, builder and reviewer. A command itself runs on the model its own file names. The test writer and the builder never run on the same model. |

## A run

| Word | What it means |
|------|---------------|
| **Evidence** | The setting that says what a run writes down about itself: `off`, `summary` or `full`. |
| **Status** | Where a run of a command stands, in `.garura/project/issues/<n>/checkpoint/<command>.json`. Local and never committed. |
| **Run record** | One file per run, `.garura/project/issues/<n>/evidence/<command>-<time>.md`, committed. At `full`: what the run read, what it did, what it decided and what it left open. At `summary`: a short one, in the words of the command. At `off` there is none. |
| **Approval** | What a person said yes to at a stop, with who, when and their words, in `.garura/project/issues/<n>/evidence/approvals.md`. Kept at every value of `evidence`. |
| **Decision trace** | What a decision rested on: a source line, the tag of an old assumption, or a line of a practice page, which the run check records with the tool's `cite` at `evidence: full`. |
| **`_unfiled`** | The issue folder a run uses before `shape-work` has filed the issue. `/learn-work #<n> --unfiled` learns from it under the issue the person names. |
| **By-hand note** | What work on an issue leaves when no command ran it: each decision, correction and open point, in `<evidence>/by-hand-<time>.md`, written by `keep_note.py`. |
