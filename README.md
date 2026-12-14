# Garura

Garura gives a coding agent 11 commands that take a piece of software from a written need to
merged, checked and accepted code. Each command finishes one step of the work, so a team always
knows what is done and what to type next.

The commands are small, hand-written skills with real engineering practice behind each one. What
sets Garura apart is the set of features below. Where one was measured against a reference set of
open-source coding commands on the same work, the result is given
([all the results](docs/evals/bakeoff/results-11-commands.md)).

## What makes Garura different

### It keeps what was asked

- **Living Product Model.** `/specify-product` turns a brief into business intents with a
  measurable proof, one page per feature (its Intent, Context and Expectation), the data the
  product keeps, and every action with each way it can be refused. The model is the record of what
  was asked, in the product owner's words ([IDSD](docs/philosophy/idsd.md)). *In a blind comparison
  two judges ranked it first as a record of what was asked, and first to build from.*
- **Traced to the Source.** Every rule and number cites the line of the brief it came from, or
  carries a tag that says it is an assumption. An assumption may fill a gap, but never change a
  rule the person stated. *Traceability scored 5 of 5.*
- **One Truth.** When the person changes their mind, the new decision replaces the old rule on
  every page that stated it, and the old page shrinks to a short note. No page is left telling a
  builder to build what was dropped. *Scored 5 of 5 after a change that reversed an earlier rule.*

### It proves the work

- **Sealed Eval.** Before any code exists, `/shape-work` writes a check for every acceptance
  criterion and every "must never" rule, and keeps it where no builder looks. `/validate-work`
  runs it as a script, with no agent and no score: it passes only when every scenario passes. It is off at
  `light`, and the verdict then says so and runs the project's own tests when it has nothing else to check.
  *On code with planted defects it named all 4 that changed behaviour, by rule, file and line.*
- **Kept Apart.** The agent that writes the tests never sees the code, the agent that writes the
  code never sees the tests, and reviewers never see each other's findings, so no one marks their
  own work. *The code passed 38 of 38 hidden acceptance tests.*
- **Fresh Eyes.** From `standard` up, before a specification, a design or a plan is shown to the person, a reviewer who
  saw none of the reasoning behind it compares it with the sources and lists only what is wrong; at `deep` a second,
  new one reads it again. One setting, `checks.fresh-review`, turns it up or down at any depth.
- **Doubt Before Risk.** From `standard` up, before work that touches sign-in, payments, a deletion, a data
  migration or anything `git revert` cannot undo, a reviewer who is never told why the approach is right looks
  for what is wrong with it, and at `deep` a second one after it. Then you say yes once, knowing what each found.
  `checks.doubt-check` sets it.
- **Floor Guard.** A script reads every change for the five ways a quality bar gets lowered
  quietly: a threshold moved down, a test skipped or deleted, a check silenced, a stub left behind,
  or a new exception nobody discussed. *It caught a lowered coverage bar and 50 deleted tests.*

- **Proof of Run.** When a command finishes at `standard` or `deep`, a script checks that every step left
  its result, in order, that each stop for a person was answered or turned off, and that every agent
  opened only what it may see. If anything is missing, the run closes as incomplete and says what. One
  setting, `evidence`, makes the record short, full or none; what a person approved is always kept.
  *It passed on ten of ten test runs, and caught a run whose agents looked in closed folders.*

- **A Way Back.** The page you approve before a merge holds a rollback plan: the signs that say to take the change
  back, the exact command, and what `git revert` does not undo, such as a data migration. After the merge it is kept
  with the real merge commit in it, at every setting.

### It runs on scripts where a script will do

- **Scripted Core.** Anything a machine can do the same way every time is a tested script:
  checking the model and the plan, picking the next task, running the tests, deciding a verdict by
  rule, merging. The model is left for judgment: writing, designing, finding causes.
- **Decision Trail.** Every decision names what it rests on, the line of the source or the
  project's own knowledge, with a fingerprint that a later check reads again to see whether it
  still holds.
- **Nothing Without a Reason.** When a command cannot say what backs a recommendation, it says
  so and recommends nothing, instead of offering a default that hides the gap.

### It fits the way you work

- **Knowledge That Grows.** Lessons from finished work move up one step at a time: this issue,
  then this project, then the shared knowledge of every project. Only a person moves one up.
- **Screens You Can See.** Before you approve a design you look at it: drawn in text at `light`, as wireframes you click
  through in a browser at `standard`, and as pages in your own design system at `deep`. Each screen names the feature it
  serves and shows its empty, loading and error states. The pages are plain files that open with a double-click.
- **One Page to Approve.** At every stop a person reads one page of at most 600 words: what is being
  approved, what changed, the guesses that matter, and the open questions. Everything else is
  written for the agents and linked. *From a brief to a ready task list a person approves about
  2,300 words; before, it was 49,000.*
- **Depth.** One setting, `light`, `standard` or `deep`, decides how much checking each command
  does, for the whole project or one run, and each check can be set on its own beside it. At `light`,
  work that touches sign-in, permissions, payments, deletion, secrets, or health and identity records
  gets the `standard` checks, that part alone, unless you set them otherwise. The hidden eval and the doubt check
  are for the whole run, and are off at `light`.
  *`light` cost 23% less and took 28% less time for about one point of quality; both levels ranked
  above the reference commands in a blind comparison.*
- **Any Tracker, or None.** The same commands run on GitHub, on GitLab, or on plain files in the
  repository with no tracker at all.
- **Your Stops, Your Choice.** Each place a command waits for a person is a switch in the
  project's config, on or off. A command always says when it skipped one.
- **Pick Up Where You Left Off.** Each run keeps its status apart from its record, so a command
  that stopped continues from there, and the record of what was read, done and decided stays in
  the repository.

## The 11 commands

| Step of doneness | Command | What it does | What it writes |
|---|---|---|---|
| 1 Requirement scoped | `/specify-product` | Turns a brief, a document or plain words into the product model; interviews the person when the input is thin, and applies a change of mind everywhere it reaches | `product/` |
| 2 UX designed | `/design-ux` | Designs every flow and screen the features need, with each screen's empty, loading, error and success states and the accessibility floor, and shows them as wires, wireframes or designed pages | `design/ux/` |
| 3 Technical design | `/design-tech` | Chooses the stack with a source for each choice, maps the data to storage, gives every action an interface and every refusal an error code, sets the quality bar, and records each hard-to-undo choice as an ADR | `design/DESIGN.md`, `CONSTRAINTS.md`, `docs/adr/` |
| 4 Stories ready | `/shape-work` | Finds or opens the issue, cuts its branch, splits the work into small tasks (riskiest first), and writes the hidden eval | `tasks/plan.md`, `tasks/todo.md`, the hidden eval |
| 5 Developed and unit-tested | `/build-work` | Builds the next task (or every task with `auto`): failing tests first, then code, a check by script, a guard against a weakened quality bar, and one commit per task | code, tests, one commit per task |
| Bugs, any time | `/fix-work` | Finds the root cause of a defect, proves it with a test that fails today, makes the smallest fix, and commits the test with the fix | one commit on `fix/<n>-<slug>` |
| 6 Reviewed | `/review-work` | Reviews without merging: opens the one pull request and has one to four reviewers who did not write the code (three at `standard`: code, security, test coverage) give a verdict by rule | the pull request and one verdict comment |
| 6 Merged | `/merge-work` | Takes finished work to the base with one command and one yes: commits what is left of it, reviews it when it has no verdict, stops when changes are asked for, shows one page with the rollback plan, merges, and leaves a clean tree | the merge; the rollback plan; the branch deleted |
| 9 Validated | `/validate-work` | Runs the hidden eval by script (off at `light`), says what was checked and what was not, and has auditors check performance, accessibility and security against `CONSTRAINTS.md` | one verdict comment |
| 7 and 10 Knowledge updated, UAT recorded | `/learn-work` | Turns what the work taught into rules for next time, appends the changelog, drafts ADRs, and records the product owner's sign-off | context proposals, `CHANGELOG.md`, ADRs, a sign-off comment |
| Any time | `/view-work` | Shows where the work stands and which command comes next, without changing anything | nothing |

Deploying and releasing have no command yet.

## How a piece of work flows

```
specify-product -> design-ux -> design-tech -> shape-work -> build-work
    -> merge-work (reviews, then lands) -> validate-work -> learn-work

review-work: a review without a merge
fix-work and view-work: any time
```

A product owner states the need with `/specify-product` and confirms the model. A designer runs
`/design-ux` when the product has screens; a product with none gets one page that says so. A tech
lead runs `/design-tech`, then `/shape-work`, and approves the task list. `/build-work` builds
the tasks one at a time, or all of them with `/build-work auto`. `/merge-work` raises the pull
request, has it reviewed, waits for one yes and lands it; when the review asks for changes it stops, and you run
`/fix-work` and then `/merge-work` again. `/review-work` does the review alone. `/validate-work`
runs the hidden eval and the quality lenses, and each failure points to `/fix-work`.
`/learn-work` closes the loop. `/view-work` answers "where are we and what do I type next" at any
point. [The usage guide](docs/usage/README.md) walks one example from brief to merge.

## Install

You need Claude Code, git, Python 3.10 or newer with PyYAML (`python3 -m pip install pyyaml`), Node with npm, and
the GitHub CLI (`gh`) or the GitLab CLI (`glab`).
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
│   ├── skills/                    # the 11 commands and their skills
│   └── rules/garura-context.md    # how a run gets its practice pages: gathered once, read as copies
├── .garura/
│   ├── core/
│   │   ├── config.yaml            # your settings: stops, models, tries, merge style
│   │   ├── context/               # the project's own context, empty at first
│   │   ├── tools/                 # the context tool and the component linter
│   │   └── garura-version
│   └── project/issues/            # each issue's approvals, run records, rollback plan, questions and hidden eval
├── src/                           # made empty for your code
└── CLAUDE.md
```

Garura's shared engineering context goes to `~/.garura/core/context/`, once per machine. Run the
same command again to upgrade: it replaces the commands, skills, agents and shared context, and
writes `config.yaml.new` and `CLAUDE.md.new` beside your own files for you to compare. Settings your config
lacks are added to it with their defaults; nothing you set is changed. Your
`.garura/project/`, your config, your `CLAUDE.md` and your Claude Code settings are kept. An agent or a skill of your
own under a name Garura needs is kept as `<name>.before-garura`, and uninstall puts it back. Updating from v3.0.0 or older moves
the old plays and agents, unchanged, to `.garura/before-11-commands/`; delete that folder when you miss nothing. With no access to the
global context, the pages that came with the install are used, and every run says so.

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
- **`models:`** which model does which job: `writer` for the specify, design and shape commands,
  `test-writer` and `builder` for the two agents that build (never the same model), and
  `reviewer` for every reviewer and auditor.
- **`build-work.tries`** and **`fix-work.tries`:** how many rounds the builder gets before a
  failing task goes back to the person (3 by default).
- **`merge-work.style`:** `squash`, `merge` or `rebase`.
- **`platform:`** and **`trackers:`** say whether work lives on GitHub, on GitLab or in files here (`local`).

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
