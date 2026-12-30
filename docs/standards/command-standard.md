# The command standard

Every Garura command is built to this standard, and the component linter checks it. It replaces
the play standard (compiled plays, loops, the Standard Play Close) for the 11 commands of #1084.

## What a command is

A command is one step of the work that a person types, such as `/build-work`. It is built from
four kinds of part, each with one job, so a command is kept apart from the practice
behind it and the persona that reviews it:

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
   every time (a check, an index, a count, a git or tracker call) is a script with a test. A script, never the
   command, says on which model and at which effort an agent starts: the model of each step of its job is a setting,
   and the effort is the one its own file names.
3. **A sub-agent only where something must stay unseen**, and one that gathers the run's context (rule 4). The fresh-eyes reviewer never sees the
   author's reasoning, only the work and what it must meet. The test writer never sees the code. The
   builder never sees the tests. Where `checks.test-writer` is `same` nothing is kept apart between the tests and the
   code, so `build-work` and `fix-work` start no test writer: one builder writes both,
   the test first (rule 15). The reviewers never see each other's findings until the command collects
   them. Every agent file has a **Never receives** list, and the command passes it nothing on that
   list.
4. **One agent gathers the context, everyone else reads copies** (ADR 039, section 3). A command lists
   the practice pages it reads in the `context` block of its `reference/run.yaml`: `must` pages, each
   with `for` (every skill, agent or command that reads it), `why` and, when it has one, a condition a
   script can check (`when`, `unless`); and `may` pages or shelves, each with the condition the gatherer
   judges by the work. `run_check.py start` copies the must pages to
   `<I>/context/<command>/pages/` and stops the command, with the page named, when no tier holds one.
   `start` also writes the gatherer's brief and prints the sentence to start the
   `context-gatherer` with, once, at every depth that reads a page; when the work is written later, the script that writes
   it prints that sentence. The gatherer adds the `may` pages the work needs, through `_shared/gather.py`. A skill reads `<pages>/<path>` and nothing
   else of the context. An agent reads the copies its brief lists: `agent_brief.py` lists only the ones
   marked for it, and the rest of the folder stays closed to it. Only the gatherer and the commands'
   scripts call `.garura/core/tools/context/`. The linter checks the lists against the pages and the
   parts (`context-pages/...`), and the run check finds a missing page, a page changed by hand and a call
   of the tool by anyone else, and writes how many pages were opened, and by whom, into the run record.
   A command with no `may` page starts no gatherer: there is nothing to choose. A page costs its reader money, so a list holds only what a step uses. A command reads the files of
   its own run directly. A command that reads no page has `context: {must: [], may: []}`.
5. **One issue, one branch, one pull request.** `shape-work` finds the issue or creates one
   with a short body; the detail of the work lives in `<specs>/plan.md` and `<specs>/todo.md` on
   the issue's branch, and every command that finishes a task ticks it there.
6. **Ask once.** A command gathers every question it cannot answer from the sources and the
   context, and asks them together, each with a proposed answer and what it rests on. The
   exception is `specify-product`'s interview mode, used when the input is too thin to name the
   user, the need and a measure: then it asks one question at a time, each with a guess.
   An answer like "whatever you think" or "sounds good" is not a yes.
7. **A person's stop is a setting.** Each stop for a person has a key under `human:` in
   `.garura/core/config.yaml` (`on` or `off`), and one page to approve (rule 14). With it `off`, the command says that the stop
   was skipped and goes on. The analysis of a fix has no key: a person always reads it (ADR 085). Every yes, with who gave it, when and in which words, is kept in the issue's
   `<evidence>/approvals.md` (`_shared/approvals.py`), at every value of `evidence`. Two stops are beside it: the yes before risky work
   (`_shared/doubt-check.md`), one yes however often it was doubted, which no setting skips, and the one for uncommitted files nobody can place, which `merge-work`
   asks for only when there are any, in one question, a paragraph for each file, and no page. Merging to `main` is `on` unless the project turns it off.
8. **Every decision names what it rests on.** A rule cites the line of the source it came from;
   a guess of a design or a plan carries an assumption tag, and the product model holds no new one (ADR 087); a decision that rests on a practice page names the page and the lines in
   `<W>/rests-on/<who>.json`, and the run check records it through the context tool's `cite`. The trace of a decision to a
   practice page is asked for at `evidence: full` only; a rule on a page names its source at every value.
   No script commits a file that looks like a secret (`_shared/secret_check.py`), and a verdict or an acceptance on a
   pull request counts only from someone who may write to the repository (`_shared/review_record.py`).
9. **What a run writes down is a setting.** `evidence` is `off` (no run record, no status after a step, no check at the
   end), `summary` (one short run record and one check, in one call at the end) or `full` (the status in
   `<checkpoint>/<command>.json`, local and never committed, after each step; the run record in
   `<evidence>/<command>-<time>.md`, committed; every step proved). How `full` is done is in
   `_shared/keeping-records.md`, which no run at another value opens. At every value these stay: the product pages, the
   design, the ADRs, the approvals, the verdicts, the accepted findings and the rollback plan of a merge; a command that reads run records works without
   them and says what is not kept. The issue is the `#n` the person typed, else the number in the branch name
   (`feature/42-...`), else the folder `_unfiled`, until `shape-work` files the issue. `run_check.py start` finds it.
   A script never assumes that an issue is a number: on some trackers it is a key such as PAY-123. It asks
   `_shared/issue_id.py`, the one place that knows how an issue is written, typed and found in a text (#1203).
   The home, which holds Garura's files, and the code may be two folders (ADR 083). A script asks `_shared/where.py` for both and
   guesses neither; a command that is not built for it yet refuses in its first script (`where.refuse`).
   Where a tracker shows a write first, its client writes nothing and answers with `waits`; the command follows
   `_shared/sending-to-the-tracker.md`, which shows it, waits for the yes and runs the line in plain sight (ADR 082).
10. **Plain words to the person.** A reply leads with the outcome in the person's words; file
    paths, names and numbers come after.
11. **Installed parts never touch the source.** An installed command, skill, agent or script
    reads only installed files.
12. **Names follow the naming standard** (`standards/rules/naming.md` in Phoenix context; the linter reads `core/tools/lint-components/naming.yaml`):
    commands and skills are `<verb>-<object>`, agents are `<domain>-<role>`.
13. **A run starts with one call and proves what it did.** `run_check.py start` is the one call at the start, at every
    value of `evidence`: the issue, the settings, the must pages, the gatherer's brief, and what the run begins with
    when the manifest names a script for it (`first`). At `off` at most one more follows, the person's answer; a task of
    a build has one call of its own. `_shared/test_count_calls.py` holds each `SKILL.md` to that. Every command lists its steps in
    `reference/run.yaml`, with the output each must leave, except the two that work on no single issue: `view-work`, which only
    reads, and `view-orchestrator`, which runs a project's work (ADR 081). The command starts each agent with one
    sentence, "Read <brief> and do what it says", and `_shared/agent_brief.py` writes the brief and
    refuses what the agent must never receive (`_shared/agent_limits.yaml`, the **Never receives**
    lists as paths). It names what the brief is for with `--job`, one of the `jobs` in the command's
    `run.yaml`, and `--task`; the script keeps them in a label beside the brief, and the run check
    matches a brief by its label, never by its words. Each agent's front matter says how a command calls it again when it
    stopped in the middle of its job to get an answer: `wake: always`, `wake: never`, or `wake: at <tokens>` (woken while
    the input of its last call is under that, by the session record; `agents.wake-at` in the config replaces the number
    for all). Such an agent first writes `<W>/<role>/handoff.md`, so that a new one can go on. An agent that handed in
    `done` is never woken: a new one starts. Only JSON and files pass on, never the chat with the person (`handoff.py`).
    The linter checks every agent's `wake:`. Briefs are kept in `<I>/context/briefs/<command>/`,
    apart from the working files an agent may not open. At `summary` and `full` the last step runs
    `_shared/run_check.py check`: the run closes as done only when every step left its output in order, every stop was answered by
    the person or skipped by its setting, and no agent read a forbidden file in the session record. It asks for no step a
    setting turned off, and names each check a person turned off. What an agent may not see does not depend on `evidence`.
    An agent that only listed the names in a forbidden folder is named as a warning, and so is a path that holds a shell
    variable, unless the words of a forbidden file were shown or the path is in the hidden eval. Otherwise it
    closes as incomplete and names what is missing. A session record that cannot be read is reported
    as "not checked", never as a pass.

14. **One page at every stop.** The person approves one page, never a set of files, in
    plain words, with what they approve, what changed since last time, the assumptions that
    matter most, every open question with its proposed answer and what it rests on, and links to the
    full files. The page of `/fix-work` shows the analysis of the fix in place of the
    assumptions (ADR 085), and the last page of `/specify-product` why the change is needed and every line that changes in the product model, in one tree (ADR 087): a script makes each. The page of `/design-ux` links the screens and says how to open them. The shape is in
    `_shared/asking-a-person.md`. `_shared/stop_page.py` checks the page and
    keeps it as `<W>/stop.md`: at `evidence: full` before it is shown, else when the answer is recorded, which is refused
    when the page breaks a rule. The command shows exactly that page, and the run check accepts an answer
    only when the page was there, unchanged and shown. The page, and every file a person
    reads, has no limit of length and one rule for its writing: whole sentences that somebody understands at first reading,
    what the person decides first, nothing said twice. The reviewer in a fresh context reports what breaks it. A question
    another page asks may be named only. A refusal
    has one message, in its row of the Actions table, and every other page names the row.
15. **How much a run does is a setting, decided by one script.** `depth:` in `.garura/core/config.yaml` is `light`,
    `standard` (the default) or `deep`, and `--depth` after a command sets it for one run. It is a preset for `evidence`, the
    eight `checks.*` settings and `screen-flows`, each on `auto` until a person sets it. Their values are in
    `_shared/settings.py`, and `_shared/depth.py` resolves them once for each run and each part; a command acts on the value
    it prints, a manifest asks for it with `{setting, is}`, and no command decides by prose. What a person set wins, for
    risky parts too, and the run says so in one line. A word an older config holds (`on`) is read as the value it means now. At light a part that touches sign-in, permissions, secrets, money,
    deletion, or health or identity records gets the `standard` values, that part alone and never the whole run. A setting
    about the whole run (`evidence`, `checks.fresh-review`, `checks.hidden-tests`, `checks.doubt-check`,
    `checks.quality-guard`) is not raised by a part. An unknown
    value or name stops the run and names what is allowed. A reviewer or an auditor is started at the `effort`
    `agent_brief.py` prints (the Agent tool's `effort`); the `effort:` line of its file is used when none is passed.
    What each value does is in the [usage guide](../usage/README.md#how-deep-to-work).
16. **A command never calls another command** (ADR 080). It starts sub-agents, runs scripts and, through them, asks the context
    tool and the tracker. Work that two commands need belongs to one sub-agent that both start: `specify-product` and
    `learn-work` both start the product manager. The one who knows a thing decides about it, with the reason, and the command
    passes that on. At its end a command may name the command a person could type next. `merge-work` still runs the steps of
    `review-work` when a commit has no verdict; that is owed.

## Where the work is kept

Everything Garura writes in a project sits under `.garura/`, in a layout the product owner set and no command
changes. At the project's root Garura adds only `.claude/`, `.garura/` and, in `CLAUDE.md`, its own short part between two
marker lines, which only an install writes. A command never changes `CLAUDE.md`: what a command adds to the
project's instructions goes into `.garura/CLAUDE.md`.

```
.garura/
├── core/                    config, tools, context
├── product/
│   ├── product/             the product model                                      <product>
│   ├── ux/                  screens and the design system                          <ux>
│   └── arch/                the design, the quality bar, the decision records      <arch>
└── project/issues/<n>/
    ├── specs/               the plan and the task list                             <specs>
    ├── evidence/            run records and proofs; eval/ holds the hidden eval    <evidence>
    ├── checkpoint/          the status of each command and stop                   <checkpoint>
    ├── context/             briefs, hand-ins, what was gathered                    <context>
    └── review/              review comments and verdicts                           <review>

.garura/copies/<n>/<repository>/   only where the code is in repositories of its own: an executor's copy of it, on this
                                   machine only (ADR 083)
```

No other folder sits inside `.garura/` or inside an issue's folder; a command that needs a new place uses one
of these. Every place is read from the `places` block of `.garura/core/config.yaml` through
`_shared/places.py`, and no command, skill, agent or script spells a folder out. Texts name the places by
their words: `<product>`, `<ux>`, `<arch>`, `<specs>`, `<evidence>`, `<checkpoint>`, `<context>`, `<review>`,
and inside them `<arch>/DESIGN.md`, `<arch>/CONSTRAINTS.md`, `<arch>/adr`, `<specs>/plan.md`,
`<specs>/todo.md` and `<evidence>/eval`. `run_check.py start` prints each word with its path, and the
scripts fill the words in a manifest. The hidden eval sits in `<evidence>/eval/`: every agent's limits
(`_shared/agent_limits.yaml`) forbid it, so no builder, test writer or reviewer reads it.

## Engineering practice

Engineering practice lives in context pages that a run gathers and its skills and agents read (rule 4);
procedures live in skills (ADR 077). Each practice page is written in Garura's own words. Where the reference command
set and Garura's design differ, the reference design is the default, and Garura's is kept where
the bake-off of 2026-12-12 backed it (`docs/evals/bakeoff/findings-2026-12-12.md`).

## How a command is tested

- `scripts/test_*.py` for every script.
- `scripts/test_run_manifest.py` in every command with a `run.yaml`: a run with every step closes
  as done, and a run with any one step left out does not.
- `commands/_shared/check_command.py` for the intent coverage, and the component linter
  (`node core/tools/lint-components/index.js --target core/components`).
- A bake-off against the reference command set's matching command in `docs/evals/bakeoff/`: blind judging for the
  documents, hidden acceptance tests for the code, planted defects for the reviews.
