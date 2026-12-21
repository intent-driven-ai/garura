# Capability: Trust that each run did every step, and that each agent saw only what it may

Serves: bi-33, bi-10, bi-11

Agents work out of sight, so nothing is taken on their word [1]. At a run's end a script checks, from its files and the session's record, that every step left its result in order, that your stop was answered in your words on the page you saw, and that every agent was given and opened only what it may [2]. If anything is missing, the run closes as incomplete and says what [3]. What it used and cost is kept [4].

**For:** a person who relies on the work (A8); the command's scripts [1] [2].
**Out:** asking and recording a stop (C18); the depth and evidence settings (C20); what the context tool gives a role (C14); a run's decisions (C16).
**Recommended, not built, open:** record the effort each step ran on (R60).
**Never:** closes a run as done with a step missing or out of order, a leak or a stop not answered; says no agent overstepped, or closes as done, when that was not checked (Q22) [3] [5] [14].

## Rules

- Evidence off: nothing checked, no record; summary: one short record and one check; full: a status after each step, the whole record, every step proved [6] [7].
- Each command but /view-work has its own list of steps, and every agent it starts has limits [8].
- A file a script opens by itself, or a path in a shell variable, is not seen by its name [9].

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Start a run|the command|the command, the issue, a depth or none|a run of a command [2]|none|
|Write an agent's brief|the command|agent, job, inputs, words|the brief and its label [10]|an input it never receives: "No brief was written: <path> (<agent> never receives <what>)"; a folder holding one: "No brief was written: <path> (the folder holds <file>, and <agent> never receives <what>)"; words naming one: "No brief was written: <path> (the words name it, and <agent> never receives <what>)"; an input not there: "No brief was written: <path> (it does not exist)"|
|Hand in an agent's work|an agent at work|the form|the form taken [11]|it does not fit: "It was not taken: <what is wrong>. What you handed in is kept in <file>: change only what is wrong there, and run the same command with --form <file> and no standard input."|
|Leave out an optional step|the command|the step, why|the step left out [12]|not optional: "<step> is not an optional step of <command>; do it."; no reason: "Say why the step was left out."|
|Check the run|the command|the issue, a summary or record|the run check's result [3] [7]|never started: "The run is incomplete. It was never started with run_check.py start, so nothing shows what it did."; no summary or too long: "Say with --summary, in at most 100 words, what the run did, decided and left open (it has <n>). Nothing was checked yet."; a summary at full: "Evidence is full for this run: write the whole run record and name it with --record. Nothing was checked yet."; something missing: "The run is incomplete. <each thing missing>."|
|Keep what a run used|the product|nothing|what a run used [13]|the record cannot be read: no message, because a run never fails for want of these numbers|

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:README.md:56-61
- [2] code: garura:core/components/commands/_shared/run_check.py:58-71
- [3] code: garura:core/components/commands/_shared/run_check.py:1116-1123
- [4] code: garura:core/components/commands/_shared/usage.py:1-9
- [5] code: garura:core/components/commands/_shared/run_check.py:1126-1129
- [6] code: garura:core/config.yaml:58-66
- [7] code: garura:core/components/commands/_shared/run_check.py:1190-1203
- [8] test: garura:core/components/commands/_shared/test_manifest_support.py:946-958
- [9] code: garura:core/components/commands/_shared/session_reads.py:18-20
- [10] code: garura:core/components/commands/_shared/agent_brief.py:344-363
- [11] code: garura:core/components/commands/_shared/handoff.py:886-887
- [12] code: garura:core/components/commands/_shared/run_check.py:597-607
- [13] code: garura:core/components/commands/_shared/usage.py:173-181
- [14] person: statement-2026-12-21-c20.md:1
