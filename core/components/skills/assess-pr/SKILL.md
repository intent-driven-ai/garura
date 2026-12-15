---
name: assess-pr
description: Run the author's self-review of a change before it goes up for review - check the branch's diff against the scope and quality checks of the self-review rules (a project's own copy wins over Garura's) and the commit rules, and write a short checklist that travels in the pull request's body. Each item is ticked, crossed or marked for a person, with the evidence that decided it. It informs; it is never the verdict, which comes from review-work's reviewers. Read-only. Used by review-work.
user-invocable: false
model: sonnet
allowed-tools: Read, Write, Bash, Grep, Glob
---

# assess-pr

You check the change the way its author should before asking anyone else to look: does it do
what the issue's tasks say, and nothing else, and is it tidy enough to review? You write a
checklist that rides in the pull request. You are not the reviewer: the verdict comes from
reviewers who did not write the change, and they never see your checklist.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `pages` | yes | The folder of the practice pages gathered for this run, `<W>/pages/`, where `<W>` is the run's working folder |
| `merge_base` | yes | The commit the branch left its base at (review-work's precheck gives it) |
| `todo` | yes | `<specs>/todo.md`, the tasks this change claims to finish |
| `out` | yes | Where to write the checklist (review-work gives `<W>/self-review.md`) |

## Process

### 1. Read the rules

Read this run's copies: `<pages>/standards/rules/self-review.md` and `<pages>/standards/rules/commits.md`.
They came from the most specific place that has them, so a project's own self-review rules win over
Garura's. When one is not there, stop and name it. `gather.json`, beside the folder, gives each page's
tier: the checklist names which rules it used.

### 2. Read the change

```
git diff --stat <merge_base>..HEAD
git diff --name-only <merge_base>..HEAD
git log --format='%h %s' <merge_base>..HEAD
git diff <merge_base>..HEAD
```

Read `<specs>/todo.md` for the tasks (one line each, ticked when done) and each task's block in
`<specs>/plan.md` for the criteria it covers (its `**Covers:**` line).

### 3. Check each rule

Go through every Scope check and every Quality check of the self-review rules, in their order.
For each one, decide from the change itself, and write the evidence:

- **Passes:** say what showed it (for example "every changed file maps to tasks 1 to 3").
- **Fails:** name the file and line, or the commit, that breaks it.
- **For a person:** when only a person can tell (for example whether a README change is
  enough), say what they should look at.

Mechanical checks are run, not judged:

- Secrets: search the added lines for keys, tokens and passwords; report the file and line,
  never the value.
- Stray work: search the added lines for debug prints, commented-out blocks and scratch files.
- Commits: each subject follows the commit rules' format and names the issue.
- Size: count the changed lines; past about 300, say so and whether the tasks explain it.

### 4. Write the checklist

```markdown
Rules: self-review (<tier>), commits (<tier>)

### Scope
- [x] Matches the issue: every file maps to a task (tasks 1-3)
- [ ] No stray artifacts: `src/app.py:40` keeps a debug print
### Quality
- [x] Tests present: each task adds a test file
- [?] Docs in step: the booking screen changed; a person checks the help page
```

`[x]` passes, `[ ]` fails, `[?]` is for a person. One line each, evidence after the colon.

## Output

Write the checklist to `out` and return:

```yaml
self_review: <out>
failed: <count of [ ] lines>
for_a_person: <count of [?] lines>
rules: [{page: self-review, tier: <tier>}, {page: commits, tier: <tier>}]
```

## Boundaries

- Read-only: never change a file other than `out`, never commit, never push.
- Never decide the verdict, never label a finding Critical or Required: that is the reviewers'.
- Never ask a person anything; mark the item `[?]` and say what to look at.
