---
id: design/compare-what-a-sub-agent-changed-with-a-list-made-before
title: Check what a sub-agent changed. Do not take its word for it.
conditions:
  part: a command that lets a sub-agent change files after a person approved the change
evolve_when: A sub-agent can write only where the person's yes allows, by a limit the coding tool itself enforces.
provenance: learned:1198
seen_on: #1198
---

# Check what a sub-agent changed. Do not take its word for it.

## Topic

How a command knows that a sub-agent changed what the person approved, and nothing else.

## Conditions

- part: a command that lets a sub-agent change files after a person approved the change

## Recommendation

`lessons.py` of `/learn-work` does this when the product manager changes the product model. Copy the order from its function `model`:

1. **Before the sub-agent starts, once in a run,** keep a list of every file it could touch, each with a fingerprint. `model_files(run, folder)` makes it from `git ls-files --cached --others --exclude-standard` and the disk, so a new file that git does not track yet counts, and a link counts as a link. It is kept in `model-before.json`, and a second start of the sub-agent does not make it again.
2. **Start the sub-agent** with a file that holds the approved changes, a line for each.
3. **When it hands in, make the list again and compare,** as `what_changed` does. Do not use the files the sub-agent names in its answer. Work out from the approved page which files may differ. A file that must follow, such as the index, is named in that list by the script.
4. **Anything else that changed stops the run.** Name it to the person, confirm nothing and commit nothing. Do not put it back by script.
5. **Look for what is missing too:** an approved feature that is not there, under the name the person read, is an error.
6. Only then mark a new part as confirmed (`set_stage.py`), and only the parts that the page named.

A file that many parts share, such as the list of assumptions, needs a finer rule: an entry in it may change only when no page outside the approved ones names it (`not_of_the_parts`).

In general: what a sub-agent says it did is a claim. A script reads what it did from git and the disk.

## Rationale

Three reviews with fresh eyes looked at what the yes writes. They found that a new feature or page nobody approved was marked as confirmed.

## Evolve when

A sub-agent can write only where the person's yes allows, by a limit the coding tool itself enforces.

## Provenance

learned from #1198
