Adapted from addyosmani/agent-skills@57d90c8 skills/code-simplification/SKILL.md (MIT)

# Simplification: same behaviour, easier to read

## When this applies

Read this when code works and its tests pass but it is harder to read or change than it needs to
be: the tidy step of `build-work` and `fix-work`, and a reviewer who flags complexity in
`review-work`. The test for every change is one question: would a new team member understand the
new version faster than the old one? Fewer lines is not the goal. Do not simplify code you do not
yet understand, code that is about to be rewritten, or hot code where the simpler version is
measurably slower.

## Rules

1. **Keep behaviour exactly.** Every input gives the same output, the same errors and the same
   side effects in the same order. If you are not sure a change keeps behaviour, do not make it.
2. **Follow the project's conventions.** Read the project's instructions and the code next to
   yours, and match its imports, naming, error handling and type depth. A change that breaks
   the local style is churn, not simplification.
3. **Prefer clear over clever.** A five-line `if` chain beats a one-line nested ternary.
4. **Do not over-simplify.** Keep a helper that gives a concept its name. Do not merge two
   simple functions into one complex one. Keep an abstraction that exists for testing.
5. **Stay inside what changed.** Simplify the code the current task touched. Note other code
   that needs it; do not change it unasked.

## Before you touch anything: Chesterton's fence

If you do not know why a piece of code is there, do not remove it until you do. Answer these
first:

- What is this code responsible for? What calls it, and what does it call?
- What are its edge cases and error paths, and which tests pin its behaviour?
- Why might it have been written this way: speed, a platform limit, an old bug?
- What does `git blame` and `git log -p` on those lines say about when and why it was added?

If you cannot answer, read more before you change it. Often the answer is that nothing needs the
code any more; then remove it with confidence.

## Signals and the matching move

| Signal | What you see | Move |
|--------|--------------|------|
| Deep nesting | three or more levels | guard clauses, or extract a helper |
| Long function | over about 50 lines, several jobs | split into named functions |
| Nested ternaries | a reader has to stack conditions | `if` chain, `switch` or a lookup table |
| Boolean flags as parameters | `run(true, false, true)` | an options object or separate functions |
| Repeated condition | the same `if` in several places | one well-named predicate |
| Vague name | `data`, `result`, `temp`, `val` | name the content: `unpaidInvoices` |
| Shortened name | `usr`, `cfg`, `btn` | full words, except universal ones (`id`, `url`) |
| Misleading name | a `get` that also writes | rename to what it does |
| Comment saying what | `// add one` above `n += 1` | delete it |
| Comment saying why | `// retry: the API drops under load` | keep it |
| Duplicated logic | the same five or more lines in two places | one shared function |
| Dead code | unreachable branch, unused variable, commented-out block | delete it, once you have confirmed nothing reaches it |
| Wrapper that adds nothing | a function that only calls another | call the inner one directly |
| Pattern for one case | a factory of factories, a strategy with one strategy | the direct approach |
| Redundant cast | a cast to a type already inferred | remove it |

## One change at a time

For each simplification:

1. Make one change.
2. Run the tests.
3. Green: commit it, or go on to the next change.
4. Red: revert it and think again.

Never batch several simplifications into one untested change: when it breaks, you cannot tell
which one did it. Commit simplification apart from new behaviour or a fix. When a refactor would
touch more than about 500 lines, script it (a codemod, `sed`, an AST rewrite) rather than editing
by hand.

When you are done, compare the whole before and after. If the new version is harder to read or to
review, revert it. Not every attempt succeeds.

## Red flags

- **A test had to change for the simplification to pass.** You almost certainly changed
  behaviour. Stop and revert, unless the test itself pinned an inner detail and a person agrees.
- The "simpler" version is longer and harder to follow.
- Error handling was removed "to make it cleaner".
- Names were changed to your taste rather than the project's.
- Code outside the task was refactored without being asked.
- Many simplifications landed in one large commit.

## Done when

- Every test that existed still passes, unchanged.
- The build and the linter pass with no new warnings.
- Each simplification is its own small, reviewable commit, with nothing unrelated mixed in.
- No error handling was weakened, and no dead code or unused import is left behind.
