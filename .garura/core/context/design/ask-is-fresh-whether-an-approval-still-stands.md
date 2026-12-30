---
id: design/ask-is-fresh-whether-an-approval-still-stands
title: Ask review_record.is_fresh whether an approval still stands
conditions:
  part: a script that reads a review verdict, or that commits something after one
evolve_when: An approval is kept by the host against the exact content that was reviewed.
provenance: learned:1198
seen_on: #1198
---

# Ask review_record.is_fresh whether an approval still stands

## Topic

Which commits may follow a review without ending its approval, and who decides that.

## Conditions

- part: a script that reads a review verdict, or that commits something after one

## Recommendation

One function decides it for every command: `is_fresh` in `core/components/commands/_shared/review_record.py`. Do not compare the verdict's commit with the head yourself.

```python
import review_record as rr
fresh, why = rr.is_fresh(read, verdict_sha, head_sha, rr.base_ref(read, base, remote))
```

- `read` takes the arguments of one git call and gives (exit code, text).
- **Always give the base,** through `rr.base_ref`. Without it the function cannot tell this change's changelog line from another change's, so `/view-work` and `/merge-work` would answer differently.
- **After a person's yes to the merge, give `line=False`:** the page showed the changelog line, so not even that line may change. `ready_check.verdict_is_fresh` passes both on.

Only three things may follow a verdict: merges of the base, commits that hold nothing but run records of an issue, and this change's own one line under Unreleased. So:

- A step that writes any other file runs before the review, as `changelog.py line` does in `/merge-work`.
- A commit of run records holds nothing else. One other file in it ends the approval.
- To let one more kind of commit follow, change `is_fresh` alone, and say exactly what such a commit may hold, as `changelog_parts.own_line_only` does. Test the near misses: another entry changed, free text, a link in the place of the file, a second line.

## Rationale

The first version kept the approval when a later commit touched other entries, free text or a link in the changelog. A change now has one entry, and an approval ends when a second one stands there that the base does not hold.

## Evolve when

An approval is kept by the host against the exact content that was reviewed.

## Provenance

learned from #1198
