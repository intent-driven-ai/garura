# Feature: Stop on a file that looks like a secret

Serves: bi-20   ·   Stage: confirmed - 2026-12-21

## Intent
A file that looks like a secret or an environment file stops the run with nothing committed, and what it holds is never shown.

## Context
- Who: the product, a script, before every commit the command makes [1].
- Depends on: none.
- Read first: bi-20.
- Out of scope: a secret the last commit already holds.

## Expectation
- What the person sees and enters: the file, why it looks like a secret, and to move it out or ignore it, then run again [2] [3].
- When it is refused:
  - Commit the work left > a secret
  - Keep the record > a secret
- What the product keeps: nothing of the file.
- What it sends: nothing.
- Rules:
  - By name: an environment file, a key, a credentials or secrets file; an example file is no alarm [1] (proven by [4] [5]).
  - By words: a private key, a provider's key, a password in an address, a value beside a name ending in password, secret, token or key; a placeholder or empty value is none [1] (proven by [4]).
  - Words the last commit holds are no news; a deleted file may land [1] (proven by [6] [7]).
- Acceptance criteria:
  - Given an uncommitted environment file, when sorted, then the run stops with nothing committed [3] (proven by [8])
  - Given an example environment file, when sorted, then it is no alarm [1] (proven by [5])
  - Given a run record that holds a key, when kept, then it is not committed [9] (proven by [10])
  - Must never: what a secret holds is shown [1] (proven by [11])
  - Must never: a file that looks like a secret is committed [3] (proven by [12])
- Example: prod.env is left in #42's tree: "prod.env looks like a secret: its name is the name of a secret or an environment file"; nothing is committed.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/secret_check.py:2-20
- [2] code: garura:core/components/commands/_shared/secret_check.py:118-121
- [3] code: garura:core/components/commands/merge-work/SKILL.md:29-31
- [4] test: garura:core/components/commands/_shared/test_secret_check.py:53-56
- [5] test: garura:core/components/commands/_shared/test_secret_check.py:57-60
- [6] test: garura:core/components/commands/_shared/test_secret_check.py:61-76
- [7] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:126-131
- [8] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:98-112
- [9] code: garura:core/components/commands/merge-work/scripts/merge_run.py:459-461
- [10] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:941-949
- [11] test: garura:core/components/commands/_shared/test_secret_check.py:77-95
- [12] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:251-267
