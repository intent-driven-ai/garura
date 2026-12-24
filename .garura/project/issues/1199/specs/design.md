# Design: /view-orchestrator and /view-executor (#1199)

Proposed on 2026-12-24. Nothing is built. The product owner checks the orchestrator here before it is confirmed in the model.

Written by hand. /design-ux wants a flow for every live feature of the product, about 350, and /design-tech names no files
and no blast radius (#1169), so neither can design these two alone.

## What a person does and sees

**In a project where it was never opened.** They type /view-orchestrator.

1. Within 2 seconds the panel stands. Now holds the other sessions at work, Reported lately the open issues, Done lately what
   closed or merged. Next and Later are empty. Nobody was asked anything.
2. The session reads the project and proposes an order for Next, and asks once for what it cannot find: which checks count
   before anything lands, and what it may do without asking.
3. The person says yes, or changes it. Next fills.

**From then on they talk to that session.**

| They say | It does |
|---|---|
| "start #1157" | Looks whether running work changes the same files. Opens a new session, named by the issue, with a brief. The panel shows it in Now |
| nothing; a worker is done | Checks the change itself, on the branch as it would land. Tells the person: ready, or what failed |
| "merge it" | Lands it with /merge-work, closes the issues, cleans up. The panel moves it to Done |
| "put #1202 in Next" | Puts it there, judges how badly it hurts and how big it is, and the order follows |

**In a worker's session** they type /view-executor. The panel stands with the issue's phase and tasks. When the phase cannot
be read from what the commands left, Claude names it.

## How it is made

| Part | What it is | What it does |
|---|---|---|
| The command /view-orchestrator | An ordinary Garura command | Sets the project up and gives the session the way of working |
| The command /view-executor | An ordinary Garura command, a few lines | Asks Claude to name the phase and keep the tasks, only when that is needed |
| The panels | One Claude Code plugin that draws both | Hears one of the two typed, opens the panel, reads and draws. It writes only its own notes |

**Why three parts and not two.** The way of working is instructions for Claude, which is what a command is. Drawing is code.
Kept apart, a project whose tool cannot draw a panel still gets the orchestrator. The product owner's local panel and its
command are split the same way, and that works today.

**The way of working** is a page that ships with the command, so a new project has it the first day: one session for a group,
the brief, the design first, the checks, the review, the merge, what follows a merge. What is particular to a project is in
its notes. When a long conversation is shortened, the panel puts the page back, so the session does not forget its job.

**No command calls another** (ADR 080). /view-orchestrator ends when the project is set up. What the person says later is a
new request each time, and the session runs the command that fits it, as the project's instructions already say.

**Where each part of the panel comes from**

| Part | Source | How often |
|---|---|---|
| Now | The project's sessions, as Claude Code lists them | 2 seconds |
| Reported, Done | The tracker client | 1 minute |
| I C F and the intents | The product model's index | When the file changes |
| Next, Later, Drift | The orchestrator's own list | When the file changes |
| The executor's tasks | Each command's step list and the files it leaves, asked of the reader that checks a run at its end | When a file or the conversation changes |

## The files

**New**

- `core/components/commands/view-orchestrator/`: `SKILL.md`, `reference/ice.md`, `reference/way-of-working.md`,
  `reference/brief.md`, `scripts/work_list.py` (the list, the groups, the order) and its tests
- `core/components/commands/view-executor/`: `SKILL.md`, `reference/ice.md`, `scripts/read_tasks.py` and its tests
- `core/components/panels/garura-panels/`: the plugin, with one file for each panel, one for what they share, `phases.yaml`
  and the tests
- a decision record: two panels stand beside the 11 commands

**Changed**

- `commands/_shared/tracker.py`: one new question it can answer, what closed or merged lately. Today it lists only open issues
- the install for Claude Code: it lays the plugin's folder too, and its tests. The install for Codex does not
- `project-instructions.md`, `README.md`, `docs/components/commands.md`, `docs/usage/README.md`: name the two

## What the change reaches

- **`tracker.py` is used by most commands.** The new question is added beside the others, so none of them changes. Its whole
  test file runs.
- **The install** is the one part that could harm a project. It gets one more folder to lay and to take out again. The tests
  cover a new project, an upgrade and an uninstall.
- **The reader of a run's steps** (`run_check.py`) is asked and not changed. When a later change breaks what the panel asks of
  it, the panel's tests fail in the same repository.
- **The local list and notes** are read where they stand, in the person's profile. The first opening changes nothing in them.

**Not touched:** the 11 commands, `todo.md`, `plan.md`, the context tool.

## The order of the build

1. **Try what nobody has tried,** with an empty panel: it loads from the project's own folder; it opens at once when typed
   while Claude works; the keys work; it comes back after a conversation was shortened. When one fails, the design changes
   before anything else is built.
2. **The orchestrator's panel, filling itself.** Now, Reported and Done in any project, then Next, Later, Drift and I C F.
   Most of it is moved from the local panel, about 460 lines with 9 tests.
3. **Running the work.** The set-up in a new project, the way of working, the brief, the checks, the merge.
4. **The executor.** The six phases with their usual tasks, then the tasks found on the way, then work by hand.
5. **Retire the local panel,** on the person's yes, after one real issue went from its brief to its merge.

The orchestrator comes before the executor because the product owner called it critical, and because most of its panel exists.
The project's own rule for Next waits for #1198, which makes the shelf it stands on.

**Going back:** the panels are new folders. Without them everything else works as before.

## How it is proved

- A test project with one session at work, three open issues and one closed this week: the panel shows all of it with no list
  and no question. This is the case that was blank.
- A second test project that never saw Garura's own notes: the session, told "start #2", opens a session with a brief that
  says to show the design first.
- A recorded run of each command, stopped at each step, gives the executor's tasks as they should be.
- A command run with a panel open leaves the same files as with it closed.

## Open

1. Garura's own project has its tracker setting on files, so the panels would not find its issues. It has to say GitHub before
   step 2 is of use here.
