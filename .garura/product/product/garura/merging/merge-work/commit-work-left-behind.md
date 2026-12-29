# Feature: Commit everything that belongs to the work

Serves: bi-45   ·   Stage: confirmed - 2026-12-28

## Intent
Before the review and the merge, every uncommitted file of the work goes into a commit of its kind, a file nobody can place is the person's to decide, once, and a file that looks like a secret stops the run, so nothing of the work stays behind and nothing foreign lands [1] [2] [3].

## Context
- Who: the product, a script, as a run of /merge-work starts and before every commit it makes [2] [4]; a developer or a tech lead says in their own words what happens to a file nobody can place [5].
- Depends on: none.
- Read first: bi-45; the capability's rules.
- Out of scope: a secret the last commit already holds; the review [6]; what the review finds.

## Expectation
- What the person sees and enters:
  - Nothing when all is committed; else the commits made [2].
  - For each file nobody can place, one paragraph, with no limit of words [7]: what it is, the proposal and why, and what to type: commit it, leave it out, or ignore it [5] (proven by [8]).
  - For a file that looks like a secret: the file, why it looks like one, and to move it out or ignore it, then run again [9] [3].
  - At the end, for a file that was left out: nothing when it came back; else which file stayed as it is now and where their copy is [10] [11].
  - R26, approved and not built yet: when a push holds a protected reference, a message that names each file and line [12].
- When it is refused:
  - Commit the work left > on the base
  - Commit the work left > a secret
  - Commit the work left > not clean
  - Answer about the files > vague
  - Give back what was left out > changed meanwhile
  - Keep the record > a secret
- What the product keeps:
  - Each file left, as DATA.md names it, and one commit for each group [13].
  - Each unplaced file's state, proposal and what it rests on, and the person's words [14] [15].
  - A copy of each file set aside, with its state and the commit it was at [16]. Nothing of a file that looks like a secret.
  - R26, approved and not built yet: the list of protected names, kept outside the repository, as DATA.md names it [17] [18].
- What it sends:
  - Nothing; it pushes nothing [19].
  - R26, approved and not built yet: a push the product makes, only when nothing is found in it [12].
- Rules:

  **The files of the work**
  - A file is the work's when the plan names it, the branch changed it, it tests either, or it is the model, the screens, the design, the issue's plan, the changelog or the issue's records [13] (proven by [20]).
  - Groups land in order: documents, plan, each task's code and tests named after the task, records [21] (proven by [22]).
  - Only each group's files are staged, with no attribution [19] (proven by [22]).
  - A run's own working files are never committed [23].

  **A file nobody can place**
  - The proposal is "ignore" for a name a tool makes, "commit" beside a file the work changes, else "leave out" [24] (proven by [25]).
  - Commit it lands the file with the work, reviewed; leave it out sets it aside until the end; ignore it adds it to the ignore list [5].
  - With the stop off nobody is asked; all are left out and named [5] (proven by [26]).
  - A file answered about in this run is not asked about again [27] (proven by [28]).

  **A file the person left out**
  - The files come back at the end of every run, also one that stopped on the review's findings or on an error [29].
  - A file that changed meanwhile, by the merge or by the person, is not written over; it and its copy both stay [10] (proven by [30] [31]).
  - A run that broke off gives its files back when the next run starts [32] (proven by [33]).
  - Setting a file aside twice loses neither copy [34] (proven by [35]).
  - After the merge the tree is clean, apart from what the person left out [36].

  **A file that looks like a secret**
  - By name: an environment file, a key, a credentials or secrets file; an example file is no alarm [4] (proven by [37] [38]).
  - By words: a private key, a provider's key, a password in an address, a value beside a name ending in password, secret, token or key; a placeholder or empty value is none [4] (proven by [37]).
  - Words the last commit holds are no news; a deleted file may land [4] (proven by [39] [40]).

  **Client, company and personal references in a push**
  - R26, approved and not built yet: Every push the product makes is scanned first, its records too [17] [18].
  - R26, approved and not built yet: It looks for a protected name, a person's own email or user name, and a home-folder path [17].
  - R26, approved and not built yet: A found reference stops the push; it is never only a warning [18].
  - R26, approved and not built yet: Paths in the product's records are relative to the repository's root [17] [18].
  - R26: Today only a secret is looked for before a commit [4].
- Acceptance criteria:

  **The files of the work**
  - Given nothing uncommitted, when the run starts, then nothing is said [2] (proven by [41])
  - Given a changed file the plan names for task 2, when committed, then it is in task 2's commit [13] (proven by [20])
  - Given the plan and a product page changed, when committed, then they are two commits [21] (proven by [22])
  - Must never: a file nobody placed is committed without the person's word [42] (proven by [26])
  - Must never: uncommitted files on the base are committed [43] (proven by [44])

  **A file nobody can place**
  - Given a new file beside one the work changes, when sorted, then commit is proposed with that reason [24] (proven by [25])
  - Given "leave it out", when done, then the file is set aside and the tree is clean [5] (proven by [45])
  - Must never: "sounds good" decides a file [5] (not proven by a test)
  - Must never: with the stop off, a file nobody placed is committed [5] (proven by [26])

  **A file the person left out**
  - Given a file left out, when the run ends, then it is back as it was [10] (proven by [45])
  - Given a run that broke off, when the next run starts, then the files are back [32] (proven by [33])
  - Must never: a file the merge changed is written over by its copy [10] (proven by [30])
  - Must never: a copy is lost when a file is set aside twice [34] (proven by [35])

  **A file that looks like a secret**
  - Given an uncommitted environment file, when sorted, then the run stops with nothing committed [3] (proven by [46])
  - Given an example environment file, when sorted, then it is no alarm [4] (proven by [38])
  - Given a run record that holds a key, when kept, then it is not committed [47] (proven by [48])
  - Must never: what a secret holds is shown [4] (proven by [49])
  - Must never: a file that looks like a secret is committed [3] (proven by [50])

  **Client, company and personal references in a push**
  - R26, approved and not built yet: Given a commit that adds a protected name to a review record, when it is pushed, then the push stops and nothing reaches the code host [51] (not proven by a test)
  - R26, approved and not built yet: Given a run record that holds a home-folder path, when it is pushed, then the push stops and the message names the file and the line [51] (not proven by a test)
  - R26, approved and not built yet: Given a clean change, when it is pushed, then the scan passes and the push goes through [51] (not proven by a test)
  - Must never: R26, approved and not built yet: a push carries a protected name, a personal reference or a home-folder path [52] [18] (not proven by a test)
  - Must never: R26, approved and not built yet: the list of protected names is kept in a file in the repository [18] (not proven by a test)
- Example: on the branch of #42 a test for task 3 and the changelog are left; they become "feat: task 3, ... (#42)" and a "docs:" commit. For notes.txt, 12 lines, the run says: "I propose to leave it out, because no task names it and nothing this work changes is near it." It is back after the merge. Had prod.env been left in the tree, the run would have stopped with nothing committed.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-8-to-13.md:5
- [2] code: garura:core/components/commands/merge-work/SKILL.md:31-38
- [3] code: garura:core/components/commands/merge-work/SKILL.md:31-33
- [4] code: garura:core/components/commands/_shared/secret_check.py:2-22
- [5] code: garura:core/components/commands/merge-work/reference/left-behind.md:7-25
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-scan-every-push/feature.md:44-46
- [7] person: statement-2026-12-28.md:3
- [8] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:269-302
- [9] code: garura:core/components/commands/_shared/secret_check.py:150-153
- [10] code: garura:core/components/commands/merge-work/scripts/left_behind.py:23-28
- [11] code: garura:core/components/commands/merge-work/scripts/left_behind.py:292-297
- [12] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-scan-every-push/feature.md:28-29
- [13] code: garura:core/components/commands/merge-work/scripts/left_behind.py:12-22
- [14] code: garura:core/components/commands/merge-work/scripts/left_behind.py:187-189
- [15] code: garura:core/components/commands/merge-work/reference/run.yaml:18-21
- [16] code: garura:core/components/commands/merge-work/scripts/left_behind.py:247-266
- [17] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-scan-every-push/feature.md:4-15
- [18] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-scan-every-push/feature.md:32-35
- [19] code: garura:core/components/commands/merge-work/scripts/left_behind.py:33-37
- [20] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:76-88
- [21] code: garura:core/components/commands/merge-work/scripts/left_behind.py:338-352
- [22] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:240-251
- [23] code: garura:core/components/commands/merge-work/scripts/left_behind.py:71-74
- [24] code: garura:core/components/commands/merge-work/scripts/left_behind.py:147-155
- [25] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:89-98
- [26] test: garura:core/components/commands/merge-work/scripts/test_run_manifest.py:43-52
- [27] code: garura:core/components/commands/merge-work/scripts/left_behind.py:42-43
- [28] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:133-147
- [29] code: garura:core/components/commands/merge-work/reference/left-behind.md:27-29
- [30] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:176-185
- [31] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:186-198
- [32] code: garura:core/components/commands/merge-work/scripts/left_behind.py:160
- [33] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:224-239
- [34] code: garura:core/components/commands/merge-work/scripts/left_behind.py:238-244
- [35] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:207-216
- [36] code: garura:core/components/commands/merge-work/SKILL.md:119-120
- [37] test: garura:core/components/commands/_shared/test_secret_check.py:53-56
- [38] test: garura:core/components/commands/_shared/test_secret_check.py:57-60
- [39] test: garura:core/components/commands/_shared/test_secret_check.py:68-83
- [40] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:127-132
- [41] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:72-75
- [42] code: garura:core/components/commands/merge-work/reference/left-behind.md:7-18
- [43] code: garura:core/components/commands/merge-work/scripts/left_behind.py:170-172
- [44] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:148-163
- [45] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:164-175
- [46] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:99-113
- [47] code: garura:core/components/commands/merge-work/scripts/merge_run.py:596-598
- [48] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:1023-1031
- [49] test: garura:core/components/commands/_shared/test_secret_check.py:84-102
- [50] test: garura:core/components/commands/merge-work/scripts/test_left_behind.py:252-268
- [51] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/fn-scan-every-push/feature.md:39-41
- [52] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/ship-every-change/capability.md:20
