# ADR 090 — /learn-work Finds What the Project's Context Does Not Say Yet, and the Tech Lead Does It

**Status:** Proposed
**Date:** 2027-01-01
**Level:** framework
**Decided by:** the product owner, who approved the new intent of the command and then the change · **Decided in:** #1295
**Amends:** ADR 089 — point 3, that what reviewers wrote on the pull request is a source of a lesson; and its `lessons-analyst`, which the tech lead replaces
**Affects:** `/learn-work`, its intent file, its scripts and its run file; the agent `tech-lead`; the skill `author-lessons`; the request `judge` of the context tool and its contract; `agent_limits.yaml`, the settings and the installer's list of roles
**ICE impact:** `/learn-work` has a new intent file. Its 20 scenarios become two: S1, a new standard or pattern is learned in the right category; S2, the same pattern a second time leaves nothing to learn.
**Business intent check:** instance — business intent 47, which `/learn-work` serves.
**Related:** ADR 080, ADR 089, #1246, #1295

## Context

`/learn-work` had 20 scenarios, and none of them said what the command is for. Its sub-agent drafted without knowing what the project knew already, and was told never to leave a lesson out for that reason. The context tool compared afterwards. One lesson it could not judge stopped the whole run, so work that held something to learn taught nothing (#1246).

The product owner said that the command fails in two ways only: the work holds something to learn and it does not find it, or it puts what it found in the wrong category.

## Decision

1. The tech lead does the work of `/learn-work`, as a sub-agent. Anyone may type the command. The lessons analyst is deleted.
2. It reads three things, in this order: the commits of the issue's work, the issue's short-term context, and the project's context, to find the gaps. It drafts only what is missing there.
3. What people wrote on a pull request is no source of a lesson. The verdicts and the findings a person accepted are read for the UAT sign-off only.
4. The context tool compares a lesson with the project's own context, decision records and written standards, and no longer with Phoenix context.
5. A practice that one issue showed is learned at once, after the person's yes.
6. One lesson that nobody can judge stops no other. The page names it, and it is not written.
7. A person may name a range of issues, beside one issue and a range of commits or pull requests.

The rest of ADR 089 stands: the product model is left alone, each lesson shows its code, and a lesson against a record or a standard is new and says so.

## Consequences

### Positive

- What the command must do can be tested with two runs: one on a new pattern, one on the same pattern again.
- Work that follows what the project knows ends with "nothing to learn", and nobody has to read a page.
- A new practice is known from the first issue that showed it.

### Negative / Risks

- A lesson that Phoenix context says already may be offered to a project that has not learned it. The person can turn it down.
- A practice seen once may be chance. The person who approves it is the only check.
- What only a reviewer's remark said is not learned, unless it reached the issue's notes.

## Alternatives Considered

- **Keep the lessons analyst and only change what it is told**: two agents would hold what one role, the tech lead, knows about how the project is built.
- **Let the tech lead draft all it sees and leave the comparison to the context tool**: that is how it was, and the gaps were never looked for.
- **Keep the wait for a second issue**: a new practice would be missed the first time, which is one of the two ways to fail.
