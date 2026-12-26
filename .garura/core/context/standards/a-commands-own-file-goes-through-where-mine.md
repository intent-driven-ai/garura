---
id: standards/a-commands-own-file-goes-through-where-mine
title: A script names a command's own file with where.mine
conditions:
  part: a script that reads or writes a command's own file inside an issue's folder
evolve_when: The records move to a store that takes writes from several sessions safely.
provenance: learned:1206
seen_on: #1206, #1207
---

# A script names a command's own file with where.mine

## Topic

How a script names the working files, the status and the rollback plan of a command.

## Conditions

- part: a script that reads or writes a command's own file inside an issue's folder

## Recommendation

In Garura, two sessions may work on one issue at the same time, each in another repository. So a command's own file carries the name of the repository, and `where.mine(path, home)` puts it in:

```python
work   = where.mine(os.path.join(places.path("context", issue_dir=issue_dir), "build-work"))
status = where.mine(os.path.join(places.path("checkpoint", issue_dir=issue_dir), "build-work.json"))
# context/build-work@api/   checkpoint/build-work@api.json   evidence/rollback@api.md
```

- Call it when you read the file as well as when you write it. A path that has the name already comes back as it is, and so does every path while home and code are one folder.
- Never write `@<repository>` into a path yourself.
- It knows the files of the commands in `where.IN_ONE`, the executor panel's status and the rollback plan. For a new command that works in one repository, add its name to `IN_ONE`; without that, `mine` gives the path back unchanged.
- The files of the whole issue (`approvals.md`, `grounding-questions.md`, the plan) keep one name. What is kept for each repository, such as its branch, commits and landing, goes through `where.keep` and is read with `where.record`.

## Rationale

One issue may be built in several repositories, by one session for each, and all of them write in the one home. With one working folder and one status file for each command, two sessions would overwrite each other. `test_two_sessions_on_one_issue_never_write_one_file` in `test_apart_promises.py` holds this.

## Evolve when

The records move to a store that takes writes from several sessions safely.

## Provenance

learned from #1206
