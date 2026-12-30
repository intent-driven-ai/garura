# ADR 089 — /learn-work Teaches the Project's Context Only, and Leaves the Product Model Alone

**Status:** Accepted
**Date:** 2026-12-30
**Level:** framework
**Decided by:** the product owner, who said yes to the analysis of the change · **Decided in:** #1271
**Amends:** ADR 080 — §2 and §3, that `/learn-work` starts the product manager and that the product manager says after merged work whether the model needs a change
**Affects:** `/learn-work`, its scripts and its `lessons-analyst`; the `product-manager`, which only `/specify-product` starts now; the request `judge` of the context tool; `tracker.py` in `commands/_shared/`; the side panels of `/view-executor` and `/view-orchestrator`
**ICE impact:** `/learn-work` S1, S2, S13, S15 and S19 say something new, and S10 and S20 go.
**Business intent check:** instance — business intent 47, which `/learn-work` serves.
**Related:** ADR 080, #1198, #1271

## Context

A run of `/learn-work` had two jobs. It drafted lessons for the project's context, and it had a product manager compare the finished work with the product model and change its pages. One changed behaviour was enough to start the second job, and its part filled the page the person had to approve. The lessons suffered. What the product does was offered as a lesson, no lesson showed the code to follow, and the model that judges them seldom saw what the project's own decision records and standards say already.

The product owner accepted that until Argus does it, nobody compares finished work with the product model by itself.

## Decision

1. `/learn-work` teaches the project's context only. It reads no page of the product model, changes none, and starts no product manager. What the product does is no lesson.
2. It still drafts a decision record for a choice that is hard to undo, and the record stays proposed.
3. A lesson rests on the code and the tests that changed, the decision records, the design, the short-term context of the issue, and what reviewers wrote on the pull request. The message of a commit and a page of the docs are no source.
4. Each lesson shows the piece of code of this project to follow, word for word, and a script checks that it stands there.
5. The context tool compares each lesson with the project's accepted decision records and written standards too. What one of them says is already said. A lesson against one is new and says so, because only a page of the project's context can be out of date.
6. Argus will keep the product model up to date with finished work. Until then a person types `/specify-product`.

The rest of ADR 080 stands: a command never calls another command, work two commands need belongs to one sub-agent, and the one who knows a thing decides about it.

## Consequences

### Positive

- The page a person approves holds lessons and decision records, and nothing else to judge.
- A builder is shown the lines to follow, and not only told about them.
- What the project already wrote down is not learned a second time.

### Negative / Risks

- The product model may fall behind the product until somebody runs `/specify-product`. The orchestrator's panel still names this as drift.
- The code a lesson shows may change later. The page then shows old lines until a later lesson takes its place.
- With the code in repositories of its own, only the decision records and standards kept in Garura's home are compared.

## Alternatives Considered

- **Keep both jobs, on two pages**: the person is asked twice, and lessons still wait on the work on the model.
- **`/learn-work` only lists what the model lacks**: the list is the same work without its result, and it takes the place of the lessons on the page.
- **Send the changes to `/specify-product` by script**: a command never calls another one (ADR 080).
