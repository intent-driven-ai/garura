# Code review: five questions, labelled findings, a check of how the work was checked

## When this applies

Read this when a person or an agent reviews a change before it merges: `review-work`, the
code reviewer agent it starts, and any command that reviews a fix or a refactor. It says what to
look at, in what order, and how to write each finding. `code.md` on this shelf says which linters
and severity checks run on executable code, and `tests.md` says the suite must run, not just be
read; this page covers the judgment a reviewer adds on top of them.

## The bar for approval

Approve a change when it clearly makes the code better, even if it is not how you would have
written it. Do not block a change for taste. Block it for a defect, a security hole, lost data,
or a structure that makes the code worse.

## Review order

1. **Read the intent first.** What is the change for, which task or feature page does it serve,
   and what behaviour should change? Review nothing until you can say this in two lines.
2. **Review the tests before the code.** Tests show what the author thought the change must do.
   Ask four things: is there a test for the change, does it check behaviour instead of inner calls, does it cover the edges, and would it fail if the code broke? Answer the last question by
   experiment: invert one condition the change adds, run the suite, and restore the file. If the suite stays green after that mutation, report it as a finding and name the missing test. `tests.md` says when it must be
   fixed before the merge.
3. **Walk each changed file along the five questions** (below).
4. **Check each finding before you report it.** Read the callers, the guards and the tests that lead to the changed line. If they rule the finding out, drop it. Mark a defect that was already in
   the base apart from one this change brings in. Zero findings is a valid result; never invent
   one.
5. **Check how it was checked** (below).

## The five questions

| Area | Questions |
|------|-----------|
| **Correctness** | Does it do what the task or feature page says? Are empty, missing and boundary values handled? Are error paths handled, not only the happy path? Any off-by-one, race or state that can go out of step? |
| **Readability** | Can another engineer follow it without the author? Are names specific (no bare `data`, `temp`, `result`)? Is the control flow flat? Could it be done in fewer concepts? Is dead code, a no-op variable or a "removed" comment left behind? Is a new condition bolted onto an unrelated flow? |
| **Architecture** | Does it follow the patterns already there, or justify a new one? Are module boundaries kept, with no circular dependency? Does a refactor reduce what a reader must hold in mind, or only move it? Has feature logic leaked into a shared module? Is an existing helper duplicated? |
| **Security** | Is input validated at the boundary? Are secrets out of code, logs and history? Are access checks in place? Are queries parameterised and output encoded? Is data from files, APIs and logs treated as untrusted? See `security.md`. |
| **Performance** | Any N+1 query, unbounded loop or fetch, list with no paging, blocking call on a hot path, or large object built in a loop? See `performance.md`. |

When you flag a structural problem, name the move that fixes it: replace a chain of conditions
with a model or a dispatcher, merge duplicate branches, split orchestration from business logic,
move feature logic to the module that owns it, reuse the existing helper, make a type boundary
explicit, delete a pass-through wrapper, or split a large file. Choose the move that makes parts go away, not the one that moves the same complexity somewhere else.

## Labelling findings

Every finding carries a label and a place, written `path/to/file.ext:line`, and every Critical
and Required finding carries the fix you propose.

| Label | Meaning | What the author does |
|-------|---------|----------------------|
| **Critical** | Blocks the merge: a security hole, lost or corrupted data, broken behaviour | Fixes it before merge |
| **Required** | Must change before merge: a defect, a promised behaviour with no test, a wrong abstraction, poor error handling | Fixes it, or a person accepts it with a stated reason, and it stays on the list of what is owed |
| **Optional** | Worth doing, not required: a simpler design or a refactor that would help | Decides |
| **Nit** | Style or naming taste | May ignore |

Lead with what matters: correctness and security first, then structure, then the rest. One
structural problem and ten nits means the structural problem is the review. Say what was done
well, once and specifically. Say plainly when you are unsure, and propose how to find out rather
than guessing.

## How it was checked

A review checks what the author ran and what it proves:

- Which tests ran, and did they pass? Did the build pass?
- Was the behaviour tried by hand where tests cannot reach it (a screen, a command run)?
- For a screen, is there a before-and-after picture?

Before you run anything yourself, confirm the working copy is clean and on the reviewed commit
(`git status --short` prints nothing; `git rev-parse HEAD` matches the change's head), and name
that commit in the review. Edits left uncommitted by another session would make your evidence describe code the change does not contain.

## Change size

| Lines changed | Verdict |
|---------------|---------|
| about 100 | Good: one sitting |
| about 300 | Acceptable if it is one logical change |
| about 1,000 | Too large: ask for a split |

Watch file size as well as diff size: a change that grows a file past about 1,000 lines should
split the file first. A change that refactors and adds behaviour is two changes. Large changes
are acceptable only for whole-file deletions and automated renames, where the reviewer checks
intent rather than every line. Split by stacking small changes, by file group, horizontally
(shared code first) or vertically (a thin end-to-end slice).

## Dependencies

Before a new dependency, ask whether the current stack already does it, how large it is, whether
it is maintained, whether it has known holes, and whether its licence fits. For an upgrade, read
the changelog, change one dependency at a time, let a green suite before and after decide, and
review the lockfile diff, never editing it by hand.

## A second review of the same change

A review must settle. The next one checks two things: each must-fix finding of the last one, fixed or
not, and the lines changed since. A reviewer who reads the whole change again always finds one more
point, so correct code never lands. A new finding on lines that have not changed was missed last time:
say so, and leave it optional, unless it is Critical.

## Honest review

- Never approve with "looks good" and no evidence of reading.
- Never soften a real defect; put a number on it where you can ("adds about 50 ms per item").
- Never drop a Required finding on "I will clean it up later". Ask for the fix now. A person may still
  accept the finding as it is, in their own words and with a reason; write it down as owed.
- When the author has context you lack and disagrees, defer, and say so.

## The written review

```markdown
## Review — <change title> at <commit>

**Verdict:** APPROVE | REQUEST CHANGES
**Overview:** <one or two sentences>

### Critical
- path/file.ext:42 — <what is wrong> — <the fix>
### Required
- path/file.ext:88 — <what is wrong> — <the fix>
### Optional
- path/file.ext:120 — <the suggestion>
### Nits
- path/file.ext:7 — <the point>
### Done well
- <one specific observation>
### How it was checked
- Tests: <what ran, what passed, any mutation that stayed green>
- Build: <passed or not run>
- Security: <checked, and how>
```

## Red flags

- A review that only checks that tests pass.
- Findings with no label or no `file:line`.
- A bug fix with no test that fails without the fix.
- A refactor that moves code without cutting the concepts a reader holds.
- A bulk "bump dependencies" change with no changelog read.
