# Capability: Merge finished work to its base with one yes and a rollback plan

Serves: bi-45

Finished work goes from its branch to its base with one command and one yes, with nothing left uncommitted and a rollback plan [1] [2].

**For:** a developer or a tech lead, on the issue's branch, once its tasks are built [3].
**Out:** fixing a finding (/fix-work); the review (/review-work's steps); deploying, which Garura never does [4] [5] [6].
**Never:** merges past a blocker or an unaccepted must-fix finding; commits a stranger's file or a secret; pushes with force [4].

## Rules

- Scripts do every commit, check, page and host call; no context page is read, no agent of its own started [1] (proven by [7]).
- The person's stop is on unless the project turns it off; off, it lands with no yes and leaves out a file nobody placed [8] [9] (Q9).
- It merges in the project's style, squash by default [10] [11] (proven by [12]).
- No step pushes with force [4] (proven by [13]).
- With no remote, it merges here, pushes nothing and says so [14] (proven by [15]).

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Merge the work|person|issue, depth|the merge|start fails: no message, because the start's line is shown|
|Commit the work left|product|the files|commits|on the base: "Switch to the branch"; a secret: "looks like a secret"; not clean: "not clean"|
|Answer about the files|person|an answer a file|each file placed|vague: no message, because it is asked again|
|Give back what was left out|product|files set aside|the files|changed meanwhile: "Not put back"|
|Check it is ready|product|pull request|ready, or blockers|closed: "is closed"; draft: "a draft"; changes asked: "asks for changes"; changes on the host: "on the host"; no approval: "No approving"; checks fail: "Checks fail"; checks running: "still running"; conflict: "conflicts with"; not pushed: "push or pull"; open task: "not ticked"; cannot run: no message, because the run stops|
|Bring the branch up to date|product|pull request|the branch|conflict: "nothing was pushed"; fork: "from a fork"; push refused: "push was refused"|
|Approve the merge|person|their words|the yes|vague: no message, because it is asked again; approved alone: no message, because the page says what to type|
|Accept findings at the merge|person|ids, reason|the acceptance|refused: "Nothing was accepted"|
|Merge|product|checked commit|merge commit|not accepted: "fixed or accepted"; no check: "no ready check"; newer head: "after the check"; not ready: "not ready"; no yes: "not said yes"; new work: "new work"; host refused: "did not merge"; closed: "without a merge"|
|Tidy up|product|merge commit|branch gone, issue closed|no merge id: "no merge commit id"; kept: "is kept"; still there: "still there"; issue open: "still open"; base not pulled: "did not pull"; base push refused: "The merge is on"|
|Keep the rollback plan|product|the plan|file, comment|comment refused: "did not take it"|
|Keep the record|product|the record|one commit|a secret: "not committed"; no branch: "not on a branch"; push refused: "but the push"|
|Append the changelog|product|the changelog lines|lines added|a rewrite: "would change or remove an existing line; nothing was written"; changed since: "an existing line was changed or removed"; deleted: "the changelog was deleted"|
|Set the merge style|team lead|squash, merge or rebase|how work lands|none|

"Person" is the developer or tech lead. Messages shortened from the code.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/merge-work/SKILL.md:10-13
- [2] document: garura:README.md:147
- [3] document: garura:core/components/commands/merge-work/reference/ice.md:32
- [4] code: garura:core/components/commands/merge-work/SKILL.md:143-150
- [5] code: garura:core/components/commands/merge-work/SKILL.md:44-46
- [6] code: garura:core/components/commands/_shared/rollback.py:24
- [7] test: garura:core/components/commands/merge-work/scripts/test_run_manifest.py:63-74
- [8] code: garura:core/config.yaml:164-165
- [9] document: garura:core/components/commands/merge-work/reference/ice.md:16-17
- [10] code: garura:core/config.yaml:205-206
- [11] document: garura:core/components/commands/merge-work/reference/ice.md:18
- [12] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:688-723
- [13] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:1011-1024
- [14] code: garura:core/components/commands/merge-work/scripts/merge_run.py:41-43
- [15] test: garura:core/components/commands/merge-work/scripts/test_merge_work.py:878-896
