# Capability: See one issue's phases and tasks, in the executor panel

Serves: bi-48

A person whose session works on an issue types /view-executor. A side panel shows which of six phases the work is in and where each task of it stands, whether a command or plain words do the work [1] [2].

**Built and confirmed** (R80) [19].
**The six phases:** Product, Spec, Design, Code, Validate, Run [3].
**For:** the person whose session does the work (A14).
**Out:** other sessions, which the orchestrator panel shows [4] [5]; doing the work, which the commands do.
**It only shows:** it changes nothing of the work, no task list, plan or command's file, nothing in the tracker [6]; it writes only its notes [17].
**Never:** starts a command or answers for the person; opens the hidden eval or shows what it holds [6]; stops a person: a skipped phase shows as skipped and the work goes on [7].

## Rules

- Until the person types the command, the panel reads, writes and tells the agent nothing; once closed, all of it stops [8].
- Every command runs as today and leaves the same files, with the panel open or closed [9] [10].
- The panel only watches what is there: the session's conversation, each command's own step list, the files the commands leave, the plan and the task list, and the tracker [11]. It looks every 2 seconds, and at the tracker once a minute [12].
- The panel finds issues only through Garura's one tracker client, which holds the project's setting [18].
- It reads the folder the session works in, also a worktree it moved into [13].
- What it shows never reaches an agent, so the walls between the roles stand [14].
- The install lays the panel beside the commands; where the coding tool cannot show it, none [15].
- What could not be read shows as not read, never guessed (A18).

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Open the executor panel|person|an issue number, or nothing|the panel, on its one issue's phases or its several issues' list [18]; with no issue, this session's work under "No issue yet. Work starts with an issue. Give its number: /view-executor #14" [16]|the session has the orchestrator panel: "This session has the orchestrator panel. Type /view-executor in the session that does the work."|
|Name the phase of the work|person|one of the six phases|the panel on that phase|not a phase: "Name one of the six phases: Product, Spec, Design, Code, Validate or Run."|
|Set up an issue|product|the issue, what earlier commands left|each phase's state, its tasks|the phase is not clear: no message, because the agent is asked to name it; the issue is not found: "#<n> was not found in <where this project keeps its issues>. To look elsewhere, change tracker.platform in Garura's settings."|
|Show the tasks|product|the step lists, the files, the tracker|each task with its state|none|
|Ask the agent to keep its tasks|product|one short note|the phase and its tasks|a command does the work: no message, because the agent gets no note then|
|Open a line|person|an issue, a phase or a task|what it holds|none|
|Put the next command in the prompt|person|the next command's line|the command, not sent|the prompt holds text: no message, because the text is left alone|

## Sources
- [1] person: statement-2026-12-24.md:1
- [2] document: view-executor-definition-and-design.md:16-18
- [3] document: view-executor-definition-and-design.md:88-94
- [4] document: view-executor-definition-and-design.md:30
- [5] document: view-executor-definition-and-design.md:539-544
- [6] document: view-executor-definition-and-design.md:362-364
- [7] document: view-executor-definition-and-design.md:33
- [8] document: view-executor-definition-and-design.md:25-26
- [9] document: view-executor-definition-and-design.md:27
- [10] document: view-executor-definition-and-design.md:335
- [11] document: view-executor-definition-and-design.md:238-246
- [12] document: view-executor-definition-and-design.md:252-253
- [13] document: view-executor-definition-and-design.md:254-255
- [14] document: view-executor-definition-and-design.md:256-257
- [15] document: view-executor-definition-and-design.md:286-287
- [16] document: view-executor-definition-and-design.md:49, 58, 126-132
- [17] person: statement-2026-12-24-panels.md:1
- [18] person: interview-2026-12-24.md:1
- [19] person: statement-2026-12-28-confirmed.md:3-13
