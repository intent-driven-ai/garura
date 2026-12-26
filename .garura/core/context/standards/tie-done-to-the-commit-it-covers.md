---
id: work-intelligence/tie-done-to-the-commit-it-covers
title: Tie a kept "done" to the commit it covers
conditions:
  part: a kept state such as landed, approved, checked or signed off
  situation: more commits can follow
evolve_when: The state is always worked out from the host and git, and none is kept.
provenance: learned:1206
seen_on: #1206, #1207
---

# Tie a kept "done" to the commit it covers

## Topic

What to check when work that is kept as done can still go on.

## Conditions

- part: a kept state such as landed, approved, checked or signed off
- situation: more commits can follow

## Recommendation

In Garura, a landing that was kept for an issue still counted after more work was done on it. `where.keep` now ties it to the commit, and any other kept state (reviewed, checked, signed off) needs the same:

1. Keep the commit with the state: `where.keep(place, landed={"merge": merge, "head": head})`.
2. When a commit comes that the record does not hold yet, the state no longer holds. `where.keep(place, commits=[...])` moves the old landing to `landed_before`, and `where.waits` names the repository again.
3. Never answer "is it done?" from a flag, a tick or a date alone. Compare the commit that was kept with the newest one of the work.

Before the review, test three cases: a commit after the state opens the work again; the same commit reported twice does not; and a branch with commits that did not land is not deleted when its copy goes. `test_work_after_a_landing_waits_again` in `test_where.py` is the example.

## Rationale

In #1206 the first part let an old landing count for the work that came after it, so an issue could look finished while new commits waited. The next part had to correct it. The person who runs this work saw the same mistake in #1199.

## Evolve when

The state is always worked out from the host and git, and none is kept.

## Provenance

learned from #1206
