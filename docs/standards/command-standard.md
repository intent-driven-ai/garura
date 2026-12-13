# The command standard

Every Garura command is built to this standard, and the component linter checks it. It replaces
the play standard (compiled plays, loops, the Standard Play Close) for the 11 commands of #1084.

## What a command is

A command is one step of the work that a person types, such as `/build-work`. It is built from
four kinds of part, each with one job, the way Addy Osmani's agent-skills split a command from
the practice behind it and the persona that reviews it:

| Part | Where | Its job | Size |
|---|---|---|---|
| **Command** | `core/components/commands/<name>/SKILL.md` (user-invocable) | Says *when* and *in what order*: the steps, the stops for a person, which skill or agent does each step, what gets written where | at most 150 lines |
| **Intent** | `core/components/commands/<name>/reference/ice.md` | Says *what the command must do and never do*: Intent (goal, limits, fails if), Context (who runs it, what it reads), Expectation (scenarios, each one checkable) | at most 60 lines |
| **Skill** | `core/components/skills/<verb>-<object>/SKILL.md` (not user-invocable) | Holds *how*: the engineering practice for one piece of work (writing a spec, cutting tasks, writing failing tests). Used by one or more commands | at most 250 lines |
| **Agent** | `core/components/agents/<domain>-<role>.md` | A persona that works in a fresh context because something must stay unseen: it never sees the author's reasoning, the fix, or the tests | at most 120 lines |
| **Script** | `scripts/` beside the command or skill | Mechanical work a machine does the same way every time: checks, indexes, counting, git and tracker calls | as needed, each with a test |

A command never does a skill's work in its own text. A skill never asks a person anything; the
command does. An agent never calls another agent; only the command composes them.

## The rules

1. **Built from its intent, checked against it.** Each command has its `reference/ice.md`. The
   command's `SKILL.md` is written by hand, and the shared checker
   `core/components/commands/_shared/check_command.py` confirms that every scenario in the
   intent (written `- Scenario: S1 — <text>`) is named in a step of the command and in a test. There is no
   compiler: a change to what a command guarantees is made in `ice.md` first, then in
   `SKILL.md`, in the same commit.
2. **Mechanical work is a script; judgment is a model.** Anything a machine can do the same way
   every time (a check, an index, a count, a git or tracker call) is a script with a test.
3. **A sub-agent only where something must stay unseen.** The fresh-eyes reviewer never sees the
   author's reasoning, only the work and what it must meet. The test writer never sees the code. The
   builder never sees the tests. At light nothing is kept apart between the tests and the code, so
   `build-work` and `fix-work` start no agent there: the command writes both in its own session, the
   test first (rule 15). The reviewers never see each other's findings until the command collects
   them. Every agent file has a **Never receives** list, and the command passes it nothing on that
   list.
4. **Context is read through the context tool.** Agents and skills reach Garura's engineering
   context and the project's context only through `.garura/core/tools/context/`; they never
   read a context file by its path. A command reads the files of its own run directly.
5. **One issue, one branch, one pull request.** `shape-work` finds the issue or creates one
   with a short body; the detail of the work lives in `tasks/plan.md` and `tasks/todo.md` on
   the issue's branch, and every command that finishes a task ticks it there.
6. **Ask once.** A command gathers every question it cannot answer from the sources and the
   context, and asks them together, each with a proposed answer and what it rests on. The
   exception is `specify-product`'s interview mode, used when the input is too thin to name the
   user, the need and a measure: then it asks one question at a time, each with a guess.
   An answer like "whatever you think" or "sounds good" is not a yes.
7. **A person's stop is a setting.** Each stop for a person has a key under `human:` in
   `.garura/core/config.yaml` (`on` or `off`), and one page to approve (rule 14). With it `off`, the command records that the stop
   was skipped and goes on. Merging to `main` is `on` unless the project turns it off.
8. **Every decision names what it rests on.** A rule cites the line of the source it came from;
   a guess carries an assumption tag; a decision drawn from context cites it through the
   context tool's `cite`.
9. **A run leaves a record, apart from its status.** Each run writes its status to
   `.garura/project/issues/<issue>/status/<command>.json` (local, never committed; used to
   resume) and one run record to `.garura/project/issues/<issue>/runs/<command>-<time>.md`
   (committed): what it read, what it did, what it decided, what it left open. The issue is the
   `#n` the person typed, else the number in the branch name (`feature/42-...`), else the
   folder `_unfiled`, until `shape-work` files the issue.
10. **Plain words to the person.** A reply leads with the outcome in the person's words; file
    paths, names and numbers come after.
11. **Installed parts never touch the source.** An installed command, skill, agent or script
    reads only installed files.
12. **Names follow the naming standard** (`core/components/context/standards/rules/naming.md`):
    commands and skills are `<verb>-<object>`, agents are `<domain>-<role>`.
13. **A run proves what it did.** Every command but `view-work` lists its steps in
    `reference/run.yaml`, with the output each must leave. The command starts each agent with one
    sentence, "Read <brief> and do what it says", and `_shared/agent_brief.py` writes the brief and
    refuses what the agent must never receive (`_shared/agent_limits.yaml`, the **Never receives**
    lists as paths). It names what the brief is for with `--job`, one of the `jobs` in the command's
    `run.yaml`, and `--task`; the script keeps them in a label beside the brief, and the run check
    matches a brief by its label, never by its words. Briefs are kept in `<I>/briefs/<command>/`,
    apart from the working files an agent may not open. The last step runs `_shared/run_check.py`:
    the run closes as done only when every step left its output in order, every stop was answered by
    the person or skipped by its setting, and no agent read a forbidden file in the session record.
    An agent that only listed the names in a forbidden folder is named as a warning. Otherwise it
    closes as incomplete and names what is missing. A session record that cannot be read is reported
    as "not checked", never as a pass.

14. **One page at every stop.** The person approves one page, never a set of files: at most 600
    words, in plain words, with what they approve, what changed since last time, the assumptions that
    matter most, every open question with its proposed answer and what it rests on, and links to the
    full files. The shape is in `_shared/asking-a-person.md`. `_shared/stop_page.py` checks the page and
    keeps it as `<W>/stop.md`, the command shows exactly that page, and the run check accepts an answer
    only when the page was there, unchanged and shown. What is behind the page is short too: the limits
    are in `_shared/word_limits.py`, a warning over the limit and an error over 1.25 times it. A refusal
    has one message, in its row of the Actions table, and every other page names the row.
15. **The depth is a setting.** `depth:` in `.garura/core/config.yaml` is `light`, `standard` (the
    default) or `deep`, and `--depth` after a command sets it for one run. `_shared/depth.py` decides it,
    and a command, a manifest or a script asks that script; no command decides by prose. A part that
    touches sign-in, permissions, money, personal data, deletion or secrets is never below `standard`.
    The product model, trace-or-label, the floor guard, the run check and every stop stay on at each
    level. The run record names the depth and everything that was raised. What each level does is in
    the [usage guide](../usage/README.md#how-deep-to-work).

## Practice adapted from Addy Osmani's agent-skills

Engineering practice comes from addyosmani/agent-skills (commit 57d90c8, MIT, Copyright (c)
2025 Addy Osmani). It is adapted, not copied: stable rules and checklists go into context
shelves, procedures into skills. Every adapted file starts with the line
`Adapted from addyosmani/agent-skills@57d90c8 <path> (MIT)`. `THIRD_PARTY_NOTICES.md` holds the
licence. Where Addy's design and Garura's differ, Addy's is the default; Garura's is kept where
the bake-off of 2026-12-12 backed it (`docs/evals/bakeoff/findings-2026-12-12.md`).

## How a command is tested

- `scripts/test_*.py` for every script.
- `scripts/test_run_manifest.py` in every command with a `run.yaml`: a run with every step closes
  as done, and a run with any one step left out does not.
- `commands/_shared/check_command.py` for the intent coverage, and the component linter
  (`node core/tools/lint-components/index.js --target core/components`).
- A bake-off against Addy's matching command in `docs/evals/bakeoff/`: blind judging for the
  documents, hidden acceptance tests for the code, planted defects for the reviews.
