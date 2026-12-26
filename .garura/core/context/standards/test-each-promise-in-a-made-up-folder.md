---
id: standards/test-each-promise-in-a-made-up-folder
title: Test each promise of a script in a made-up folder, and keep the full runs few
conditions:
  part: a test of a script of a Garura command
evolve_when: A full run is as quick to write and to run as a test of one promise.
provenance: learned:1206
seen_on: #1206, #1207
---

# Test each promise of a script in a made-up folder, and keep the full runs few

## Topic

Practice: how the scripts of the commands are tested.

## Conditions

- part: a test of a script of a Garura command

## Recommendation

In Garura, the work with code in other repositories is tested in two files under `core/components/commands/_shared/`. Do the same for a new script:

- **One small test for each promise,** as in `test_apart_promises.py`. The home is a temporary folder with a config, a plan, a task list and the session's record, written by `setUp`. Nothing asks git or a host: replace the one function that would (`mock.patch.object(where, "_check_team", ...)`). Call the script's function and check the one thing that would go wrong without the promise. The test's name is the promise: `test_two_sessions_on_one_issue_never_write_one_file`.
- **A few full runs,** all in one file, `test_code_apart.py`: a home, real clones, and a made-up host program that keeps its requests in a file. Each step is the command's own script, started as the command starts it. Add a run only for what shows when several scripts work one after the other.

Put a new promise in the first file. Give every test its own temporary folder and its own `HOME`, so that the files can run side by side.

## Rationale

The small tests were added with the last part of this work, after the full runs were there. They check in one call what a session is promised: its own files, its own tasks, its own test command, and an issue that closes only after the last repository.

## Evolve when

A full run is as quick to write and to run as a test of one promise.

## Provenance

learned from #1206
