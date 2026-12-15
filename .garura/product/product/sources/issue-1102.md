# #1102 Argus: a person reads and edits a command's promises and its steps side by side

## What is wanted

A person who looks after Garura's commands opens Argus and sees, for one command, what it promises (`ice.md`) beside the steps it takes (`SKILL.md`). They read it, comment on it, and change it there.

## Why

A command's promises and its steps are two files that must agree. Today a person opens both in an editor and compares them by hand.

## What must be true when it is done

- Each promise (scenario) is shown next to the step that keeps it and the test that checks it, and one with no step or no test stands out.
- A person can comment on a promise or a step, and edit either one.
- An edit to a promise asks for the step and the test that go with it. The command's own check runs, and its result is shown before anything is saved.
- A change is saved as a normal change to the repository: a branch, a review and a merge. Argus never writes to `main`.

## When

Later. Recorded on the product owner's word, 2026-12-14. It belongs to Argus, beside #1085 (a person answers everything Garura asks them, one card at a time), and is not one of its parts.


