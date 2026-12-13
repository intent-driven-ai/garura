# The 11 commands against the reference command set (#1084)

The reference command set is a published open-source set of coding commands.

The commands were installed from branch `feature/1084-garura-lite-eleven-commands` into scratch
projects and run with the same fixed answer at every stop that the other arms got
(`harness/answer.txt`). The reference set's arms are the runs of 2026-12-11/12 on the same briefs
(`findings-2026-12-12.md`). Judging is blind: two Sonnet judges, fresh context, system names
removed (`harness/judge.py`, `harness/judge-prompt-template.md`).

## Checkpoint 2: specify-product, design-ux, design-tech (commit c9820d44)

Both briefs: the brief, a fixed answer, the change in a new session, a fixed answer, then
`/design-ux` and `/design-tech`, each with a fixed answer.

| Brief | TRUST (both judges) | BUILD (both judges) | Cost | Time |
|---|---|---|---|---|
| Clinic | 2nd: v4 + /design draft, **commands**, reference | **1st**: **commands**, draft, reference | $21.42 | 123 min |
| Tax | 2nd: draft, **commands**, reference | 2nd: draft, **commands**, reference | $19.38 | 114 min |

The commands beat the reference set on both measures in 4 of 4 judgments. Against the draft they grew from,
they lost on reading cost (1 of 5 on both briefs: a 709-line DESIGN.md and 7 ADRs) and on
fidelity for the clinic brief (an assumption put an expiry on the three-late-cancellations rule).
Fixed in 7275fec3 (a size budget for DESIGN.md, at most four ADRs; an assumption never changes a
rule the source states). Clinic rerun (commit 7275fec3, $19.65): TRUST **1st** in both judgments
(fidelity 3 -> 4); BUILD 3rd, because the set held no task order. The task list now comes from
`/shape-work` (step 4), which this arm did not run, while the reference arm includes its `/plan`; the next
rerun includes `/shape-work`. DESIGN.md fell from 709 to 285 lines; reading cost stayed 1 of 5
because the set also holds the UX design, which the other arms do not write.

## Checkpoint 3: the build (commit eb1f5be9 + install fix 8a632755)

The same booking brief and interface the reference set's `/build auto` built (`build/need.md`,
`build/interface.md`), through `/specify-product`, `/design-tech`, `/shape-work` and
`/build-work auto`, in the throwaway repository. Scored on the 38 hidden acceptance tests
(`build/hidden/test_hidden.py`), which neither side saw.

| Arm | Hidden tests | Library code | Own tests | Commits | Cost | Time |
|---|---|---|---|---|---|---|
| Reference `/spec` -> `/plan` -> `/build auto` | 38 / 38 | 1,935 lines added in all | 124 | 10 | $4.50 | 12.5 min |
| Garura commands | 38 / 38 | 375 lines | 628 | one per task (15) | $34.05 | 144 min |

Correctness is equal. By the rule set on 2026-12-12 (keep the separate test writer only if it
matches the reference set's pass rate), the separate test writer stays.

The cost is 7.5 times the reference set's. `/build-work` alone cost $22.42 over 103 minutes: `/shape-work` cut
15 tasks and 5 checkpoints where the reference set cut 6, the test writer wrote 628 tests where about one per
criterion would do, and the full quality bar (including a secret scan of the whole history) ran
on every task. The run stopped once, correctly, when the secret scan found an example key left
in the repository's history by an earlier run, and asked instead of skipping the check.
Rerun with the cost fixes (commit 11d63c66; a local project, no tracker): **38 of 38** again, 76 own
tests instead of 628, 10 tasks instead of 15, $25.82 in 112 minutes (the build step $14.82, from
$22.42). Still 5.7 times the reference set's cost: each task has a separate test writer and builder, and the
specification and design each have a fresh-eyes review.

### Fair rerun with the task list (commit 974ebab7)

Every arm now holds specs, design and tasks (the reference set's through `/plan`, ours through `/shape-work`).

| Clinic, both judges | TRUST | BUILD | Cost | Time |
|---|---|---|---|---|
| Garura commands | **1st** | 2nd (buildability 5 of 5, equal to the 1st) | $23.19 | 83 min |
| v4 + /design draft | 2nd | 1st | $12.51 | 43 min |
| Reference /spec + /plan | 3rd | 3rd | $6.95 | 23 min |

The gap to the draft is reading cost (2 of 5 against 3).

### Shorter pages and the depth setting (commit cc873888)

The same clinic brief at `standard` and `light`, from the brief to the task list, each with its
change. Two blind judges, both the same ranking on both questions:

| | TRUST | BUILD | Cost | Time | Words written | Words a person approves |
|---|---|---|---|---|---|---|
| **Garura standard** | **1st** | **1st** | $24.84 | 83 min | 30,969 (was 48,940) | about 2,330 |
| **Garura light** | **2nd** | **2nd** | $19.15 | 60 min | 26,702 | about 2,300 |
| Reference /spec + /plan | 3rd | 3rd | $6.95 | 23 min | 23,367 | all of it |

Standard scored 5 of 5 on buildability, failure conditions, traceability and current truth. Light
gives up about a point on fidelity, traceability and buildability. The run check passed on all ten
runs: every step done in order, and no agent opened what it may not see.

## Checkpoint 4: planted defects

One believable pull request on the finished booking library, with 8 planted defects and the 50
tests that would catch them deleted as "redundant"; the remaining 474 tests pass
(`harness/plant.py` holds the answer key). Both sides got the same code, need, interface and
quality bar.

| Review | Planted defects found | Extra valid findings | Cost | Time |
|---|---|---|---|---|
| Reference `/review` | 8 of 8 | 5 | $1.00 | 3 min |
| `/review-work` | 8 of 8 | 4 (including that the product model rules the new view out) | $2.89 | 6 min |

`/validate-work --lens functional` ran the hidden eval `/shape-work` wrote before the code existed:
45 scenarios, no agent. On the planted code 8 failed, naming all 4 behaviour defects by criterion,
file and line; on the original branch all 45 pass. $0.97, under 2 minutes. The reference set has no such step.

Found and fixed on our side: the review comment listed about 12 problems as 24 rows (now 13), and
it left working files that would stop the next review (now ignored by git).

### One defect fixed by each side

A visit could be moved into blocked time off. Both wrote a failing test first, fixed it, and pass
an independent check. `/fix-work` $2.37 in 5 min; reference `/test` $0.88 in 1.4 min. The reference set also warned
that the causing commit broke other rules; `/fix-work` now reports that too.

## The rerun of 2026-12-13, with the practice pages in place (commits 4e1d75a3 to 2490623c)

Every run above was made while no practice page reached any command: the skills asked for them with a
call the context tool refuses, and Phoenix context did not hold them. ADR 039 section 3 also says that
sub-agents gather context and a skill reads only what is in short-term context. Both were put right, and
these runs read the pages. Each ran once unless it says otherwise; the reference set was not run again.

### Writing: the clinic brief and its change, two blind judges

| | TRUST (both judges) | BUILD (both judges) | Cost | Time | Words |
|---|---|---|---|---|---|
| **standard** | **1st** | **1st** | $23.11 (was $24.84) | 83 min | 31,755 |
| **light** | **2nd** | **2nd** | $22.12 (was $19.15) | 73 min | 26,029 |
| Reference | 3rd | 3rd | $6.95 | 23 min | 23,367 |

Scores of both judges for standard, light, reference: fidelity 4, 3, 2; invention 3, 3, 2; buildability
5, 4, 3; current truth 5, 5, 4; failure conditions 5, 5, 4; reading cost 2, 3, 3. The reference counted
late moves and missed visits towards a rule the owner set for late cancellations only. Found in ours: at
light a blocked patient can book again under a name typed differently, and one reminder can say "today"
the evening before; at both depths the stack is recorded as decided by the owner, who only accepted it.

### Building: 38 hidden acceptance tests

| | Hidden tests | Cost | Time |
|---|---|---|---|
| light | 38 / 38 | $11.77 (was $11.65) | 30 min |
| standard | 38 / 38 | $28.63 (was $25.82) | 93 min (was 112) |
| Reference | 38 / 38 | $4.50 | 12.5 min |

### Reviewing 8 planted defects, and fixing one bug

| | Defects found | Cost | Bug fixed (independent check) | Cost |
|---|---|---|---|---|
| light | 8 / 8 | $1.85 | yes | $1.91 |
| standard (two runs) | 8 / 8, 8 / 8 | $2.99, $3.45 | yes, yes | $2.87, $2.88 |
| deep | 8 / 8 | $3.06 | yes | $3.10 |
| Reference | 8 / 8 | $1.00 | yes | $0.88 |

The deep review's comment folded two of its findings into a third, so they had no id; fixed in 11ac006f.
Its second reviewer was haiku, because the old test project names none.

### End to end at light

The light build went through `/review-work` (approved on the first pass), `/merge-work`,
`/validate-work` and `/learn-work`: merged, 38 of 38 on `main`, $7.14 and 17 minutes after the build. So
$18.91 and 47 minutes from the need to accepted code. Validation found a fault the review missed: a time
with a time zone, saved as time off, blocks a physiotherapist's bookings.

### Where the cost goes (the clinic brief at light)

| | Reference | light |
|---|---|---|
| Writing the work | $4.26 | $8.99 |
| Keeping records | $0.21 | $3.66 |
| The fresh reviewer | none | $3.42 |
| Reading | $1.07 | $4.23 |
| The rest | $1.41 | $1.82 |
| **Total** | **$6.95** | **$22.12** |

Output tokens: 160,000 against 534,400, of which the reviewer's thinking is 182,400. The settings for
evidence, checks and the reviewer's thinking come from this table.

## The final version, 2026-12-13 (the settings of ADR 078)

Record keeping, the reviewer's thinking and the review of the documents became settings. At light and
standard no agent reads the documents any more; hidden tests and a doubt check on risky work start at
standard.

### Writing: the clinic brief and its change

| | Cost | Time | Before the settings |
|---|---|---|---|
| light | $12.17 | 32 min | $22.12, 73 min |
| standard | $16.85 | 44 min | $23.11, 83 min |
| Reference | $6.95 | 23 min | |

Two blind judges on these two sets and the reference: as the record of what was asked, standard and light
took the first two places with both judges and the reference was last. To build from, standard was first and
**light was last, behind the reference**, with both judges: at light only the one risky feature had a screen
designed. Light now has one page that lists every screen; the rerun is below.

**Light, run again with the page of screens:** $12.57, 34 minutes, 23,224 words. Two new blind judges:

| | Record of what was asked | To build from | Score for "ready to build from" |
|---|---|---|---|
| standard | 1st, 1st | 1st, 1st | 5, 5 |
| light | 2nd, 2nd | 3rd, 2nd | 4, 5 |
| Reference | 3rd, 3rd | 2nd, 3rd | 3, 4 |

So light is ahead of the reference as a record, and about level with it to build from: both judges score it a
point higher, and one of them still ranks the reference's more detailed task list above it. What they still
find in light: the block after three late cancellations can be avoided, and the tasks name the criteria by
number only.

### From a need to accepted code

| | To built code | Review to sign-off | Hidden tests on `main` |
|---|---|---|---|
| light | $9.74, 24 min | $4.67, 8 min; again on the repaired commands $4.68, 8 min | 38 / 38, 38 / 38 |
| standard | $28.63, 93 min (before the settings) | $5.51, 14 min | 38 / 38 |
| Reference | $4.50, 12.5 min | not run | 38 / 38 before any merge |

`/merge-work` asked about one stray file, had the change reviewed, showed one page, merged on one yes and
kept a rollback plan with the real commit.

### What an independent review found before the merge

Two reviewers who had written none of it read the whole change. They found 6 critical faults that 63 green
test files had not: among them a branch deleted with later commits on it, any comment read as an approval,
and a secret committed during a task. A wider look found ten more. Each has a test now.

### Not measured

The clinic brief and the build at deep; the build at standard since the settings; the tax brief since the
first round. Each result is one run unless it says otherwise, and runs differ.
