# ADR 080 — A Command Never Calls Another Command

**Status:** Accepted — amended in part by [ADR 089](089-learn-work-leaves-the-product-model-alone.md): §2 and §3, for /learn-work
**Date:** 2026-12-24
**Level:** framework
**Decided by:** the product owner, who stated it · **Decided in:** #1198 (`/learn-work` builds the project's context from what was built)
**Amends:** ADR 079 — §1, "a command holds the workflow only": the sub-agents, scripts and tools it uses are now the whole list, and another command is never on it
**Affects:** the `SKILL.md` of the 11 commands; `docs/standards/command-standard.md` (rule 16); `core/components/agents/product-manager.md` and `core/components/agents/lessons-analyst.md`; `/learn-work`, which starts the product manager itself; `/merge-work`, whose review step still breaks this and is owed
**ICE impact:** `learn-work` S19 to S21: the context tool and the product manager say what is worth learning. No other command's guarantees change here.
**Business intent check:** none — how Garura is built; no business intent and no kind changes.
**Related:** ADR 074, ADR 079, #1198

## Context

`/learn-work` had to bring the product model up to date after merged work. The first design had it hand that to `/specify-product`, the command that writes the model. That makes one workflow wait inside another: two stops for the person, two run records, and a person who typed one command and is asked by a second one. It also keeps a second path to the same work, because what `/specify-product` does is done by a sub-agent, the product manager, with the skill that writes the model.

The product owner's words: "commands are basically workflows the work gets done by (sub)agents and that's what a command can use".

## Decision

### 1. What a command may use

A command is a workflow. It may start sub-agents, run scripts, and through them ask the context tool and the tracker. It never calls another command, never runs another command's steps as its own, and never sends the person to another command to finish what it promised itself.

### 2. Work two commands need belongs to a sub-agent

When two commands need the same work, both start the same sub-agent, in its role and with its skill. `/specify-product` and `/learn-work` both start the product manager. A sub-agent's file names each job it does and each command that starts it.

### 3. The one who knows a thing decides about it

What is worth keeping is decided where it is kept. The context tool says whether a lesson belongs in the context, and the product manager whether the model needs a change, each with the reason. The command passes their words on and never judges.

### 4. A command may still name the next one

At its end a command may say which command a person could type next. That is a pointer, not a call.

## Consequences

### Positive

- The person is asked once in a run, by the command they typed.
- Work has one home, the sub-agent and its skill, however many commands need it.
- A command can be read and tested on its own.

### Negative / Risks

- `/merge-work` runs the steps of `/review-work` when a commit has no verdict. That breaks this decision today. It has to start the reviewers itself, through shared scripts; until an issue does that, it stands as an exception that is owed.
- A script that two commands need now sits in one command's folder: `/learn-work` runs the model's check from `/specify-product`'s. Running a script is allowed; where shared scripts live is not settled here.
- A sub-agent that serves two commands has to be told in its brief which job it does, and its limits have to hold for both.

## Alternatives Considered

- **`/learn-work` calls `/specify-product`**: the person who typed one command is stopped by two, and each run waits on the other's record.
- **`/learn-work` only lists what is out of date, and the person types `/specify-product`**: the work it was asked for is left half done, and the model stays wrong until somebody remembers.
- **A command that may call another when it is started as a run of its own, as `/merge-work` does**: it works, and it is the shape that let the chains of version 3 grow.
