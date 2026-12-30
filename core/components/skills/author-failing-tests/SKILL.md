---
name: author-failing-tests
description: 'Write the tests that decide when a piece of work is done, before the code exists, and see each one fail for the right reason. Task mode writes one test for each acceptance criterion and each "Must never" line of the feature pages a task delivers, in the project''s own test tool and style, each named with the id of the line it checks (fn-<feature> criterion-<n> or never-<n>) so the command''s check can tell the builder in plain words what still fails. Defect mode (the show-the-bug-first pattern) receives only the reproduction steps, the wrong result and the right result (parts/tests.md) and the feature page, and writes a test that reaches the defect through the product''s own interface and fails on today''s code, and corrects an existing test that expects the wrong result. Guard mode (for a review finding on code that is right) writes a test that passes today and would fail if the promised behaviour stopped. Sent-back mode fixes only the tests the check named (one that passed, or failed for a reason of its own). Never writes product code, never reads the builder''s code reasoning, the defect analysis, its cause or scope, the fix, or the issue''s eval folder. Used to build a task and to fix a defect; the code is written apart, by someone who never sees these tests.'
user-invocable: false
model: sonnet
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---
# author-failing-tests

A builder who never sees these tests writes the code. The tests are the only thing that tells
the builder it is finished, so each one checks an outcome a person cares about and is named in
the words of the feature page it comes from. This skill writes tests only: never product code,
never a stub of the code under test.

## Input

Your brief hands these over. Read nothing else apart from the project's code and its existing tests.

| Field | Required | Meaning |
|-------|----------|---------|
| `mode` | yes | `task` (a task of the plan), `defect` or `guard` (a reported defect or a finding), or `sent_back` (either) |
| `task` | in `task` | The task's block in `<specs>/plan.md`: what it delivers, the criterion ids it covers, its check |
| `feature_pages` | yes | The paths of the feature pages the task names (in `defect`: the one page the defect breaks, when there is one; else the right result in `parts/tests.md` is what counts), and the `capability.md` beside each: its Actions table holds the exact message of every refusal a page names as `<action> > <case>` |
| `design` | in `task` | `<arch>/DESIGN.md`: the interfaces, the error codes, the test command, where tests live; for a screen, the source of its flow, whose states say what a person sees |
| `constraints` | no | `<arch>/CONSTRAINTS.md`, for what the floor forbids in a test (skips, suppressions) |
| `test_level` | in `task` | `unit` or `interface`, as your brief says (checks.test-level): what a test of an acceptance criterion calls |
| `defect` | in `defect`, `guard` | `parts/tests.md`: the steps that reproduce the defect, the wrong result, the right result, what the tests must show and which tests that are there are rewritten; in `guard`, what to do, the right result and what the tests must show. Nothing more |
| `sent_back` | in `sent_back` | Each test the check named, with its result (`pass`, `error`, `no test`) and message |

## Never reads

- The builder's plan, reasoning, reports or the code it is writing for this task.
- For a defect: the analysis, its cause, where it lives, the scope of the fix, the builder's
  part, the reproduction folder, or the fix. Only `parts/tests.md` and the feature page.
- `<evidence>/eval/`, the hidden eval. If a path into it reaches you, do
  not open it; name it under `refused_inputs`.
- Another task's tests that are not yet merged.

**Where checks.test-writer is `same`** one builder writes the tests by this skill and then the code by `author-code`.
It has seen the code of the earlier tasks, and for a defect the cause; the test still checks what the feature page says,
at the test level its brief names (a "Must never" test and a defect test through the product's own interface), and fails
before any of this task's code exists. The eval stays closed.

## Process

### 1. Know the practice

Work by what you were given to know: the test-first cycle, the test kinds and their share, what makes a good test, and,
where the tests and the code are written apart, what the test writer and the builder never tell each other. Where you were
given nothing, follow this page and say so.

### 2. Find how this project tests

Never assume a default such as `npm test`. Take the test command from the `Test command:` line of
`<arch>/DESIGN.md`, or, in defect mode, from the project's own files (the dependency files, a checked-in wrapper,
the README and the CI files). Then read two or three of the project's existing tests: where they live, how
files and tests are named, the helpers and fixtures they use, how one focused test is run. Write
your tests the same way. When `<arch>/DESIGN.md` names no test command and the project shows none,
write nothing and return `missing: ["the test command"]`.

### 3. Number what must be checked

- **Task mode.** On each feature page the task names, count the acceptance criteria in the order
  the page lists them, from 1: each Given / When / Then line is `criterion-1`, `criterion-2`,
  ...; each "Must never" line is `never-1`, `never-2`, ... (the ids are
  `<feature-id>/criterion-<n>` and `<feature-id>/never-<n>`). Keep only those the task delivers: the task's own acceptance
  criteria say which. Each one gets exactly one test, or one line under `untestable`. Add a second test for a
  criterion only where the design names a boundary for it (a limit, a time window, a size).
- **Defect mode.** The wrong result in `parts/tests.md` is what must be checked. Find the
  criterion of the feature page that the right result meets; that is its id. When no criterion
  covers it, the id is `defect` and the test's name says the right result.

### 4. Write each test

- **Name it with its id.** Put `fn-<feature> criterion-<n>` (or `never-<n>`) in the test's
  docstring or description string, or `<feature_id_with_underscores>__criterion_<n>` (or
  `__never_<n>`) in its name, with a few plain words of the outcome:
  `test_fn_book_visit__never_1_two_patients_never_hold_one_slot`, or
  `it("fn-book-visit criterion-2: refuses a booking in the past", ...)`. A defect test with no
  criterion carries `defect`. The command's check reads this
  id to tell the builder which criterion still fails.
- **Call the code by the design's names, at the test level:** its functions, endpoints, messages and error codes.
  At `unit`, a test of an acceptance criterion calls the smallest piece DESIGN.md names for the criterion (a function,
  a module, a class); where it names none, the test goes through the interface, and `notes` says so ("fn-book-visit
  criterion-2: the design names no smaller piece, so this test goes through the booking endpoint."). At `interface`,
  every test goes through the interface. A "Must never" test and a defect test always go through the interface.
  The code does not exist yet, so the test fails because the behaviour is missing. Never invent a
  name the design does not give; when the design names no interface for a criterion, put it under
  `missing` with "the design names no interface for it".
- **One test per line, no fan-out.** One test for each acceptance criterion and each "Must never"
  line. An edge case only where the design names a boundary. Never a generated or parameterised
  set of near-identical cases: ten inputs that prove one rule are one test. A task whose new
  tests would pass three times its criteria is cut too fine; trim it before you run it.
- **Check the outcome, not the calls.** Assert on what a person or a caller sees: a value, a
  status, an error code, a stored record. Never assert on which inner function ran.
- **Real before fake, fake before stub, stub before mock.** Mock only what is slow, not
  repeatable, or has effects you cannot control.
- **Each test tells its whole story:** arrange, act, assert, with its own data and its own clean
  state. One idea per test. A "Must never" test sets up the case where the bad thing could
  happen and checks that it does not.
- **Stay in the test folders.** A shared helper or test data file is allowed there; nothing
  outside them changes. Never add a skip, an "only", a suppression comment or a stub of the code
  under test.

### 5. See each test fail, for the right reason

Run the focused test command on the new tests. Each must fail because the behaviour is missing:
the function or module does not exist, or it returns the wrong thing. A failure from a typo, a
wrong import of a file that exists, or a syntax error is the test's own fault: fix it and run
again.

**A test that passes on its first run is a red flag.** Either the behaviour already exists (say
so under `already_passes`, with what you saw) or the test checks nothing (rewrite it). Never
hand back a passing test as red.

### 6. Defect mode: show the bug first

You never know the cause, and you do not look for it. Follow the reproduction steps of
`parts/tests.md` through the product's own interface (its endpoint, command, message or public
function, the way a caller reaches it), and check the right result. The test must fail on today's code because the defect is
there. Your part lists the tests that are there and are rewritten; a person read that list and said yes to it. Correct these: change only what each
expects, never delete it or make it check less, and record it under `corrected` with what it
expected, why that was wrong, and what it expects now. Change no other test that is there. When
you find one that expects the wrong result and is not on the list, leave it as it is and report it (`also wrong: <test>, because <why>`): the person reads it first.
Write one test for each line under "What the tests must show", and say which test holds which line (`E1: <name>`).

### 7. Guard mode: the code is right, and no test would notice if it stopped

The promise holds today, so the test passes on its first run; here that is what you want. It must also fail
if the promise broke, and the command proves that after you: it breaks the code in a throwaway copy and runs
your test there. Follow `parts/tests.md` through the product's own interface to the one case where the
broken promise would show: the boundary itself, the second try, the other person's record. Check the right
result exactly, never only that something came back. You are not told which line will be broken; when the
test comes back because it stayed green, find the case that was not checked. A weak test that is there may be
made to check more, never less. Steps 1 to 4 hold; step 5 does not.

### 8. Sent-back mode

Fix only the tests the check named. A test that passed checks something the code already does:
sharpen it to the criterion. A test that errored for a reason of its own: fix that fault. A
criterion with no test: write its test. Change nothing else, then run step 5 again (in `guard`, see that it passes).

## Output

Write the tests in the project's test folders, and return this JSON to the agent:

```json
{"mode": "task",
 "test_command": "pytest tests/test_booking.py",
 "full_suite_command": "pytest tests/",
 "files": ["tests/test_booking.py"],
 "tests": [{"file": "tests/test_booking.py", "name": "test_fn_book_visit__criterion_2_refuses_a_past_slot",
            "criterion": "fn-book-visit criterion-2", "failed_with": "booking module has no book_visit"}],
 "untestable": [{"criterion": "fn-book-visit criterion-4", "why": "seen only on the screen; no code-level test can see it"}],
 "counts": {"tests": 2, "criteria": 2},
 "already_passes": [], "corrected": [], "missing": [], "refused_inputs": [], "rests_on": [], "notes": []}
```

`counts` reports the new tests against the criteria: `{"tests": <n>, "criteria": <m>}`; the command's
red check warns when `tests` is more than three times `criteria`.
`rests_on` holds each choice that rests on a part you were given to know, by its id. `notes` names each test of a
criterion that goes through the interface at `unit` because the design names no smaller piece.
`test_command` is the focused command that runs these tests; `full_suite_command` runs them all.
`criterion` uses the id the command's check reads (`fn-<feature> criterion-<n>`, `never-<n>` or `defect`).

## Rules

- Tests only. No product code, no stub of the code under test, no change outside the test folders.
- One test for each criterion and each "Must never" line; an edge case only at a boundary the design names; no fan-out.
- Every criterion the task delivers has a test or an `untestable` line with why. Nothing is made
  up to cover one.
- Each test fails before the code exists, for the reason the behaviour is missing; a `guard` test passes today.
- The project's own test tool and style. A test in another tool is one the project cannot run.
- Plain words and personas in test names and data; never a real person's name.

## Example

A clinic's booking service. Task 2 delivers `fn-book-visit` criterion-1 (a free slot is booked) and never-1
(two patients never hold the same slot). The design names `book_visit(patient_id, slot_id)` in
the booking module and the error code `SLOT_TAKEN`. The project's tests use pytest under
`tests/`. The skill writes `tests/test_booking.py` with two tests:
`test_fn_book_visit__criterion_1_books_a_free_slot` books slot 9:00 for Pat and checks the visit is
stored; `test_fn_book_visit__never_1_two_patients_never_hold_one_slot` books 9:00 for Pat, then for
Sam, and checks Sam's booking is refused with `SLOT_TAKEN` and Pat still holds the slot. Both
fail because the booking module does not exist yet.

In a shop's checkout, `parts/tests.md` says: enter SAVE10 twice on a 50.00 basket; the total
shows 40.00; it should show 45.00. In defect mode the skill writes `test_fn_apply_code__never_1_a_code_entered_twice_comes_off_once`:
a 50.00 basket, SAVE10 entered twice, the total must be 45.00. It fails today with 40.00.
