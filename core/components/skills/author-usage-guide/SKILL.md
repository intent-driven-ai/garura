---
name: author-usage-guide
description: Add the built stories of the work gathered under one plan item to the slice's one usage guide, for /build-work — the guide at .garura/project/plans/<home-plan-id>/guides/<slice-slug>.md, which says what kind of surface the slice is on, how to reach it, and, for each built story, the steps a person takes there, with the real names of the commands, pages, addresses and fields the build made, read from the build's reports and the code. It writes a new guide when the slice has none, adds a section for each built story, and changes a section already there only when what it describes changed. The guide says how to use the work, never whether it works, so it holds no test result and no expected result. It never reads or writes in the evals folder, and never reads the hidden file, a test or an ICE page. Generative artifact production for /build-work, through code-builder. Use when /build-work needs the usage guide written or added to after the build.
user-invocable: false
model: sonnet
allowed-tools: Read, Write, Edit, Glob, Grep
---

# author-usage-guide

A slice has one usage guide. Later, the slice's eval reaches the built work only through it: the
eval names what only the build makes (a command, a page address, a field) in square brackets, and
the guide says what each real thing is called. So the guide must name the real things the build
made, and nothing else.

This skill writes the guide after the build. Its agent, code-builder, hands it the files. The
play's `check_guide.py` checks the guide after it. This skill never calls the memory tool.

## Input

`<W>` is the run's working folder, `.garura/project/issues/<issue>/context/build-work/`.

| Field | Required | Meaning |
|-------|----------|---------|
| `tree` | yes | `<W>/tree.json`: the items of the run. Each item whose kind is story is a built story |
| `slice` | yes | `<W>/slice.json`, written by the play's `gather_tree.py` from the plan file and the model's slice entry: each slice's id, slug, title, surface kind, home plan and the stories under it |
| `guide` | yes | The guide's path, `.garura/project/plans/<home-plan-id>/guides/<slice-slug>.md`. It may not exist yet |
| `design` | yes | `<W>/design.md`: read only each story's `### Surface` part |
| `builder_parts` | yes | `<W>/parts/builder/`: each story's title and goals |
| `reports` | yes | `<W>/build/report-<n>.json` of the run: `built`, `files_changed` and `made` (the real commands, pages, addresses, endpoints and fields) |

The code the reports list in `files_changed` is read to confirm each name.

## Process

1. **Keep away from the evals.** Never open or list a plan's `evals/` folder, an eval file, a
   hidden file (`failure-and-recovery`), a test file, `<W>/harness.json`, `<W>/check/`,
   `<W>/parts/tests/` or an ICE page (`ice.md`). Write only at the `guide` path, which is in the
   home plan's `guides/` folder and never under `evals/`.
2. **Find the real names.** For each built story, take the commands, pages, addresses, endpoints
   and fields from `made` in the reports, and confirm each one in the code the reports list. A name
   the code does not hold is not used.
3. **Read the guide that is there,** if any. Keep every section as it is, word for word, unless
   what it describes changed in this run (a command or field the code renamed or took out, as the
   reports and the code show). Then change only the lines that changed.
4. **Write the head** when the guide is new:
   - `# <slice title>`
   - `Surface: <kind>`
   - `How to reach it: <the command to run, the page address or the endpoint address, as built>`
   When the guide exists, change the head only when how to reach the slice changed.
5. **Write one section for each built story** that has none: `## <story-id> — <title>`, then a
   numbered list of the steps a person, or a system, takes on the surface, from the design's
   surface part, with the real names in backticks. Each step says what to do and where, never what
   comes out. For a story that changed nothing on the surface, write one step that says so and why.
6. **Search what you wrote.** Take out any test result, pass or fail count, expected result, and
   any line that reads like a check ("expected", "should", a line that starts with Given, When or
   Then). A step says what to do: "Type the member number in `Member number` and press `Renew`".

## Output

The guide, at `.garura/project/plans/<home-plan-id>/guides/<slice-slug>.md`:

```markdown
# A member renews a loan online

Surface: browser page
How to reach it: open `/loans` and sign in as a member.

## 2311 — A member renews a loan

1. Open `/loans`.
2. Find the loan in the `Your loans` list.
3. Press `Renew` beside it.
```

A result for the agent:
`{"guide": "<path>", "added": ["2311"], "changed": [], "kept": ["2305"], "names": ["/loans", "Renew", "Your loans"], "missing": []}`.

## Rules

- Only from the build (C11, F11). Every command, page, address and field in the guide is one the
  build made, as the reports and the code show.
- One guide for the slice, in its home plan's guides folder, never in the evals folder, never kept
  twice (C11, F11).
- How to use it, never whether it works (C11, F11). No test result, no expected result.
- Never reads the eval, the hidden file, the evals folder, a test or an ICE page (C9, C12, F2).
- A section already there changes only when what it describes changed (C11).
- A built story always gets its steps (C11, F11).
- Plain words (ASD-STE100) and personas, never a real person's name (C15).

## When it cannot do the work

It writes no guess and no default:

- `slice` gives no slug, title or surface kind: write no guide; return `{"missing": ["<what>"]}`.
- A built story's reports list no name in `made`, and the code shows none: write its section with
  the steps the design's surface part gives, and list the story under `missing` with "the build
  names no command, page or field for it". Never invent a name.
- The `guide` path is under an `evals/` folder or outside a plan's `guides/` folder: write nothing;
  return the path under `missing` with "not a guides folder".

## Example

A clinic's booking slice on a browser page. Two stories are built: "A patient books a free slot" and
"A patient gets a reminder". The reports name the page `/book`, the fields `Doctor`, `Time` and
`Phone number`, and the button `Book`. The guide gets the head (`Surface: browser page`,
`How to reach it: open /book`), a section for the first story (open `/book`, pick a doctor in
`Doctor`, pick a free time in `Time`, type a number in `Phone number`, press `Book`), and a section
for the second (book a slot for the next day as above, with a number in `Phone number` that takes
text messages). Neither section says what the patient will see. When a third story, "A patient moves a booking", is built in a later run, its section
is added and the first two stay word for word.
