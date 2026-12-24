# Garura

Garura gives a coding agent 11 commands that take a piece of software from a written need to
merged, checked and accepted code. Each command finishes one step of the work, so a team always
knows what is done and what to type next.

The commands are small, hand-written skills with real engineering practice behind each one. What
sets Garura apart is the set of features below. Where one was measured against a reference set of
open-source coding commands on the same work, the result is given
([all the results](docs/evals/bakeoff/results-11-commands.md)).

## What makes Garura different

### Product Engineering

Garura keeps your requirements as a live product model. As the team builds, the Specifiers can see
that the work still meets the business need, and can tell stakeholders where the work and the
product stand. `/specify-product` turns a brief into business goals with a measurable proof, one page
for each feature, the data the product keeps, and every action with each way it can be refused
([IDSD](docs/philosophy/idsd.md)). Every rule and number names the line of the brief it came from,
or is marked as an assumption, and an assumption never changes a rule you stated.

- **Screen Prototypes.** You look at the screens before you approve a design: drawn in text at
  `light`, as wireframes you click through in a browser at `standard`, and as pages in your own
  design system at `deep`. Each screen names the feature it serves and shows its empty, loading and
  error states.

- **Learnable.** After work merges, `/learn-work` collects what happened by itself: the
  commits, the review and test verdicts, the fixes and what was left open. It drafts the lessons from
  that, each with the evidence behind it, and you approve the ones to keep.

*In a blind comparison two judges ranked the `standard` model first as a record of what was asked, and first to
build from.*

### Reward Hacking Resistant

Reward hacking is when an agent makes the work look done without doing the job. Garura is built so that
an agent cannot see the answers or approve its own work.

- **Sealed Evals.** Before any code exists, `/shape-work` writes a check for every acceptance criterion
  and every "must never" rule, and keeps it where no builder looks. `/validate-work` runs it as a
  script, with no agent and no score: it passes only when every scenario passes.
- **Separation of Duties.** Whoever checks the work did not make it. The agent that writes the code never
  sees the tests, and the agent that writes the tests never sees the code. A reviewer who never saw the
  reasoning checks each specification, design and plan before you do, and the approach to risky work,
  such as sign-in, payments, deletions and data migrations, before it is coded.

`standard` and `deep` do both; at `deep`, specifications, designs, plans and risky work are checked
twice, with a new reviewer each time. At `light` both are off: one
session writes the tests and the code, and the verdict says that the sealed evals are off and runs the
project's own tests.

*The code passed 38 of 38 hidden acceptance tests. On code with planted defects, the sealed evals named all 4
that changed behaviour, by rule, file and line.*

### Proof by Evidence

When a command finishes at `standard` or `deep`, a script checks that every step left its result, in
order, that each stop for a person was answered or turned off, and that every agent opened only what
it may see. If anything is missing, the run closes as incomplete and says what. One setting,
`evidence`, makes the record short, full or none; what a person approved is always kept.

- **Decision Traceability.** A decision names what it rests on: a line of the brief, a file in the project or
  a practice page.
- **Grounded Recommendations.** When nothing backs a recommendation, Garura says so and recommends
  nothing, instead of offering a default that hides the gap.

*It passed on ten of ten test runs, and caught a run whose agents looked in closed folders.*

### Token Economics

Garura spends tokens only where a model earns them.

- **Deterministic over Prose.** Whatever a script can do, a script does: checking the model and the plan, picking
  the next task, running the tests, deciding a verdict by rule, merging. That runs on CPUs, not GPUs,
  and scripts pass each other data, not prose. The model is left for judgment: writing, designing,
  finding causes.
- **Model Routing.** Each job goes to the model it needs. By default Opus designs, at each step of the tech lead's job, and writes the code,
  Sonnet writes the tests and the reviews, and Haiku picks the practice pages and does the routine git work. Every agent
  starts at the effort its own file names. You can change the main jobs in the config, and how hard the reviewers think follows the depth
  you set.
- **Adjustable Depth.** One setting, `light`, `standard` or `deep`, decides how much checking each command does,
  for the whole project or one run, and each check can be set on its own beside it. At `light`, work
  that touches sign-in, permissions, payments, deletion, secrets, or health and identity records gets
  the `standard` checks, that part alone, unless you set them otherwise. The hidden eval and the doubt
  check are for the whole run, and are off at `light`.
- **Clean Hand-offs.** Sub-agents keep each context clean and let work run side by side. An agent that stops in the middle of its
  job to get an answer writes a short handoff to itself, and is woken again or replaced by a new one as its own `wake:` setting
  says; a finished job always gets a new agent. Only JSON and files pass between steps: never the chat with the person, only
  what the person decided.

### Knowledge and Context Engineering

Every agent works from the engineering practice and the project knowledge its work needs, and no more.

- **Context Tool.** One tool finds the pages a piece of work needs, in the project's own context or
  in the shared context of every project, and copies them in. Agents never go looking through folders.
- **Bounded Working Context.** Each issue has its own short-term context (STM). The pages,
  decisions and lessons of that work stay there, so one piece of work never changes what another one
  reads.
- **Compounding Knowledge.** A lesson moves up one step at a time: this issue, then this project, then
  the shared context of every project. Only a person moves one up.

### Human in the Loop (HITL)

People make the decisions. Garura keeps each one quick to make, and keeps the work to it.

- **Managed Decisions.** Business decisions live in the product model and technical ones in ADRs. When
  you change your mind, the new decision replaces the old one on every page that stated it, so no page
  still tells a builder to build what you dropped. Each task names the business rules it covers, and
  the plan names the ADRs it rests on, so the work does not drift from what you decided.
- **Argus, the Artifact Review Tool.** At every stop a person reads one page of at most 600 words: what
  is being approved, what changed, the guesses that matter, and the open questions. Today the page is
  shown in the terminal. Argus, which is being designed
  ([#1085](https://github.com/intent-driven-ai/garura/issues/1085)), will show it as cards you answer on
  a phone or a laptop.
- **Configurable Approvals.** Each place a command waits for a person is a switch in the project's
  config, on or off. A command always says when it skipped one.

*Managed Decisions scored 5 of 5 after a change that reversed an earlier rule. From a brief to a ready task list a
person approves about 2,300 words; before, it was 49,000.*

### Composable Orchestration

The commands fit the tools your team already has, and the pace it works at.

- **Bring Your Own Tooling (BYOT).** Garura connects to the SDLC tools you already use. The same commands
  open the issues, branches, pull requests and reviews on GitHub or GitLab, keep the issues in Jira, or keep it all as plain files
  in the repository when there is no tracker. The quality bar runs your project's own test, build and
  lint tools.
- **Developer Agnostic.** The plan, the tasks, the decisions and the approvals are in the repository, not
  in one person's chat, so anyone on the team can pick up the work where it stopped. `/build-work`
  always starts at the next open task. At `standard` and `deep` the other commands remember the steps
  they finished; at `light` they do so when they stopped to wait for a person.

## The 11 commands

| Step of doneness | Command | What it does | What it writes |
|---|---|---|---|
| 1 Requirement scoped | `/specify-product` | Turns a brief, a document or plain words into the product model; interviews the person when the input is thin, and applies a change of mind everywhere it reaches | `.garura/product/product/<name>/` |
| 2 UX designed | `/design-ux` | Designs every flow and screen the features need, with each screen's empty, loading, error and success states and the accessibility floor, and shows them as wires, wireframes or designed pages | `design/ux/` |
| 3 Technical design | `/design-tech` | Chooses the stack with a source for each choice, maps the data to storage, gives every action an interface and every refusal an error code, sets the quality bar, and records each hard-to-undo choice as an ADR | `design/DESIGN.md`, `CONSTRAINTS.md`, `docs/adr/` |
| 4 Stories ready | `/shape-work` | Finds or opens the issue, cuts its branch, splits the work into small tasks (riskiest first), and writes the hidden eval | `tasks/plan.md`, `tasks/todo.md`, the hidden eval |
| 5 Developed and unit-tested | `/build-work` | Builds the next task (or every task with `auto`): failing tests first, then code, a check by script, a guard against a weakened quality bar, and one commit per task | code, tests, one commit per task |
| Bugs, any time | `/fix-work` | Finds the root cause of a defect, proves it with a test that fails today, makes the smallest fix, and commits the test with the fix | one commit on `fix/<n>-<slug>` |
| 6 Reviewed | `/review-work` | Reviews without merging: opens the one pull request and has one to four reviewers who did not write the code (three at `standard`: code, security, test coverage) give a verdict by rule | the pull request and one verdict comment |
| 6 Merged | `/merge-work` | Takes finished work to the base with one command and one yes: commits what is left of it, reviews it when it has no verdict, stops when changes are asked for, shows one page with the rollback plan, merges, and leaves a clean tree | the merge; the rollback plan; the branch deleted |
| 9 Validated | `/validate-work` | Runs the hidden eval by script (off at `light`), says what was checked and what was not, and has auditors check performance, accessibility and security against `CONSTRAINTS.md` | one verdict comment |
| 7 and 10 Knowledge updated, UAT recorded | `/learn-work` | Learns from what was built: standards, design, work intelligence and templates for the project's context, and what the product model has to say now. Drafts ADRs, and records the product owner's sign-off | project context, the product model, ADRs, a sign-off comment |
| Any time | `/view-work` | Shows where the work stands and which command comes next, without changing anything | nothing |

Two side panels stand beside them, in Claude Code:

| Command | Type it in | What you see | What it writes |
|---|---|---|---|
| `/view-executor` | the session that does the work | The issue as six phases (Product, Spec, Design, Code, Validate, Run) and their tasks, what waits for you with its question, and the next command | its own notes, which git ignores |
| `/view-orchestrator` | the session that runs the project's work | What every other session does now and which of it waits for you, what comes next and why, what landed, what was reported, and where the product model is behind. That session only orchestrates: it opens a session for each group of issues, and each of those does its work to its end, with its tests, fresh reviewers, pull request and merge | the list and the notes of the project, in your own profile |

Deploying and releasing have no command yet.

## How a piece of work flows

```
specify-product -> design-ux -> design-tech -> shape-work -> build-work
    -> merge-work (reviews, then lands) -> validate-work -> learn-work

review-work: a review without a merge
fix-work and view-work: any time
view-executor and view-orchestrator: a side panel, open beside the work
```

A product owner states the need with `/specify-product` and confirms the model. A designer runs
`/design-ux` when the product has screens; a product with none gets one page that says so. A tech
lead runs `/design-tech`, then `/shape-work`, and approves the task list. `/build-work` builds
the tasks one at a time, or all of them with `/build-work auto`. `/merge-work` raises the pull
request, has it reviewed, waits for one yes and lands it; when the review asks for changes it stops, and you run
`/fix-work` and then `/merge-work` again. `/review-work` does the review alone. `/validate-work`
runs the hidden eval and the quality lenses, and each failure points to `/fix-work`.
`/learn-work` closes the loop. `/view-work` answers "where are we and what do I type next" at any
point. `/view-executor` keeps that answer in sight beside the session that does the work, and `/view-orchestrator` does it for all
the sessions of a project. [The usage guide](docs/usage/README.md) walks one example from brief to merge.

## Install

You need Claude Code, git, Python 3.10 or newer with PyYAML (`python3 -m pip install pyyaml`), Node with npm, and
the GitHub CLI (`gh`) or the GitLab CLI (`glab`), and for issues in Jira Atlassian's CLI (`acli`).
A project with no git remote needs neither: see [Without a tracker](docs/usage/README.md#before-you-start).

Run the installer in your project's folder:

```bash
cd /path/to/your-project
curl -fsSL https://raw.githubusercontent.com/intent-driven-ai/garura/main/installer/install.sh | bash -s -- --version main
```

The 11 commands are on `main` and not in a release yet, so the line asks for `main`. With no `--version` the
installer takes the latest published release, v3.0.0, which holds the earlier plays and not these commands.
Name a release with `--version v3.0.0`. A version that does not exist stops the install;
it never falls back to `main`. `--project-name my-app` sets the project's name. The releases are
listed at [github.com/intent-driven-ai/garura/releases](https://github.com/intent-driven-ai/garura/releases).

The installer lays these in your project:

```
your-project/
├── .claude/
│   ├── agents/                    # the 9 agents
│   ├── skills/                    # the 11 commands and their skills, /view-orchestrator and the side panels
│   └── rules/garura-context.md    # how a run gets its practice pages: gathered once, read as copies
├── .garura/
│   ├── core/
│   │   ├── config.yaml            # your settings: stops, models, tries, merge style
│   │   ├── context/               # the project's own context, empty at first
│   │   ├── tools/                 # the context tool and the component linter
│   │   └── garura-version
│   ├── product/                   # one folder for each product: product/<name>/ (its model), ux/<name>/, arch/<name>/
│   └── project/issues/            # each issue's approvals, run records, rollback plan, questions and hidden eval
├── src/                           # made empty for your code
└── CLAUDE.md
```

Garura's engineering practice lives only in Phoenix context: the context tool downloads it to
`~/.phoenix/core/context` the first time a command needs it, and the install lays no copy. Run the
same command again to upgrade: it replaces the commands, skills and agents,
writes `config.yaml.new` beside your own file for you to compare, and brings Garura's own part of `CLAUDE.md` up to date. Settings your config
lacks are added to it with their defaults; nothing you set is changed. Your
`.garura/project/`, your config, your `CLAUDE.md` and your Claude Code settings are kept. An agent or a skill of your
own under a name Garura needs is kept as `<name>.before-garura`, and uninstall puts it back. Updating from v3.0.0 or older moves
the old plays and agents, unchanged, to `.garura/before-11-commands/`; delete that folder when you miss nothing. With no access to
Phoenix context, a command that needs a practice page stops and says that Phoenix context cannot be reached.

To install from a clone of this repository, run the admin tool from its root:

```bash
python3 core/components/plays/install-garura/scripts/install.py --target /path/to/your-project
```

`uninstall-garura` removes exactly what an install placed.

## Configuration

Everything a team changes is in `.garura/core/config.yaml`:

- **`human:`** one switch per command. `on` means the command waits for the person's explicit
  yes at its stop; `off` means it says that the stop was skipped and goes on. By default the
  person confirms the product model, the UX, the technical design, the task list, the merge and
  the lessons; building, fixing, reviewing and validating run without a stop. "Sounds good" or
  "whatever you think" is never taken as a yes.
- **`depth:`** how deep the commands work: `light`, `standard` (the default) or `deep`. It is the preset for
  `evidence:`, `checks:` and `screen-flows:`, which you can also set one by one. All of them, and what each
  level gives up, are in one table in the [usage guide](docs/usage/README.md#how-deep-to-work).
- **`models:`** which model does which job: `think` for the specify, design and shape commands (an older config's
  `writer` counts as `think`), `tech-lead-ask`, `tech-lead-design` and `tech-lead-fix` for each step of
  `/design-tech`'s tech lead (opus, unless you name another),
  `test-writer` and `builder` for the two agents that build (never the same model), and
  `reviewer` for every reviewer and auditor.
- **`build-work.tries`** and **`fix-work.tries`:** how many rounds the builder gets before a
  failing task goes back to the person (3 by default).
- **`merge-work.style`:** `squash`, `merge` or `rebase`.
- **`tracker.platform`** says where issues and pull requests are kept: `local` (files here, the default), `github`, or `gitlab`.
- **`tracker.issues`** is for a team that keeps its issues in Jira and its pull requests on one of those: set it to `jira`.
  Nothing is written to Jira before you saw it and said yes.

## Documentation

- [Usage guide](docs/usage/README.md): the 11 commands, with one example run.
- [Commands](docs/components/commands.md), [skills](docs/components/skills.md),
  [agents](docs/components/agents.md) and [context](docs/components/context.md).
- [The command standard](docs/standards/command-standard.md): how a command is built and checked.
- [The harness standard](docs/standards/harness-standard.md): the principles behind it.
- [Glossary](core/grounding/glossary.md).
- [Decision records](docs/adr/_index.md). ADR 072 to ADR 078 record the move to 11 commands.
- [Philosophy](docs/philosophy/): intent, IDD and IDSD.

## Contributing

Read [CLAUDE.md](CLAUDE.md) (or [AGENTS.md](AGENTS.md) for other coding agents) first: it says
where each part lives, how to change a command and how to run every test. Each change has one
issue, one branch and one pull request.

## Licence

Garura is licensed under the GNU General Public License, version 3. See [LICENSE](LICENSE).

## Support

Report a problem or ask a question at https://github.com/intent-driven-ai/garura/issues.
