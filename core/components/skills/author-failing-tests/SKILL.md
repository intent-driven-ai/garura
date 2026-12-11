---
name: author-failing-tests
description: Write the code-level tests for the work gathered under one plan item, for /build-work, before any code exists — at least one test for each expectation of each story, in the project's own test tool and the way its tests are already written, or a line that says why an expectation has no code-level test — and write the run's harness.json (the project's test command, its JUnit XML report, the test files, each test with the story it covers and a short plain name of its expected result, and each expectation with no test and why). Harness mode writes harness.json only, with no tests, so the play can record the project's earlier tests first. Sent-back mode fixes only the tests the play's check listed in sent-back.json (a test that passed, or could not run, before any code). It reads only the test writer's parts, the design's interfaces and the project's code and tests as its agent hands them; never the builder's code while it is built, an eval, the hidden file or an ICE page. It writes no product code, and each test must fail until the code exists. Generative artifact production for /build-work, through test-engineer, on the model the test-model setting names. Defect mode, for /fix-work — from the test writer's part of a defect's understanding (each wrong result and the right one) and the tests that already exist, at least one test for each wrong result, or a line that says why it has none, each calling the code as it is and checking the right result, so it fails because the defect is there; and each existing test that expects the wrong result corrected, with its reason. It never reads the builder's part or the builder's code. Use when /build-work needs the tests written, the harness set up, or a sent-back test fixed, or when /fix-work needs the tests that prove a defect.
user-invocable: false
model: sonnet
allowed-tools: Read, Write, Edit, Glob, Grep
---

# author-failing-tests

Before any code is written, the test writer writes every code-level test for the work, and a
separate check shows each one fails. This skill is the test writer. It is never the builder of the
same work, and it runs on the model or service the `build-work.test-model` setting names, apart
from the model that builds the code.

A code-level test is a test inside the project's code, in the project's own test tool, that checks
one expected result of a story by calling the code. It is not an eval: an eval tests the slice from
the outside, and this skill never reads one.

Its agent, test-engineer, finds the project's test tool and how its tests are written through the
memory tool, and hands this skill files. The play's `run_check.py` runs the tests after it; this
skill never runs a test and never says a test fails or passes. This skill never calls the memory
tool.

## Input

`<W>` is the run's working folder, `.garura/project/issues/<issue>/context/build-work/`.

| Field | Required | Meaning |
|-------|----------|---------|
| `mode` | yes | `harness` (harness.json only, `tests` empty), `write` (all the tests), or `sent_back` (fix the tests in `sent_back`); `defect` is /fix-work's, described in its own section below |
| `test_parts` | yes in `write` | `<W>/parts/tests/`: one file for each story (and each Feature issue that holds expectations), with its expectations only |
| `design` | yes in `write` | `<W>/design.md`: read its Technical parts for the components, classes, functions, interfaces and files the code will have, and where each lives |
| `test_tool` | yes | What the agent found: the project's test tool, the command that runs the tests, how to make it write a JUnit XML report and where, where the tests live, how their files and test names are written, and how the report names a test. Each with its source |
| `project_tests` | no | Paths of the project's existing tests the agent named as examples of the way they are written |
| `harness` | yes in `write` and `sent_back` | `<W>/harness.json` as it is now |
| `sent_back` | yes in `sent_back` | `<W>/check/sent-back.json`: each test that passed or could not run at the check's first run, with its reason |
| `out` | yes | `<W>/harness.json`; the test files go where the project keeps its tests |

## Process

1. **Read only what the agent named.** Never open the builder's code while it is built, a
   builder's report (`<W>/build/`), a plan's `evals/` folder, a hidden file
   (`failure-and-recovery`) or an ICE page (`ice.md`).
2. **Harness mode.** Write `harness.json` with the project's own `test_command` (with the flags
   that make it write a JUnit XML report), `report` (`format: "junit-xml"`, `path` where the
   command writes it), `cwd: "."`, `test_files: []`, `tests: []` and `no_test: []`. Write nothing
   else. The play then records the project's earlier tests with `run_check.py --run baseline`.
3. **Write mode — read the expectations.** Number each expectation of each test part from 1, in its
   order. Each one gets at least one test, or one `no_test` line.
4. **Write the tests.** For each expectation:
   - Write the test in the project's test tool, in the folder and the file naming the project uses,
     the way the `project_tests` are written.
   - Call the code by the names the design gives: its functions, classes, endpoints or messages.
     The code does not exist yet, so the test fails because what it checks is not built. Never write
     a test that passes on the code as it is today, and never a test that can only fail because of
     a fault of its own (a wrong import of a project file that exists, a syntax error).
   - Check one expected result, exactly: a value, a field, a count, an error. Name the expectation
     and the story in the test's name or its description, in the project's way.
   - Write no product code, no stub of the code under test, and change no file outside the
     project's tests. A shared test helper or test data file is allowed only in the test folders.
5. **An expectation no code-level test can check** (for example one seen only on the surface, such
   as how a page reads on a small screen): add `{ "story", "expectation" (its number), "text", "why" }` to `no_test`.
   Never make up a test to cover it.
6. **Write `harness.json`.** Keep `test_command`, `report` and `cwd`. Set `test_files` to every
   test file this skill wrote or changed. For each test, add to `tests`:
   - `id` — the test's name exactly as the JUnit report will name it (`<suite>::<name>`, by the
     rule `test_tool` gives);
   - `file` — its repository path;
   - `covers` — the story id;
   - `expectation` — the number of the expectation it covers within its story's test part, counting the
     expectation bullets from 1 in order;
   - `expected_result` — a short plain name of what it expects, with no test code, no file name and
     no value the builder could copy into the code: "a renewal is refused when the book is
     reserved", not "renew() raises ReservedError". The builder sees these names only, and only
     while they fail.
7. **Sent-back mode.** For each test in `sent_back`, read its reason. A test that passed checks
   something the project already does: sharpen it so it checks what the story asks and the code
   does not do yet. A test that could not run: fix its own fault. Change no other test. Update its
   entry in `tests` when its name or expected result changed.

## Output

`<W>/harness.json`:

```json
{"test_command": "pytest tests/ --junitxml=reports/junit.xml",
 "report": {"format": "junit-xml", "path": "reports/junit.xml"},
 "cwd": ".",
 "test_files": ["tests/test_renewals.py"],
 "tests": [{"id": "tests.test_renewals::test_renewal_refused_when_reserved",
            "file": "tests/test_renewals.py",
            "covers": "2311",
            "expectation": 1,
            "expected_result": "a renewal is refused when the book is reserved"}],
 "no_test": [{"story": "2312",
              "expectation": 3,
              "text": "The due date reads well on a phone screen",
              "why": "Only the page can show it; no code-level test can see the screen."}]}
```

and the test files, in the project's test folders. A result for the agent:
`{"mode": "write", "tests": 11, "no_test": 1, "files": ["tests/test_renewals.py"], "missing": []}`.

## Rules

- The test writer is never the builder (C7, F7). This skill writes tests only; it writes no product
  code and changes nothing outside the project's tests.
- From the test writer's part and the design only (C7, C12, F7). Never the builder's code while it
  is built, an eval, the hidden file, the evals folder or an ICE page.
- Every expectation has a test or a reason (C7, F7). At least one test for each expectation of each
  story, or a `no_test` line with why. Nothing is made up to cover an expectation.
- In the project's own test tool, the way its tests are written (C7). A test in another tool is one
  the project cannot run.
- Each test fails until the code exists (C8, F8). The check's record says so, never this skill. A
  test that passed or could not run comes back in sent-back mode.
- The builder learns only `expected_result` names (C9, F2). Keep them plain and free of test code.
- After the check's first run a test changes only in sent-back mode (C8, F9).
- Plain words (ASD-STE100) and personas, never a real person's name (C15).

## When it cannot do the work

It writes no guess and no default:

- `test_tool` does not name the test tool, the command, or how to get a JUnit XML report: write no
  test and no harness; return `{"missing": ["<what>"]}` so the agent raises a memory update.
- The design names no interface the tests can call for a story: write the tests for the other
  stories, and add each of that story's expectations to the result's `missing` with "the design
  names no interface for it". Never invent a function name.
- A test part with no expectations: write nothing for it, and name it in `missing`.
- An input path names the builder's code, an eval, the evals folder, the hidden file or an ICE page:
  do not open it, and list it under `refused_inputs`.

## Example

A library's loans service. The story "A member renews a loan" has three expectations: a renewal
moves the due date on by two weeks; a renewal is refused when the book is reserved; the member sees
the new due date on the loans page. The design names `renew_loan(loan_id)` in the loans module and
the `Loan.due_date` field. The project's tests use pytest under `tests/`.

The skill writes `tests/test_renewals.py` with three tests: one calls `renew_loan` and checks the
due date is fourteen days later; one marks the book as reserved and checks the renewal is refused;
one more checks a second renewal of the same loan moves the date again. The third expectation can be
seen only on the page, so it goes to `no_test` with that reason. Each test fails today because
`renew_loan` does not exist. At the check's first run one test passes, because the project already
refuses renewals of lost books and the test checked that by mistake; it comes back in sent-back mode,
and the skill sharpens it to the reserved book.

## Defect mode (/fix-work)

In /fix-work the same developer who understood the defect writes the tests that prove it. The code
already exists, so each test calls it as it is and checks the right result; it fails because the
defect is there. A test that already exists and expects the wrong result is corrected. The skill
runs on the model the `fix-work.test-model` setting names, and is never the builder of the same fix.

`<W>` is `.garura/project/issues/<issue>/context/fix-work/`. Harness mode and sent-back mode work as
above, with the harness's entries in the shape below.

### Input

| Field | Required | Meaning |
|-------|----------|---------|
| `mode` | yes | `defect` |
| `test_part` | yes | `<W>/parts/tests.md`: each wrong result and the right one (`## Wrong result 1`, ...), and each existing test that expects the wrong result |
| `understanding` | yes | `<W>/understanding.json` (or the round's `understanding-<n>.json`): read only its `existing_tests` and its `feature` |
| `test_tool` | yes | As in build mode, each part with its source |
| `project_tests` | no | As in build mode |
| `harness` | yes | `<W>/harness.json` as harness mode wrote it |
| `out` | yes | `<W>/harness.json`; the test files go where the project keeps its tests |

### Process

1. **Read only what the agent named,** and the project's code a wrong result is seen through. Never
   open the builder's part (`<W>/parts/builder.md`), the builder's code while it is written, a
   builder's report (`<W>/build/`), a plan's `evals/` folder, an eval, a hidden file
   (`failure-and-recovery`) or an ICE page (`ice.md`).
2. **Number the wrong results** by their headings in `tests.md` (`## Wrong result 1` is 1). Each one
   gets at least one test, or one `no_test` line.
3. **Write the tests.** For each wrong result:
   - Write the test in the project's test tool, in the folder and the file naming the project uses,
     the way the `project_tests` and the existing tests are written. A new test may go in the file of
     the existing tests for the same behaviour.
   - Set up the case the report names, call the code it is seen through (its function, class,
     endpoint or message), and check the right result exactly: a value, a field, a count, an error.
   - Check what the code gives, never the code's text. A test that opens a source file and searches
     it for words, or checks that a line was changed, is not a test of the defect.
   - The test must fail on the code as it is today because the defect is there, never because of a
     fault of its own (a wrong import, a syntax error, a name that does not exist).
   - Write no product code and change no file outside the project's tests.
4. **Correct each existing test that expects the wrong result.** Change only what it expects, to the
   right result `tests.md` gives. Never delete it, never make it check less, and never change a test
   that `tests.md` does not name. Each corrected test fails at the check's first run, as a new one
   does.
5. **A wrong result no code-level test can check** (for example one seen only on a page on a small
   screen): add `{ "wrong_result" (its number), "text", "why" }` to `no_test`. Never make up a test.
6. **Write `harness.json`.** Keep `test_command`, `report` and `cwd`. Set `test_files` to every test
   file this skill wrote or changed. For each new or corrected test, add to `tests`: `id` (as the
   JUnit report will name it), `file`, `wrong_result` (its number in `tests.md`) and
   `expected_result` (a short plain name, with no test code, no file name and no value the builder
   could copy). For each corrected test, also add `{ "id", "file", "reason" }` to `corrected`: the
   reason says what it expected, why that was the wrong result, and what it expects now.

### Output

```json
{"test_command": "pytest tests/ --junitxml=reports/junit.xml",
 "report": {"format": "junit-xml", "path": "reports/junit.xml"},
 "cwd": ".",
 "test_files": ["tests/test_discounts.py"],
 "tests": [{"id": "tests.test_discounts::test_same_code_twice_comes_off_once",
            "file": "tests/test_discounts.py",
            "wrong_result": 1,
            "expected_result": "a code entered twice comes off the total once"},
           {"id": "tests.test_discounts::test_same_code_twice_listed_once",
            "file": "tests/test_discounts.py",
            "wrong_result": 2,
            "expected_result": "a code entered twice is listed once"}],
 "corrected": [],
 "no_test": []}
```

A result for the agent:
`{"mode": "defect", "tests": 2, "corrected": 0, "no_test": 0, "files": ["tests/test_discounts.py"], "missing": []}`.

### Rules

- The test writer is never the builder (C6, F6). It writes tests only.
- From the test writer's part and the understanding's existing tests only (C6, F6). Never the
  builder's part, the builder's code, an eval, the hidden file, the evals folder or an ICE page.
- Every wrong result has a test or a reason (C6, F6). Nothing is made up to cover one.
- Each test calls the code and checks the right result, never the code's text (C6, F6).
- Each existing test that expects the wrong result is corrected, with its reason in `corrected`
  (C6, C10, F6, F8). No other existing test changes.
- Each new or corrected test fails because of the defect; the check's record says so, never this
  skill (C7, F7). A test that passed or could not run comes back in sent-back mode.
- After the check's first run a test changes only in sent-back mode, or when the defect is
  understood again and the tests are updated first (C9, C10).
- Plain words (ASD-STE100) and personas, never a real person's name (C14).

### When it cannot do the work

- `test_tool` does not name the test tool, the command, or how to get a JUnit XML report: write no
  test; return `{"missing": ["<what>"]}`.
- `tests.md` holds no wrong result: write nothing; name it in `missing`.
- A wrong result names no code a test can call it through, and the project's code does not show
  one: add it to `missing` with "no code to call is named for it". Never invent a function name.
- An input path names the builder's part, the builder's code, an eval, the evals folder, the hidden
  file or an ICE page: do not open it, and list it under `refused_inputs`.

### Example

A shop's checkout. The test writer's part holds two wrong results: a code entered twice comes off the
total twice, and the basket lists it twice. The understanding lists two existing discount tests,
neither of which enters a code twice. The skill adds two tests to `tests/test_discounts.py`: each
builds a 50.00 basket, enters SAVE10 twice through `add_code`, and checks the total is 45.00, or that
the basket lists SAVE10 once. Both fail on the code as it is. In another defect of the same shop an
existing test asserted that a code entered twice gives 40.00; the skill changes it to expect 45.00
and writes in `corrected` that it expected the wrong total and why.
