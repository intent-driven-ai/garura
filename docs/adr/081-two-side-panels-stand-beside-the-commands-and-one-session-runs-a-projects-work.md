# ADR 081 — Two Side Panels Stand Beside the Commands, and One Session Runs a Project's Work

**Status:** Accepted — amended in part by [ADR 084](084-an-executor-finishes-its-own-work-and-the-orchestrator-only-orchestrates.md): §4 and §5, what the session that runs the work does
**Date:** 2026-12-24
**Level:** framework
**Decided by:** the product owner, who accepted the proposal · **Decided in:** #1199 (the executor and orchestrator panels)
**Affects:** `core/components/panels/` (new); `/view-orchestrator` (new); `commands/_shared/tracker.py` (one more question); the install for Claude Code and the uninstall; the command standard (rule 13); the component linter
**ICE impact:** None for the 11 commands. `/view-orchestrator` has its own `reference/ice.md`; what `/view-executor` guarantees is in `panels/garura-panels/ice.md`.
**Business intent check:** instance — business intent 25 (a person knows where the work stands) is widened to several sessions, and business intent 36 (one person runs a project's work in several sessions) is new; both are proposed in the model.
**Related:** ADR 039, ADR 079, ADR 080, #1199

## Context

A person who runs a project's work with Garura has several sessions open: one for each piece of work, and one that hands the work out. Nothing showed them where a piece of work stood, or what waited for them, without asking each session. The product owner had built both for one machine: a panel, and a page of instructions that taught a session how to run the work. In a new project the panel was blank and the session did not know its job, because both lived in one project's notes.

## Decision

### 1. A panel only shows

`core/components/panels/garura-panels` is a Claude Code plugin that draws two side panels. It reads what the commands already leave. It writes nothing but its own notes, starts nothing and answers nothing. The commands do not know that it exists, and leave the same files with it open or closed. Nothing is read before a person types one of the two names, and nothing after they close the panel.

### 2. What a panel says rests on the reader that already checks a run

Whether a step of a command is done is asked of `run_check.py`, which checks a run at its end. The panel and that check cannot disagree, and a step a command gains shows with no change to the panel. The six phases, their order and the short names stand in one file, `phases.yaml`.

### 3. The executor belongs to the session that does the work

`/view-executor` shows one issue, or the few of one session, as six phases and their tasks. The plugin registers it itself, so it opens at once, also while Claude works, and costs no turn. It has no `SKILL.md`, because nobody but the panel does anything. When no command does the work, Claude is told once to name the phase and keep its tasks.

### 4. The orchestrator belongs to the session that runs the project's work

`/view-orchestrator` is an ordinary command: it opens the panel and gives its session the way of working. That page ships with the command, so a project that never had one works the same way on its first day. What is particular to a project is asked once and kept in the person's own profile, never in the repository. A session has one of the two parts, never both.

### 5. One session for a group, and the merge stays with the session that started it

A group of issues gets a session of its own that a person can see, with a brief that asks for the design first. What it hands back is checked where it was handed out, on the newest base, before anybody calls it done. That session lands it, on the person's word or on a standing yes for exactly that. `/view-orchestrator` ends when the project is set up. Each later word of the person is a new request, and the command that fits it runs as a run of its own, so no command calls another (ADR 080).

### 6. What the session reads is never a yes

The brief is the first thing a new session reads, and on a public tracker anybody can write an issue. So an issue's text stands in the brief between random marks, as somebody else's words. A stranger's issue starts only after the person has read it. No script reads a permission or a command out of a sentence: a standing yes and a check each have a line of their own in the notes, and a check runs only after the person said yes to its command.

## Consequences

### Positive

- A person sees what waits for them without asking, and comes back to a session after days and finds its tasks.
- A new project is run as well as the one the way of working grew in.
- A project whose tool cannot draw a panel still gets the way of working, the list and the checks.

### Negative / Risks

- The panels exist in Claude Code only, and so do sessions that another session opens. In Codex `/view-orchestrator` keeps the list, writes the briefs, checks and lands; the person starts each session. There is no `/view-executor` there.
- A check runs the branch's code on the person's machine, and nothing holds it in. The session reads the change first; a sandbox would be better, and is not built.
- After a long conversation the way of working is given back only while the panel is open. Who closes it types the command again.
- They stand on Claude Code's plugin interface, which may change. Their tests run in the same repository, and need Claude Code installed.
- The panel reads the commands' folders. A change to what a command leaves shows in the panel's tests, not in the command's.
- `/view-work` and the executor both say what comes next. They ask the same table, so they give the same answer.

## Alternatives Considered

- **Each command writes its own progress for a panel to read**: every command would change, and an agent saying that it is done would stand in place of the proof.
- **One panel for both parts**: the session that does the work needs its tasks, and the one that hands it out needs every session. Together they would show each person mostly what they do not need.
- **A web page or a server**: something to start and keep running beside the session, and one more place to look.
- **The panel starts the work itself**: a click would write outside the machine without a word from the person.

## For the Person Who Accepts This

### Two commands work on no single issue

- **What and where:** the linter asks every command for `reference/run.yaml`, the list of steps that proves a run. Until now only `/view-work` had none.
- **What is wrong, or worth knowing:** `/view-orchestrator` works on no single issue, so there is no run to prove, and the linter would refuse it.
- **Why it matters:** a list of steps written only to please the linter would prove nothing.
- **What this decision does:** the linter and rule 13 of the command standard name the two commands that need no such list.
- **What you decide:** nothing beyond accepting it.

## References

- `.garura/project/issues/1199/specs/design.md`, the design the product owner approved
- #1198, which made the shelf a project's own order for its work stands on
