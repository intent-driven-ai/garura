# The 11 commands against Addy Osmani's agent-skills (#1084)

The commands were installed from branch `feature/1084-garura-lite-eleven-commands` into scratch
projects and run with the same fixed answer at every stop that the other arms got
(`harness/answer.txt`). Addy's arms are the runs of 2026-12-11/12 on the same briefs
(`findings-2026-12-12.md`). Judging is blind: two Sonnet judges, fresh context, system names
removed (`harness/judge.py`, `harness/judge-prompt-template.md`).

## Checkpoint 2: specify-product, design-ux, design-tech (commit c9820d44)

Both briefs: the brief, a fixed answer, the change in a new session, a fixed answer, then
`/design-ux` and `/design-tech`, each with a fixed answer.

| Brief | TRUST (both judges) | BUILD (both judges) | Cost | Time |
|---|---|---|---|---|
| Clinic | 2nd: v4 + /design draft, **commands**, Addy | **1st**: **commands**, draft, Addy | $21.42 | 123 min |
| Tax | 2nd: draft, **commands**, Addy | 2nd: draft, **commands**, Addy | $19.38 | 114 min |

The commands beat Addy on both measures in 4 of 4 judgments. Against the draft they grew from,
they lost on reading cost (1 of 5 on both briefs: a 709-line DESIGN.md and 7 ADRs) and on
fidelity for the clinic brief (an assumption put an expiry on the three-late-cancellations rule).
Fixed in 7275fec3 (a size budget for DESIGN.md, at most four ADRs; an assumption never changes a
rule the source states). Clinic rerun (commit 7275fec3, $19.65): TRUST **1st** in both judgments
(fidelity 3 -> 4); BUILD 3rd, because the set held no task order. The task list now comes from
`/shape-work` (step 4), which this arm did not run, while Addy's arm includes his `/plan`; the next
rerun includes `/shape-work`. DESIGN.md fell from 709 to 285 lines; reading cost stayed 1 of 5
because the set also holds the UX design, which the other arms do not write.

## Checkpoint 3: the build (commit eb1f5be9 + install fix 8a632755)

The same booking brief and interface Addy's `/build auto` built (`build/need.md`,
`build/interface.md`), through `/specify-product`, `/design-tech`, `/shape-work` and
`/build-work auto`, in the throwaway repository. Scored on the 38 hidden acceptance tests
(`build/hidden/test_hidden.py`), which neither side saw.

| Arm | Hidden tests | Library code | Own tests | Commits | Cost | Time |
|---|---|---|---|---|---|---|
| Addy `/spec` -> `/plan` -> `/build auto` | 38 / 38 | 1,935 lines added in all | 124 | 10 | $4.50 | 12.5 min |
| Garura commands | 38 / 38 | 375 lines | 628 | one per task (15) | $34.05 | 144 min |

Correctness is equal. By the rule set on 2026-12-12 (keep the separate test writer only if it
matches Addy's pass rate), the separate test writer stays.

The cost is 7.5 times Addy's. `/build-work` alone cost $22.42 over 103 minutes: `/shape-work` cut
15 tasks and 5 checkpoints where Addy cut 6, the test writer wrote 628 tests where about one per
criterion would do, and the full quality bar (including a secret scan of the whole history) ran
on every task. The run stopped once, correctly, when the secret scan found an example key left
in the repository's history by an earlier run, and asked instead of skipping the check.
Cost fixes are in progress; a rerun follows.

## Checkpoint 4 and end to end

Pending: planted defects against `/review-work` and `/validate-work` beside Addy's `/review`;
the build carried on through review, merge, validation and learning.
