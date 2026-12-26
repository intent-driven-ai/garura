---
id: standards/refuse-first-in-a-command-not-yet-converted
title: Land a change to every command in parts, and have the commands not done yet refuse
conditions:
  part: a change to all commands that lands in several pull requests
evolve_when: A change of this size lands in one pull request, or behind a setting that keeps it off until it is whole.
provenance: learned:1206
seen_on: #1206, #1207
---

# Land a change to every command in parts, and have the commands not done yet refuse

## Topic

Practice: how one change reaches all the commands without breaking those that wait for it.

## Conditions

- part: a change to all commands that lands in several pull requests

## Recommendation

In Garura, the work with code in repositories of its own reached the commands in parts. After the first part only `/fix-work`, `/review-work` and `/view-work` could do it, and every other command said so and stopped. For the next change of this kind:

1. **Keep one list of the commands that are done,** as `WORKS_APART` in `_shared/where.py`. The first script of every command asks it before it writes anything: `refused = where.refuse("<command>", home)`. When there is an answer, print it and stop. It reads: "/build-work cannot work yet on code outside the home. Nothing was changed."
2. **Name the scripts still to change in the lint rule,** as `OWED` in `folders.js`. Each pull request takes its own scripts off the list, and none is added.
3. **Test the refusal:** a command that is not on the list is refused in one plain line, and the first script of each command stops and writes nothing (`test_where.py`).
4. **In the last pull request,** empty the owed list and test that every command folder is on the list of those that are done.
5. Change the sentence in `core/config.yaml` that says which commands can do it in the same pull request.

Keep the refusal after the last part: a new command is refused until somebody adds it to the list.

## Rationale

The main branch stayed usable between the parts: a person who set `code:` early was told which command could not do it yet, and no command touched the wrong folder.

## Evolve when

A change of this size lands in one pull request, or behind a setting that keeps it off until it is whole.

## Provenance

learned from #1206
