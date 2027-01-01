---
id: design/an-approval-page-holds-every-item-whole
title: A script that makes a page for approval puts every item on it, whole. It takes the open questions from `open_part`.
conditions:
  part: a script that makes a page a person approves
evolve_when: A page is shown in a tool where a person can open and close its parts.
provenance: learned:1247
seen_on: #1247, #1282
---

# A script that makes a page for approval puts every item on it, whole. It takes the open questions from `open_part`.

## Topic

How a script makes the page that a person approves at a stop.

## Conditions

Any script that writes a `stop-draft.md`, such as the `page` call of a command's own script.

## Recommendation

In Garura, `page` in `core/components/commands/review-work/scripts/review_run.py` is the example to copy. Build the page of another command the same way:

1. **List every item, and sort in place of cutting.** `found(review)` in that file shows all findings, the worst first. Never keep only the first few, never write "and 5 more", and never cut a text at a number of words.
2. **Take the open questions from one call:** `stop_page.open_part(stop_page.default_questions("<command>", issue_dir))`. It writes each open question in full, with its proposed answer, or "None.". Do not list only their numbers.
3. **Give what may name a file a part of its own,** such as "What the reviewers found". The check refuses a file's name under "What you approve".
4. **Write the draft to `stop-draft.md`** in the run's folder, and let `stop_page.py` check it and keep it.

In general: a long page is made easier by its order and its words, never by leaving something out. What the yes covers stands on the page.

The code to follow, in `core/components/commands/review-work/scripts/review_run.py`:

```
    order = {s: n for n, s in enumerate(WORST_FIRST)}
    out = ["- %s (%s): %s." % (f.get("id", "?"), ", ".join([f["severity"]] + ([f["criterion"]] if f.get("criterion") else [])),
                               stop_page.literal(" ".join(f["what"].split()).rstrip(".")))
           for f in sorted(review["findings"], key=lambda f: order.get(f["severity"], len(order)))]
```

## Rationale

The pages had limits of words. Scripts met them by dropping signs of a rollback, findings and capabilities from the page, and the person approved what they had not read.

## Evolve when

A page is shown in a tool where a person can open and close its parts.

## Provenance

learned from #1247
