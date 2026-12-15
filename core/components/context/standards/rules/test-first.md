# Test First

A failing test comes before the code that makes it pass. For a bug, a test that reproduces it comes
before the fix. A test is the proof; "it looks right" is not done. `build-work` and `fix-work` follow
this rule; `review-work` checks that they did.

It applies to any new logic, any bug fix, any change to what code does, and any new edge case. It
does not apply to pure configuration, documentation or static content with no behaviour.

## When this applies

Whoever writes new logic, fixes a bug or changes what code does, and whoever checks that the test came first.

## Find the project's own test command first

Never assume a default such as `npm test`. Before the first test, find:

- the language and build system (`go.mod`, `Cargo.toml`, `pyproject.toml`, `package.json`, `pom.xml` or `build.gradle`, `Gemfile`, a `Makefile`);
- a checked-in wrapper, which wins over a global tool (`./gradlew`, `./mvnw`, `make test`, a
  script in the repo);
- how the framework runs one focused test and how it runs the whole suite;
- where tests live, how they are named and what the neighbouring tests look like;
- the commands that gate a merge, from the README, the contributing guide and the CI files.

Use the focused command inside the cycle and after each task; run the full-suite command at each
checkpoint and before the run ends (`quality-floor.md`). Record
both commands in the run record and in `<specs>/plan.md`, so every later command uses the same ones.

## The cycle: red, green, tidy

1. **Red.** Write the test. Run it. It must fail, and fail for the reason you expect (the behaviour
   is missing), not because of a typo or a missing import.
2. **Green.** Write the least code that makes it pass. Nothing beyond what the test asks.
3. **Tidy.** With the test green, improve names, remove duplication and extract shared logic,
   without changing behaviour. Run the tests after each step (`knowledge/review/simplification.md`).

**A test that passes on its first run is a red flag.** It may test nothing, test the wrong thing, or
the behaviour may already exist. Find out which before going on.

Where the command keeps the tests from the builder (`builder-isolation.md`), the test writer does
red, and the builder does green and tidy against the failing tests it can run but not read.

## Show the bug first, for a bug

Do not start by fixing it.

1. Write a test that reproduces the bug.
2. Run it and see it fail. That confirms the bug exists and that the test sees it.
3. Fix the code.
4. Run it and see it pass. That proves the fix.
5. Run the full suite: nothing else broke.

For a hard bug, a separate agent that has not seen the fix writes the reproduction test
(`fix-work`). `knowledge/review/debugging.md` covers finding the cause.

## Show the test can fail, for a test that was missing

Code that is right today can have no test that guards it, and a review then asks for one. No test can fail
on that code, so its first green proves nothing by itself. Show it can fail the other way round:

1. Write the test. Run it on the code as it is and see it pass. When it fails, the code is wrong: it is a
   bug, and the part above applies.
2. Break the one line that gives the behaviour, in a throwaway copy and never in the working files.
3. Run the test there and see it fail. A test that stays green guards nothing: write it again.

`fix-work` does steps 2 and 3 by script (`guard_check.py`). Change no product code for such a test.

## How much of each kind

Aim for roughly this split, by count:

| Kind | Share | What it covers | Speed |
|------|-------|----------------|-------|
| Unit | about 80% | pure logic, one process, no I/O | milliseconds |
| Integration | about 15% | a boundary: the API, the database, the file system, on the local machine | seconds |
| End to end | about 5% | the critical flows a person takes, in a real browser or a real shell | minutes |

Pure logic gets a unit test. Code that crosses a boundary gets an integration test. Only the flows
that must work end to end get an end-to-end test.

## How many tests

Write one test for each acceptance criterion and one for each "Must never" line of the feature
page. Add an edge case only where the design names a boundary: a limit, a time window or a size.
Never write a generated or parameterised fan-out of near-identical cases; ten inputs that prove
one rule are one test with one clear input. The test writer reports its test count next to the
number of criteria. A task with more than three times as many new tests as criteria is cut too
fine: `build-work`'s red check warns, and the test writer trims it back. About 40 to 60 tests for a
small library with a dozen criteria is right; hundreds are a sign the tests copy the code, not the
requirement, and every one of them is run again at each check.

## Writing a good test

- **Test outcomes, not calls.** Assert on what the operation produced, not on which internal
  functions it called. A test of call order breaks on a safe refactor.
- **Real before fake, fake before stub, stub before mock.**
  1. the real thing: the most confidence;
  2. a fake: an in-memory version of a dependency;
  3. a stub: returns fixed data, no behaviour;
  4. a mock: checks that calls happened, used sparingly.

  Mock only where the real thing is too slow, not repeatable, or has effects you cannot control
  (an outside API, sending email). For a crash or a rollback, test the real boundary: a thrown
  error is not a process dying, and a mocked transaction is not a database rollback.
- **Each test tells its whole story.** Prefer clear, slightly repeated setup over shared helpers a
  reader must trace. Arrange, act, assert.
- **One idea per test**, and a name that says the behaviour ("rejects a booking in the past").
- **Each test sets up and clears its own state.** No test depends on another's order.

## What to avoid

| Mistake | Why it hurts | Instead |
|---------|--------------|---------|
| Testing internals | breaks on a refactor that keeps behaviour | test inputs and outputs |
| Flaky tests (timing, order) | the suite stops being trusted | fixed clocks and data, isolated state |
| Testing the framework | spends effort on someone else's code | test only this project's code |
| Large snapshots nobody reads | break on every change, catch nothing | small snapshots, each change reviewed |
| Mocking everything | tests pass while production breaks | the order above |

## Red flags

- Code with no test for its new behaviour.
- A test command assumed rather than found.
- A test that passed on its first run, unexplained, and was never seen to fail.
- "All tests pass" when no test ran (zero tests collected).
- A bug fix with no reproduction test.
- A test skipped, deleted or weakened to make the suite pass (`quality-floor.md`).
- Many near-identical tests for one criterion, or more than three times as many new tests as criteria.
- The same test command run twice with no change in between: a second clean run adds nothing.

## Done means

- Every new behaviour has a test, and each new test failed before its code existed.
- Every bug fix has a reproduction test that failed until the fix went in.
- A test added to code that was already right was seen to fail with that code broken in a copy.
- The full suite passes with the project's own command, at each checkpoint and before the run ends.
- No test was skipped or disabled, and coverage did not fall where it is tracked.
