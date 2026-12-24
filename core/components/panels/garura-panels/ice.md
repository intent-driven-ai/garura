# view-executor: intent, context, expectation

`/view-executor` is the panel's own command: Claude Code opens it at once, also while Claude works, and it costs no turn. So it has
no `SKILL.md`, and this file says what it must do. What `/view-orchestrator` must do is in that command's own `reference/ice.md`.

## Intent

Goal: a person sees, in the session that does the work, where the issue stands: its phase, its tasks, and what waits for them.

Limits:
- The panel only watches. It starts no command, answers no question and writes nothing but its own notes.
- No command knows that it is there, and none leaves other files because of it.
- Every state rests on proof: a file, a yes, a commit or the pull request, never on an agent saying that it is done.
- What it shows never reaches an agent.

Fails if:
- it is blank, or asks for something to be set up first;
- a half-written page counts as done;
- anything is read before it was typed, or after it was closed.

## Context

- Who opens it: the person whose session does the work of one issue or of a group.
- What it reads: each command's `reference/run.yaml` and what it left, through the reader that checks a run at its end; the plan and
  the task list; the approvals; the tracker, once a minute; the session's own agents and task list.
- What it writes: `checkpoint/executor.json` of the issue, in the project's main folder, which git ignores.

## Expectation

- Scenario: X1 — before /view-executor is typed nothing is read or written
- Scenario: X2 — a command leaves the same files whether the panel is open or not
- Scenario: X3 — with no issue it says so and how to give one, shows the session's own work, and keeps nothing
- Scenario: X4 — a typed command shows in its phase within two seconds
- Scenario: X5 — a bug skips Spec and Design, starts in Code, and names /fix-work
- Scenario: X6 — the next command is that of the next phase until there is a plan, and from then on the one /view-work names
- Scenario: X7 — at light no task shows that light leaves out
- Scenario: X8 — a page that waits is blocked by the person, with its question, and holds the later tasks of its command
- Scenario: X9 — a half-written page is in progress until its agent handed it in
- Scenario: X10 — when the spec changes after the design or the plan was approved, those say "check again"
- Scenario: X11 — a merged pull request ends Code, and a checkpoint nobody ticked is named
- Scenario: X12 — a design that waits on open areas names them
- Scenario: X13 — a step a command gained shows in its own words, with no change to the panel
- Scenario: X14 — opened the first time on an approved spec, Product and Spec are done and the usual tasks of Design are planned
- Scenario: X15 — a plan shows how many of its tasks are done, what is left by size, and where the one being built stands
- Scenario: X16 — a finding of the review that must be fixed is a task
- Scenario: X17 — the hidden eval is never opened; only that it was written and that it passed shows
- Scenario: X18 — work no command does shows as the tasks Claude wrote down, in the phase Claude named, also when they are finished
- Scenario: X19 — opened again, its tasks and times are still there, also when the worktree is gone
- Scenario: X20 — a bug that is designed by hand shows in Design, not in Code
- Scenario: X21 — the phase the person names stays until a command typed later says otherwise
- Scenario: X22 — several issues of one session are listed, each with its phase and count
- Scenario: X23 — an issue the tracker does not have is said, with the setting, and keeps nothing
- Scenario: X24 — Enter opens a phase and then a task, and Left, Backspace or Esc goes back one level each time
- Scenario: X25 — the panel stays where the person is when the work moves on, and its top line says so
- Scenario: X26 — Enter on the next command puts it in an empty prompt, unsent, and leaves a prompt that holds text alone
- Scenario: X27 — a closed panel reads no more, and catches up when it is opened again
- Scenario: X28 — a session has the executor panel or the orchestrator panel, never both
- Scenario: X29 — Claude is told once to name the phase and keep its tasks, and never while a command does the work
- Scenario: X30 — a review the session started itself, with no command, is a task with who reviews and for how long, and done when it ended
