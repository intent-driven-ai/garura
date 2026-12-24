# ADR 079 — A Command Holds the Workflow, and a Sub-Agent Does the Work of Its Role

**Status:** Accepted — amended in part by [ADR 080](080-a-command-never-calls-another-command.md): §1, the list of what a command uses
**Date:** 2026-12-15
**Level:** framework
**Decided by:** the product owner, who accepted the proposal · **Decided in:** #1108 (sub-agents ask for the context their role needs) and #1119 (the layout under `.garura/`)
**Amends:** ADR 074 — §4, "a command does its own work; a sub-agent only to gather context or keep something unseen": a command holds the workflow, and a sub-agent does the work of its role
**Affects:** the `SKILL.md` and `ice.md` of the 11 commands; the agents in `core/components/agents/` (a `wake` line in each header); `core/config.yaml` (the wake limit and the models of each role); `docs/standards/command-standard.md`; `docs/standards/harness-standard.md` (principle 2); the installer; the run record
**ICE impact:** Each command's `ice.md` keeps its guarantees. Its steps now name the sub-agent that does each one; no scenario is dropped.
**Business intent check:** none — how Garura is built; no business intent and no kind changes.
**Related:** ADR 074, ADR 078, #1108, #1119

## Context

ADR 074 made a command do its own work and start a sub-agent only to gather context or to keep something unseen. The plays of version 3 failed for two reasons: their size, up to 1,160 lines, and their long chains of agents. They did not fail because a sub-agent did the work. A command that writes a design, a plan or a review itself fills its own conversation with all of it, so every later step reads that conversation again.

On 2026-12-15 the product owner decided that a command keeps one job: the workflow.

The model question was measured the same day on `/design-tech`, with the clinic brief at standard depth. In run 2 the tech lead on Opus wrote everything: 17.7 minutes and $5.39. In run 3 the tech lead on Opus wrote an outline and a writer on Sonnet wrote the design from it: 37 minutes and $10.95, and it was not finished, because the work was done twice.

## Decision

### 1. A command holds the workflow only

A command lists the steps, says which sub-agent does each one, says where it stops for a person, and says which script checks the result. It calls no skill and does no work itself. Only the command talks to the person. The word stays "commands".

### 2. A sub-agent does the whole job of its role

A sub-agent asks the context tool for what its role needs, calls the skills and tools it needs, and hands back one thin JSON file. The next step gets that file. When a sub-agent has a question for a person, the question comes back in the JSON. The command asks the person and starts the sub-agent again.

### 3. Each sub-agent says when it is woken

The header of each sub-agent has one line, `wake: always`, `wake: never` or `wake: at <tokens>`. The limit for `at` is a project setting, 600,000 tokens by default.

- A sub-agent in the middle of its job is woken when it is called again. When its context is over the limit, a new one starts from its handoff.
- A sub-agent that handed in finished work is never woken. A new one starts.
- A sub-agent never stops because of its size. It keeps working, and its context is compacted as usual. When it comes back in the middle of its job to ask something, it writes `handoff.md`, its handoff to itself.
- Only JSON and files pass between steps. The chat with the person is never sent to a sub-agent, only what the person decided.
- Each run records, for every sub-agent, its tokens, its size and how many times it was compacted. Averages show which jobs make a sub-agent compact. This is part of the feature Token Economics.

### 4. A higher model thinks, a lower model writes, where the two can be separated

Where writing is thinking, one sub-agent does both. The tech lead writes the design on Opus. A document that follows a template, such as the quality bar and the decision records, is written by a scriber on Sonnet, side by side, after the design. A fix after a check or a review goes only to the document that is wrong. The models of each role are set at install.

### 5. The other ten commands move to this shape

Each is rewritten to hold only its workflow.

## Consequences

### Positive

- A command stays short and readable, because the work lives in the sub-agent of the role.
- The command's conversation stays small. The work of each role is read once, by the sub-agent that does it.
- Independent documents are written side by side.

### Negative / Risks

- Each step now starts a sub-agent, which reads its own context from the start. A step that is too small costs more than it saves.
- A question for a person costs a round trip: the sub-agent hands it back, the command asks, and the sub-agent is started again.
- A wrong `wake` line gives a stale sub-agent that kept too much, or a new one that lost what it knew. The run record shows which.
- ADR 074 and principle 2 of the harness standard now say something different from what ADR 039 §3 and the agents say. Until the other ten commands move, two shapes exist side by side.
- The measurement is one brief at one depth, and may differ on a larger product.

## Alternatives Considered

- **A command that does the work, as ADR 074 stands**: it is the shape that made the plays of version 3 grow, and it fills the command's conversation with work that later steps read again.
- **A fork of the session in place of a sub-agent**: a fork carries everything the session has seen, which is the cost this decision removes, and it exists only in Claude Code.
- **An outline by a higher model and a writer on a lower one, for every document**: measured worse on 2026-12-15 (run 3): 37 minutes and $10.95, unfinished, against 17.7 minutes and $5.39 with one writer on Opus. The split pays only for a document that follows a template.

## For the Person Who Accepts This

### Harness standard principle 2 changes again

- **What and where:** `docs/standards/harness-standard.md`, principle 2, "A command does its own work; a sub-agent gathers the context, or must not see something" (written by ADR 074).
- **What is wrong, or worth knowing:** after this decision the principle is untrue. A command does no work itself, and a sub-agent does more than gather context.
- **Why it matters:** the standard is written for teams to copy, and it would teach the shape this decision removes.
- **What this decision does:** principle 2 becomes "a command holds the workflow, and a sub-agent does the work of its role".
- **What you decide:** nothing beyond accepting the rewrite.

## Work This Creates

- Rewrite `/design-tech` first, then the other ten commands, each to hold only its workflow.
- Add the `wake` line to each agent, and the wake limit and the models of each role to the config.
- Rewrite principle 2 of the harness standard and §4 of the command standard.

## References

- ADR 074, ADR 078
- #1108 (the principles of sub-agents and context) and #1119 (the layout under `.garura/`)
- The `/design-tech` runs of 2026-12-15, clinic brief at standard depth: run 2 and run 3
