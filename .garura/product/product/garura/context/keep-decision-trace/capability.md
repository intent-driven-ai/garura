# Capability: Keep the trace of each decision and name the ones whose source changed

Serves: bi-31

Each decision an agent makes is kept in its issue with the steps that led to it and the context lines behind each; a check reads every source again [1] [2].

**For:** an agent at work, through a command's script; a person who checks [2] [3].
**Out:** C14, C15, C19 and C20.
**Recommended, not built, approved:** every decision with its trace in a review tool (R55).
**Never:** records a decision on a source that is gone or changed; lets a lookup read a decision as context [1] [4].

## Rules

- A step's source is a tier, a file, its lines and their fingerprint; the record keeps the exact text, its version and up to three lines around it [1] [5].
- Every source is short-term, project or Phoenix context, never the model or the web, a waiting draft or another decision [6] [7].
- A decision is kept once, in its own issue, and never changed; a line that is not whole stops only that issue's records [8] [9].
- A run keeps its decisions only where the evidence setting is full: at deep, unless the project sets it [10] [11].

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Record a decision|script, person|issue, question, answer, who decided, command, the steps, the update it rests on|a decision record|a source is gone: "<tier> context <file> <lines>: the file is not there. Nothing was recorded."; its lines are gone: "<tier> context <file> <lines>: those lines are not there. Nothing was recorded."; a source changed: "<tier> context <file> <lines> no longer says what the decision rested on. Nothing was recorded."; outside its issue: "Short-term path <path> is outside issue <n>."; no such update: "No context update <id>."; the update not written: "Context update <id> is <state>: only an applied update can be what a decision rests on."; its file named by no step: "A decision from context update <id> names its written file, <place>, as the source of a step."; a line not whole: as in List an issue's decisions|
|List an issue's decisions|person, script|issue, a command or none, check or not|the decision records; with check, the problems of a decision|a line not whole: "Short-term context <issue>/<file> line <n> is not a whole decision record (a write cut off, or a hand edit). Fix or remove that line."|
|Say where a section came from|person, script|a section's id|where a section came from|no such id: "Nothing with the id <id> was given in <the issue's folder>."|
|Record a run's decisions|product|what the roles handed in|a decision record for each|no issue: "Not recorded: the work has no issue yet, so what its decisions rest on stays in <file>"; its source changed: "Not recorded: <id>: the source of <id> changed"|
|Count what a role used|product|issue, role, command, ids|what each role used, counted|it cannot be kept: no message, because a run never fails for it|

Messages as the code words them.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/citations.py:6-15
- [2] code: garura:core/components/commands/_shared/handoff.py:1588-1609
- [3] code: garura:core/tools/context/asking.py:16
- [4] code: garura:core/tools/context/context.py:336-348
- [5] document: garura:docs/adr/037-agent-decisions-keep-a-trace-and-the-review-tool-has-five-sections.md:33-35
- [6] code: garura:core/tools/context/contract/v5.json:2046-2052
- [7] test: garura:core/tools/context/test_context.py:1006-1012
- [8] test: garura:core/tools/context/test_context.py:907-917
- [9] code: garura:core/tools/context/citations.py:92-95
- [10] code: garura:core/components/commands/_shared/settings.py:33-35
- [11] document: garura:docs/adr/078-how-much-a-run-checks-and-writes-down-is-a-setting.md:8
