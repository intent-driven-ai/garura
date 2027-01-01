---
id: work-intelligence/test-taking-back-twice-and-beside-older-work
title: Before a review, a script that takes a change back is tested with a second refusal, with older work not committed yet, and with a yes that fails.
conditions:
  part: a script that puts files back as they were, or takes part of a change out
evolve_when: One shared script takes changes back for every command, with these tests of its own.
provenance: learned:1283
seen_on: #1247, #1282, #1283
---

# Before a review, a script that takes a change back is tested with a second refusal, with older work not committed yet, and with a yes that fails.

## Topic

Which cases to test when a script takes something back.

## Conditions

Any script that undoes part of a change after a person refused it.

## Recommendation

In Garura, `refuse` and `put_back` in `core/components/commands/specify-product/scripts/features.py` take a refused feature back. Their tests in `test_last_page.py` show the cases that one clean run does not reach. Write these before the review:

1. **Older work that is not committed.** An earlier run left a page changed and no commit holds it. Taking the new change back must bring that text back, not the text of the last commit. `keep_before` keeps a copy at the start of the run for this.
2. **A second refusal.** The person refuses one thing, then another on the next page. What the first one left must still stand.
3. **A yes that cannot be recorded.** The script puts back what it had written already, so that the next try starts from the same place.
4. **Somebody changes the part again after the refusal.** It must still say what the person left it at.

In general: whoever takes something back has to ask first what else lies in the same file, and whose it is.

The code to follow, in `core/components/commands/specify-product/scripts/features.py`:

```
    said = run_check.record_stop(run, words)
    if "stop" not in said:
        write_json(kept, last)
        return said
```

## Rationale

The first version passed its tests. Reviewers then found that a refusal could lose earlier work, and two refusals in a row had faults of their own.

## Evolve when

One shared script takes changes back for every command, with these tests of its own.

## Provenance

learned from #1283
