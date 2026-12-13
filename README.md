# Garura

Garura gives a coding agent 11 commands that take a piece of software from a written need to
merged, checked and accepted code. Each command finishes one step of the work, so a team always
knows what is done and what to type next.

The commands are small, hand-written skills built in the style of Addy Osmani's agent-skills,
with real engineering practice behind each one. Underneath, they keep the parts of Garura's
design that held up in a measured head-to-head test on 2026-12-12
([findings](docs/evals/bakeoff/findings-2026-12-12.md)):

- **A product model a product owner can trust.** `specify-product` writes the business intents
  and one page per feature with its Intent, Context and Expectation, plus the data the product
  keeps and an Actions table for each capability. Every rule and number cites the line of the
  brief it came from, or carries an assumption tag ([IDSD](docs/philosophy/idsd.md)).
- **Tests and code written apart.** The agent that writes the failing tests never sees the code,
  and the agent that writes the code never sees the tests.
- **A hidden eval that runs with no agent.** `shape-work` writes a check of each feature where no
  builder reads it, and `validate-work` runs it as a script, with no score: it passes only when
  every scenario passes.
- **Context through one tool.** Agents read Garura's engineering practice and the project's own
  knowledge only through the context tool, and every decision names the lines it rests on.
- **One issue, one branch, one pull request.** The detail of the work lives in `tasks/plan.md`
  and `tasks/todo.md` on the branch, and every command ticks the list as it goes.
- **Stops for a person are settings.** Each command that waits for a person has an `on`/`off`
  switch in the project's config.
- **A record of every run.** Each run writes what it read, what it did, what it decided and what
  it left open.

## The 11 commands

| Step of doneness | Command | What it does | What it writes |
|---|---|---|---|
| 1 Requirement scoped | `/specify-product` | Turns a brief, a document or plain words into the product model; interviews the person when the input is thin, and applies a change of mind everywhere it reaches | `product/` |
| 2 UX designed | `/design-ux` | Designs every flow and screen the features need, with each screen's empty, loading, error and success states and the accessibility floor | `design/ux/` |
| 3 Technical design | `/design-tech` | Chooses the stack with a source for each choice, maps the data to storage, gives every action an interface and every refusal an error code, sets the quality bar, and records each hard-to-undo choice as an ADR | `design/DESIGN.md`, `CONSTRAINTS.md`, `docs/adr/` |
| 4 Stories ready | `/shape-work` | Finds or opens the issue, cuts its branch, splits the work into small tasks (riskiest first), and writes the hidden eval | `tasks/plan.md`, `tasks/todo.md`, the hidden eval |
| 5 Developed and unit-tested | `/build-work` | Builds the next task (or every task with `auto`): failing tests first, then code, a check by script, a guard against a weakened quality bar, and one commit per task | code, tests, one commit per task |
| Bugs, any time | `/fix-work` | Finds the root cause of a defect, proves it with a test that fails today, makes the smallest fix, and commits the test with the fix | one commit on `fix/<n>-<slug>` |
| 6 Reviewed | `/review-work` | Opens the one pull request and has three reviewers who did not write the code (code, security, test coverage) give a verdict by rule | the pull request and one verdict comment |
| 6 Merged | `/merge-work` | Checks the pull request is ready, waits for the person's yes, merges it, and removes the branch | the merge; the branch deleted |
| 9 Validated | `/validate-work` | Runs the hidden eval by script, and has auditors check performance, accessibility and security against `CONSTRAINTS.md` | one verdict comment |
| 7 and 10 Knowledge updated, UAT recorded | `/learn-work` | Turns what the work taught into rules for next time, appends the changelog, drafts ADRs, and records the product owner's sign-off | context proposals, `CHANGELOG.md`, ADRs, a sign-off comment |
| Any time | `/view-work` | Shows where the work stands and which command comes next, without changing anything | nothing |

Deploying and releasing have no command yet.

## How a piece of work flows

```
specify-product -> design-ux -> design-tech -> shape-work -> build-work
    -> review-work -> merge-work -> validate-work -> learn-work

fix-work and view-work: any time
```

A product owner states the need with `/specify-product` and confirms the model. A designer runs
`/design-ux` when the product has screens; a product with none gets one page that says so. A tech
lead runs `/design-tech`, then `/shape-work`, and approves the task list. `/build-work` builds
the tasks one at a time, or all of them with `/build-work auto`. `/review-work` raises the pull
request and posts a verdict; after fixes it runs again. `/merge-work` lands it. `/validate-work`
runs the hidden eval and the quality lenses, and each failure points to `/fix-work`.
`/learn-work` closes the loop. `/view-work` answers "where are we and what do I type next" at any
point. [The usage guide](docs/usage/README.md) walks one example from brief to merge.

## Install

You need Claude Code, Python 3, git, and the GitHub CLI (`gh`) or the GitLab CLI (`glab`).
A project with no git remote needs neither: see [Without a tracker](docs/usage/README.md#before-you-start).

Run the installer in your project's folder:

```bash
cd /path/to/your-project
curl -fsSL https://raw.githubusercontent.com/intent-driven-ai/garura/main/installer/install.sh | bash
```

This installs the latest published release. Name a release with `--version v3.0.0`, or ask for
the newest unreleased work with `--version main`. A version that does not exist stops the install;
it never falls back to `main`. `--project-name my-app` sets the project's name. The releases are
listed at [github.com/intent-driven-ai/garura/releases](https://github.com/intent-driven-ai/garura/releases).

The installer lays these in your project:

```
your-project/
├── .claude/
│   ├── agents/                    # the 8 agents
│   ├── skills/                    # the 11 commands and their skills
│   └── rules/garura-context.md    # the guide every agent reads before it uses context
├── .garura/
│   ├── core/
│   │   ├── config.yaml            # your settings: stops, models, tries, merge style
│   │   ├── context/               # the project's own context, empty at first
│   │   ├── tools/                 # the context tool and the component linter
│   │   └── garura-version
│   └── project/issues/            # each issue's run records, questions and hidden eval
├── src/                           # made empty for your code
└── CLAUDE.md
```

Garura's shared engineering context goes to `~/.garura/core/context/`, once per machine. Run the
same command again to upgrade: it replaces the commands, skills, agents and shared context, and
writes `config.yaml.new` and `CLAUDE.md.new` beside your own files for you to compare. Your
`.garura/project/`, your config, your `CLAUDE.md` and your Claude Code settings are kept.

To install from a clone of this repository, run the admin tool from its root:

```bash
python3 core/components/plays/install-garura/scripts/install.py --target /path/to/your-project
```

`uninstall-garura` removes exactly what an install placed.

## Configuration

Everything a team changes is in `.garura/core/config.yaml`:

- **`human:`** one switch per command. `on` means the command waits for the person's explicit
  yes at its stop; `off` means it records that the stop was skipped and goes on. By default the
  person confirms the product model, the UX, the technical design, the task list, the merge and
  the lessons; building, fixing, reviewing and validating run without a stop. "Sounds good" or
  "whatever you think" is never taken as a yes.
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
- [Decision records](docs/adr/_index.md). ADR 072 to ADR 077 record the move to 11 commands.
- [Philosophy](docs/philosophy/): intent, IDD and IDSD.

## Contributing

Read [CLAUDE.md](CLAUDE.md) (or [AGENTS.md](AGENTS.md) for other coding agents) first: it says
where each part lives, how to change a command and how to run every test. Each change has one
issue, one branch and one pull request.

## Third-party work

Much of the engineering practice in the commands, skills, agents and context is adapted from
Addy Osmani's [agent-skills](https://github.com/addyosmani/agent-skills) (commit `57d90c8`), under
the MIT licence. Each adapted file names its source on its first line.
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) lists every adapted file and holds the licence
text.

## Licence

Garura is licensed under the GNU General Public License, version 3. See [LICENSE](LICENSE).

## Support

Report a problem or ask a question at https://github.com/intent-driven-ai/garura/issues.
