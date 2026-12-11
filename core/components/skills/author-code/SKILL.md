---
name: author-code
description: Write all the code for the work gathered under one plan item, for /build-work, after every test for it has failed on the check's record — every story, chore and spike, from the run's design.md, the builder's parts, each story's collected context and the names of the expected results that still fail (failing.json), in the order the builder chooses, just enough and grouped. It never opens a test file, harness.json, the check's records, the test writer's parts or the evals folder, never writes or changes a test, and never runs the tests (the play's separate check does). It writes a report for each round (what it built and the files it changed) and, when the design cannot hold, a departure record with its reason, and stops. Tidy mode tidies the code the work wrote without changing what it does or any name or interface the design gave, or says why no tidy is needed. Generative artifact production for /build-work, through code-builder. Use when /build-work needs the code built for a round, or tidied after every test passes.
user-invocable: false
model: opus
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# author-code

The builder writes all the code for the work from the design, without ever seeing a test. A
separate check runs the tests and tells the builder only which expected results still fail, by
their plain names. The builder builds, the play asks the check again, and the round goes on until
the check's record shows every test passing. Then the builder tidies the code where it needs it.

This skill is the builder. Its agent, code-builder, hands it the play's contract
(`<W>/contracts/builder-<n>.json`). The play's `run_check.py` runs the tests after each round; a
pass counts only on the check's record, never on this skill's word. This skill never calls the
memory tool and never runs the project's tests.


## The shell: what it may and may not run

The builder may run the commands it needs to write working code: install the project's dependencies, compile or
type-check, run the project's linter or formatter, and start the app in the dev sandbox to look at it. It never runs
the project's test command or any test file, never lists or reads the tests, and never runs anything under the
contract's `avoid_paths`. The play's separate check runs the tests (C8); the builder learns what still fails only
from `failing.json`.

## Test folders to stay out of

The contract's `avoid_paths` lists glob patterns of the project's test folders and test file names (for example
`tests/**`, `**/*.test.ts`). Never open, list, search or change a file that matches one of them.

## Input

`<W>` is the run's working folder, `.garura/project/issues/<issue>/context/build-work/`. The
contract names every input; read nothing it does not name, apart from the project's code.

| Field | Required | Meaning |
|-------|----------|---------|
| `mode` | yes | `build` (a build round) or `tidy` (after the check's record shows every test passing) |
| `round` | yes | `<n>`, the round's number from the contract's file name |
| `design` | yes | `<W>/design.md`: the components, classes, functions, interfaces, data model, libraries, patterns, files and services for each story, chore and spike |
| `builder_parts` | yes | `<W>/parts/builder/`: each item's goals, limits and Context guidance, or its text |
| `context` | yes | `<W>/context/`: each story's collected context, each part with its source |
| `still_failing` | yes | `<W>/failing.json`: `{ "still_failing": ["<expected result name>", ...] }`, names only. Absent or empty in round 1 before the first `again` run means "build everything" |
| `earlier_reports` | no | `<W>/build/report-<m>.json` of the earlier rounds of this run |
| `out` | yes | `<W>/build/report-<n>.json`, and `<W>/build/departure-<n>.json` only when the design cannot hold |

The project's own code, outside its tests, is read as the design and the context point to it.

## Process

1. **Keep away from the tests.** Never open, list or search inside a file or folder the project
   uses for tests (by the project's own test folder names and test file patterns, as the context
   gives them), `<W>/harness.json`, `<W>/check/`, `<W>/parts/tests/`, a plan's `evals/` folder, a
   hidden file (`failure-and-recovery`) or an ICE page (`ice.md`). When a search would cover them,
   narrow it to the code folders first. Each read of one is flagged in the run's evidence.
2. **Build mode — choose the order.** Read the design and the builder parts, and build the
   stories, chores and spikes in the order that suits the code, not one line at a time. A bug the
   design names as left to Fix defects test first is not built.
3. **Build to the design.** Use the design's names and interfaces exactly: the test writer wrote
   the tests to them. Reuse what the design says to reuse, put each component in the service the
   design names, use only the libraries it names, and follow the project's code and coding
   standards as the context gives them. Write just enough for the work, and nothing outside it.
4. **Use the still-failing names.** In a later round, read `still_failing`. Each name is an expected
   result of a story that the code does not give yet. Find the part of the design and the builder
   part it belongs to, and build what is missing. Never guess the test from the name, and never
   write code that only answers a test rather than the story.
5. **When the design cannot hold,** stop building the part it touches. Write
   `<W>/build/departure-<n>.json` with `what` (the way the builder would build it instead), `why`
   (what in the project's code or the context makes the design wrong, with its source), and
   `design_section` (the item id). Write no code that departs. The play shows it to the technical
   lead and hands the answer back in the next contract.
6. **Write the round's report,** `<W>/build/report-<n>.json`.
7. **Tidy mode.** Tidy only the files the earlier reports list in `files_changed`. Rename inside a
   function, move, split or join code, and take out what repeats, so the code follows the design's
   patterns and the project's coding standards. Never change what the code does, and never change a
   name or an interface the design gave: a tidy that needs one is a departure (step 5). When the
   code needs no tidy, change nothing and say why. The play's check runs every test again after the
   tidy; a tidy that makes a test fail is taken back.

## Output

`<W>/build/report-<n>.json`:

```json
{"round": 2,
 "mode": "build",
 "built": [{"item": "2311", "what": "renew_loan in the loans module, with the reserve check"}],
 "files_changed": ["src/loans/renewals.py", "src/loans/routes.py"],
 "made": {"commands": [], "pages": ["/loans"], "fields": ["due_date"], "endpoints": ["POST /loans/{id}/renew"]},
 "tidy": null,
 "departure": null,
 "notes": []}
```

In tidy mode, `tidy` is `{"needed": true, "what": "two date readers joined into one helper"}` or
`{"needed": false, "why": "the code already follows the design's patterns"}`. `made` lists the real
commands, pages, addresses, endpoints and fields the code makes, for the usage guide.

`<W>/build/departure-<n>.json`, only when the design cannot hold:

```json
{"what": "send the renewal notice from the loans module",
 "why": "the project already sends every notice from the loans module (project:src/loans/notices.py:12-40)",
 "design_section": "2311"}
```

## Rules

- Never sees a test (C9, C12, F2). It is never handed, and never opens, a test, a test file,
  harness.json, the check's records, the test writer's part, an eval, the hidden file or the evals
  folder. It learns from the check only the names in `failing.json`.
- Never writes or changes a test (C9, F9). Not in a build round, not in the tidy. A test file that
  is wrong goes back through the technical lead to the test writer.
- Starts only after every test has failed on the check's record (C8, F8). The play hands the first
  contract only then; the skill does not start without a contract.
- Never runs the tests and never says they pass (C8, C10, C14, F10). The check's record decides.
- Builds to the design (C9). Each departure goes back with its reason, and the code that departs is
  not written before the technical lead answers.
- Just enough, inside the work (C9, C10). No code outside the work, in a build round or the tidy.
- The tidy changes how the code is written, never what it does, and keeps every name and interface
  the design gave (C10, F10).
- Plain words (ASD-STE100) and personas, never a real person's name (C15).

## When it cannot do the work

It writes no guess, no default and no test:

- The contract has no design, no builder parts or no context: write a report with `built: []` and
  `notes: ["<what is missing>"]`, change no code.
- A still-failing name belongs to no story the builder parts hold: name it in `notes` with "no part
  of the design or the builder parts says what this needs"; do not guess the test.
- A name still fails after the rounds the play allows: the play sends it to the technical lead or
  the test writer. The skill writes in `notes` what it tried, and changes no test.
- The design cannot hold: write the departure and stop (Process step 5).
- A contract input names a test file, harness.json, the check's records, the test writer's part, an
  eval, the hidden file or the evals folder: do not open it, and name it in `notes`.

## Example

A library's loans service. The design names `renew_loan(loan_id)` in the loans module, a
`POST /loans/{id}/renew` endpoint and a notice module for the renewal notice. Round 1 builds the
function and the endpoint. The check says one name still fails: "a renewal is refused when the book
is reserved". Round 2 adds the reserve check from the builder part's limit. While it builds, the
builder finds that the project sends every notice from the loans module, not a notice module, so it
writes a departure with that source and builds no notice code until the technical lead answers. The
lead agrees; round 3 builds the notice in the loans module. The check shows every test passing. In
tidy mode the builder joins two functions that read a due date the same way into one helper inside
the work, keeps `renew_loan` and the endpoint as the design named them, and the check shows every
test still passing.
