# ADR 082 — Issues May Live on Another Tracker Than the Pull Requests, and Each Write There Is Seen First

**Status:** Proposed
**Date:** 2026-12-24
**Level:** framework
**Decided by:** the product owner, who approved the design in #1203 · **Decided in:** #1203 (a team keeps its issues in Jira and uses the same Garura commands on them)
**Affects:** `commands/_shared/tracker.py`, `jira_tracker.py`, `jira_text.py`, `issue_id.py`, `settings.py`; `core/config.yaml`; `skills/_shared/sending-to-the-tracker.md`; the scripts and `SKILL.md` of the five commands that write to the tracker
**ICE impact:** `fix-work` S10, `shape-work` S1 and S10, `validate-work` S10, `merge-work` S6, `learn-work` S7: where the tracker shows a write first, nothing is written there before the person saw it and said yes.
**Business intent check:** serves "a team keeps its work where it already tracks it"; the intent does not change.
**Related:** ADR 065 (rule 4, only tools know the tracker), ADR 079, #1023, #1202

## Context

A team may keep its issues in Jira and its pull requests on GitHub or GitLab. One setting said both, and about 33 scripts took an issue for a whole number. The product owner's own rule is that nothing is written to Jira without his yes, and the guard on his machine reads the text of a command: a write inside a script is hidden from it. He asked to sign in with `acli`, with no token of Garura's own.

## Decision

1. **`tracker.issues` names the place of the issues when it is not `tracker.platform`.** Without it nothing changes. `platform` stays the place of the pull requests.
2. **One file knows what an issue's id looks like,** `issue_id.py`: a number, or the key of the project the settings name. No other script assumes either.
3. **Jira is reached through `acli` only,** from one file. Garura never asks for, sees or keeps a token. `acli` serves Jira Cloud, so Data Center is not built.
4. **No script writes to Jira.** The client hands back what would be written, on which site, and the line that writes it. The command shows both, waits for the yes, runs the line in plain sight and runs its script again, which reads what `acli` answered. Only a clear no from Jira lets the same write be offered again; when the answer was lost, the person is told that it may be there. What is prepared and answered stays in the repository's `.git` folder, and a comment counts as this person's only by the id in that answer.
5. **A description in Jira is never rewritten.** The link to a plan is a comment.

## Alternatives

- **Jira's REST API, with a token kept by the machine:** nothing to install and more to ask of Jira, such as which moves are allowed. Turned down by the product owner: no tokens.
- **One yes for a whole run:** fewer questions. Turned down by the product owner: each write waits for its own.

## Consequences

- A merge on such a project asks a person's tool twice, for the comment and for the move.
- Without `acli` naming the allowed moves, the state for done is a setting, and a workflow that refuses the move leaves the issue open, with one line that says so.
- Atlassian plans to retire `acli` and names no date. The switch to its successor changes one file and the lines a person's rules look for.
- Azure DevOps or Linear need a client file of their own, beside this one, and a line in the settings.
