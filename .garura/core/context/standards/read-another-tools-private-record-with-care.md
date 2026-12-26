---
id: standards/read-another-tools-private-record-with-care
title: Treat another tool's own record as something that may be late, missing or changed
conditions:
  part: a panel or a script that reads files another tool keeps for itself, such as Claude Code's session records
evolve_when: the other tool offers an official way to ask for the same facts
provenance: learned:1216
seen_on: #1216
---

# Treat another tool's own record as something that may be late, missing or changed

## Topic

How to build on files whose form another tool owns.

## Conditions

- part: a panel or a script that reads files another tool keeps for itself, such as Claude Code's session records

## Recommendation

Check the type of each field before using it, and check an id against a strict pattern before it becomes part of a path. Look only in the folders that belong to this project. When the record is not there yet, look again at the next round, up to a fixed number of times, and then stop looking. Keep what never changes, such as an agent's role, so that it is read once. When nothing can be read, leave that line out and let the rest of the panel stand. Name the dependency as a risk in the decision record.

## Rationale

The orchestrator panel finds who reviews now from Claude Code's own session state and agent records. It stops looking for a role after 30 looks and drops the line without failing. ADR 084 names the changing record as a risk: the panel then shows no review, and the work goes on.

## Evolve when

the other tool offers an official way to ask for the same facts

## Provenance

learned from #1216
