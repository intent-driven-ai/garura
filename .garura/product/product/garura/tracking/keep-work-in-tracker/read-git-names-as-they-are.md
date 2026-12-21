# Feature: Read every changed file's name from git as it is

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
Every command that reads which files a change holds sees each name exactly, with spaces or letters of any alphabet, whatever the person's own git settings say, so no changed file is missed.

## Context
- Who: the product, for the quality guard, /fix-work, /review-work, /merge-work's rollback plan and the run records (A10) [1].
- Depends on: A10.
- Read first: bi-35.
- Out of scope: what each command does with the files (C5 to C8, C19).

## Expectation
- What the person sees and enters: nothing.
- When it is refused: never.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - A list of names is asked for with each name ended by a null, never one per line [1] [2].
  - A change read line by line is asked for with names unquoted and the usual a/ and b/ prefixes, whatever the person set [1].
- Acceptance criteria:
  - Given "src/café au lait.py" changed, a Japanese-named test deleted and a new file, with the person's setting that drops a diff's prefixes, when the quality guard reads the change, then it sees all three, the test as deleted [1] (proven by [3])
  - Given the same change, when /fix-work and an agent's brief read it, then each names the three files and their states [2] (proven by [4])
  - Given a committed change to that file, when the rollback plan and the reviewers read it, then they see its added and removed lines [1] (proven by [5])
  - Must never: a file whose name has a space or a letter outside English goes unseen [1] (proven by [3] [4])
  - Must never: a run record with such a name is counted as other work [1] (proven by [6])
- Example: a builder adds "tests/test_日本.py"; /fix-work's check of its commit names it among the fix's files.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/git_plain.py:1-11
- [2] code: garura:core/components/commands/fix-work/scripts/fix_common.py:68-70
- [3] test: garura:core/components/commands/_shared/test_git_names.py:60-65
- [4] test: garura:core/components/commands/_shared/test_git_names.py:67-81
- [5] test: garura:core/components/commands/_shared/test_git_names.py:83-94
- [6] test: garura:core/components/commands/_shared/test_git_names.py:96-100
