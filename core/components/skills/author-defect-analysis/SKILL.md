---
name: author-defect-analysis
description: Understand one reported defect, for /fix-work, before any test or fix code is written — match it to the feature of the product model it breaks (by the model's feature pages and spine ids), list each test the project already has for that behaviour with why it passes while the defect is there, and trace the root cause to the file, the logic and why it is wrong, in its own words and never the report's. Writes the understanding (understanding.json) and its two parts — the builder's part (the feature, the cause, the files to change and what the fix changes, naming no test) and the test writer's part (each wrong result and the right one, and each existing test that expects the wrong result). A defect that no feature covers is named as a new need for Specify the product, and nothing else is written. A second defect found on the way is named for a person to report, never fixed. It writes no design document, no steps for the builder and no test, and changes no code and no test. Reads only the report, the model pages and the project's code, history, tests and memory that its agent hands it. Generative artifact production for /fix-work, through test-engineer, on the model the test-model setting names. Use when /fix-work needs a defect understood, or understood again after the builder's tries ran out.
user-invocable: false
model: sonnet
allowed-tools: Read, Write, Glob, Grep, Bash
---

# author-defect-analysis

Before anyone writes a test or a line of fix code, the developer who will write the defect's tests
understands it: which feature of the product model it breaks, which tests the project already has
for that behaviour and why they pass while the defect is there, and what in the code is wrong. This
skill writes that understanding. It is never the builder of the same fix, and it runs on the model
or service the `fix-work.test-model` setting names.

It writes only what the fix needs, in two parts that two different developers read: the builder's
part, which names no test, and the test writer's part. It writes no design document and no steps for
the builder; the builder chooses its own order.

Its agent, test-engineer, finds the report, the model's pages, the project's code, history and tests,
and the memory that bears on them, through the memory tool, and hands this skill files. This skill
never calls the memory tool. When a point is not in what it was handed, it says so; it never answers
from what it knows by itself.

## Input

`<W>` is the run's working folder, `.garura/project/issues/<issue>/context/fix-work/`.

| Field | Required | Meaning |
|-------|----------|---------|
| `round` | yes | `1` for the first understanding; `2`, `3`, ... when the defect comes back after the builder's tries ran out |
| `report` | yes | The defect report as it was given (the issue's title and text, copied into `<W>`) |
| `model` | yes | The product model as the agent copied it: the spine's feature and capability entries (with their ids) and the feature and capability pages (`feature.md`, `capability.md`). Never an ICE page |
| `project` | yes | What the agent found in the project: the code paths that bear on the report, the history (`git log`, `git blame` lines) and the existing tests for the behaviour, with the check's baseline record when it has run |
| `memory` | no | Files the agent copied from memory into the issue's short-term memory (coding standards, earlier defects, the ontology's rules for a feature and a bug) |
| `earlier` | yes when `round` > 1 | The earlier understanding (`<W>/understanding.json`, or `-<n>.json`) and the names of the results that still failed after the tries |
| `out` | yes | `<W>/understanding.json` (round 1) or `<W>/understanding-<round>.json`, and `<W>/parts/` |

## Process

1. **Read only what the agent handed over,** and the project's code it points to. Never open a
   plan's `evals/` folder, an eval, a hidden file (`failure-and-recovery`) or an ICE page (`ice.md`).
   Change no file outside `<W>`.
2. **Say what is wrong, in one sentence of your own.** Keep what the person saw (the symptom) apart
   from what makes it happen (the cause). Each thing the person saw that should be different is one
   wrong result: what the code gives now, and what it should give.
3. **Match the feature.** Read the spine's features and their pages, and find the one feature whose
   page says what the person was trying to do. Name it by its spine id and its page. When two
   features could own it, choose the one whose page names the behaviour, and say why in `sources`.
4. **When no feature covers it,** the report asks for something the product was never meant to do.
   Set `outcome` to `new_need`, write the need in the person's own words in `new_need`, record in
   `sources` which features were read and why none covers it, and stop. Write no cause, no existing
   tests, no files to change and no parts. It is a need for Specify the product, not a defect.
5. **Find the tests that exist.** Search the project's tests for the behaviour (by the feature's
   words, the function names on the cause's path, and the test files near the code). For each one,
   write why it passes while the defect is there: what it does not try that the report did. Leave
   none out. A test that asserts the wrong result is one the test writer must correct: mark it in
   the test writer's part.
6. **Trace the cause.** Walk from where the wrong result shows back through the code, with Grep,
   Read, `git log` and `git blame`, to the logic that is wrong. Name the file, say what that logic
   does, and say why it gives the wrong result. Use your own words: never copy a run of the report's
   words, and never restate the report's title as the cause. A cause that names no file and no logic
   is not a cause.
7. **Name the files to change.** List each file the fix must change, and in a sentence each, what
   changes in it. Name what changes, not how to type it and not in what order.
8. **A second defect found on the way** is written under `found_on_the_way`, in a sentence a person
   can file as its own report. It gets no wrong result, no test and no file to change.
9. **Name the source of each part.** Each part of the understanding (the feature, each existing
   test, the cause, each file to change) has a `sources` entry: the report, the model page, the code
   with its lines, the history, or a memory file. A part with no source is taken out. A point no
   source answers goes in `open`: write `{"point": "<what is not known>", "memory_update": null}` and
   return it under `to_raise` with a draft answer and where it came from; the agent raises the
   memory update and writes its id into `memory_update`. Never fill it with a default or a guess.
10. **Write the two parts** (see Output). Read each one again as its reader would before writing it.
11. **When the defect comes back** (`round` > 1), read the earlier understanding and the names that
    still fail. Find what the earlier cause missed (a second path, a second file), and write a new
    understanding as `understanding-<round>.json` and new parts. Leave the earlier file as it is, and
    say in the result what changed and why. The test writer updates the tests before the builder
    tries again.

## Output

`<W>/understanding.json` (or `understanding-<round>.json`):

```json
{"outcome": "fix",
 "feature": {"id": "apply-discount-code", "page": "checkout/apply-discount-code/feature.md"},
 "new_need": null,
 "cause": {"file": "src/checkout/discounts.py",
           "logic": "add_code puts each code a guest enters on the basket's list of codes, and the total takes off the amount of every entry on that list",
           "why": "add_code never looks at the list before it adds, so a code entered a second time is on the list twice and its amount comes off twice"},
 "existing_tests": [
   {"id": "tests.test_discounts::test_code_lowers_total", "file": "tests/test_discounts.py",
    "why_it_passes": "it enters one code once, so the list never holds the same code twice"},
   {"id": "tests.test_discounts::test_two_codes_stack", "file": "tests/test_discounts.py",
    "why_it_passes": "it enters two different codes, each once"}],
 "files_to_change": ["src/checkout/discounts.py"],
 "found_on_the_way": ["The order summary shows a code whose end date has passed as still applied, while the total no longer takes it off."],
 "sources": [{"part": "feature", "source": "model:checkout/apply-discount-code/feature.md"},
             {"part": "cause", "source": "project:src/checkout/discounts.py:41-58"},
             {"part": "existing_tests", "source": "project:tests/test_discounts.py:10-38"},
             {"part": "files_to_change", "source": "project:src/checkout/discounts.py:41-58"}],
 "open": []}
```

For a new need: `"outcome": "new_need"`, `"feature": null`, `"new_need": "<the need, in the person's
words>"`, `"cause": null`, and empty `existing_tests`, `files_to_change` and `found_on_the_way`;
`sources` says which features were read.

`<W>/parts/builder.md` — what the builder reads, and nothing else about the defect:

```markdown
# Builder's part

## Feature
Apply a discount code (apply-discount-code)

## Cause
In src/checkout/discounts.py, add_code puts every code a guest enters on the basket's list, without
looking at the list first. A code entered twice is on the list twice, and its amount comes off the
total twice.

## Files to change
- src/checkout/discounts.py: a code that is already on the basket's list is not added again.
```

It names no test id, no test file, no reason a test passes, no wrong result by its number, has no
"Expectation" heading and no numbered list of steps. Use bullets, never `1.` `2.`.

`<W>/parts/tests.md` — what the test writer reads to write the tests:

```markdown
# Test writer's part

## Wrong result 1
Wrong: a guest who enters the code SAVE10 twice on a 50.00 basket pays 40.00.
Right: the guest pays 45.00; the code comes off once.
Seen through: add_code and the basket's total, in src/checkout/discounts.py.

## Wrong result 2
Wrong: the basket lists SAVE10 twice after it is entered twice.
Right: the basket lists SAVE10 once.
Seen through: the basket's list of codes.

## Existing tests that expect the wrong result
None.
```

When an existing test asserts the wrong result, name it under the last heading with the line that
expects it and the right result, so the test writer corrects it.

A result for the agent:
`{"outcome": "fix", "round": 1, "feature": "apply-discount-code", "wrong_results": 2, "existing_tests": 2, "files_to_change": 1, "found_on_the_way": 1, "to_raise": [], "changed_since_earlier": null}`.

## Rules

- The one who understands the defect is never its builder (C2, C6). This skill writes the
  understanding only.
- A feature is named, or the outcome is a new need (C2, F1). A defect no feature covers is never
  fixed; nothing but the new need is written for it.
- The cause is the skill's own words, with a file, the logic and why it is wrong (C2, F2). No run of
  the report's words is copied into it.
- Every test that exists for the behaviour is listed, with why it passes (C2, F2).
- The builder's part names no test and no reason a test passes (C4, F3). The test writer's part holds
  the wrong results and the tests that expect them.
- No design document, no steps, no test, no code change (C4, F3).
- Every part has a source; a point no source answers stays open with a memory update (C3, F4).
- A second defect is named for a person to report, never fixed (C4, F12).
- Plain words (ASD-STE100) and personas, never a real person's name (C14).

## When it cannot do the work

It writes no guess and no default:

- The report names no wrong result a person could see (only "it is broken"): write nothing; return
  `{"missing": ["what the person saw and what they expected"]}` so the agent asks.
- The model holds no spine or no feature pages: write nothing; return `{"missing": ["the product
  model"]}`. Never call a defect a new need because the model could not be read.
- The trace does not reach a file and its logic after two passes: write `open` with the point and
  return it under `to_raise`; write no cause and no parts.
- An input path names an eval, the evals folder, the hidden file or an ICE page: do not open it, and
  list it under `refused_inputs`.

## Example

A shop's checkout. A guest writes that the total drops too far when they type the same discount code
a second time. The skill reads the spine and the checkout pages, and the feature "Apply a discount
code" says what the guest was doing. Two tests for discounts exist and pass: one enters one code
once, one enters two different codes. Neither enters a code twice, and that is why they pass. The
trace leads from the basket's total to `add_code` in `src/checkout/discounts.py`, which adds a code
to the basket's list without looking at the list first, so the total takes the amount off twice. The
skill names that one file. On the way it sees that the order summary still shows an expired code as
applied; it names that under `found_on_the_way` and does nothing else with it. It writes two wrong
results for the test writer (the total, and the list of codes) and a builder's part with the
feature, the cause and the one file, and no test.

The same week a guest asks for the checkout to split a bill between two cards. No feature of the
checkout pays with more than one card, and the payment pages say nothing of it. The skill writes
`"outcome": "new_need"` with the guest's words and the features it read, and writes no cause, no
tests and no parts. Nothing is fixed; the need goes to Specify the product.
