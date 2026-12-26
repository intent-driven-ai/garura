---
id: design/overlap-is-told-only-a-dependency-holds-back
title: Tell about an overlap, and hold work back only for a real dependency
conditions:
  part: a script or a page that starts, orders or lands several pieces of work
  work: pieces of work that run at the same time
evolve_when: conflicts between pieces of work that ran at once cost more than the waiting did
provenance: learned:1216
seen_on: #1216
---

# Tell about an overlap, and hold work back only for a real dependency

## Topic

What may stop one piece of work because of another.

## Conditions

- part: a script or a page that starts, orders or lands several pieces of work
- work: pieces of work that run at the same time

## Recommendation

Treat an order of work as a recommendation and never as a turn. Refuse to start or land work only when it is built on code of other work that has not landed; keep which work that is and why, and show both where the person looks, as in "Needs #7 on main: it is built on its code". An overlap in files stops nothing: name the files and the branch that changes them, to the person and in the brief of the new work. Whoever lands second brings the other's work in, resolves the conflicts, has a fresh reviewer read what was resolved, and runs the touched tests again.

## Rationale

The older design refused to start work on files that running work changed, and sent all finished work through one session. ADR 084 records that every piece then waited for that one session, and that holding work back guards against a conflict that may be one line.

## Evolve when

conflicts between pieces of work that ran at once cost more than the waiting did

## Provenance

learned from #1216
