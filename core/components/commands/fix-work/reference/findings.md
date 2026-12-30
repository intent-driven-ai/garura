# Fix a finding of the open review (S17, S18, S19)

`/review-work` asked for changes and the person said to fix them. The fix belongs to the change under
review, so it lands on the pull request's own branch, and the next review finds it there. `<C>`, `<S>`,
`<I>` and `<W>` are as in `SKILL.md`.

## Which finding, and where

`findings.py pick` answered in step 1. Tell the person its `plain` line, then:

- `ok: false`: stop. The finding is unknown, already fixed or accepted, or the words fit two of them
  (`candidates`). `plain` says which, and nothing was changed.
- `nothing_left: true`: stop, unless the person also told you of something that is wrong.
- `on_branch: false`: the tree must be clean; then `git switch <branch>`. Never cut a branch, never file
  an issue: the issue is the pull request's (`issue`).

**Several findings have one analysis, one page and one yes (S24).** With more than one of them, first:

1. `python3 <C>/scripts/findings.py together --findings <F1,F3> --issue-dir <I>` writes `<W>/report.md` with all of them. `alone` true: go on below,
   without this list. Then `run_check.py start --new`, as below.
2. The `defect-analyst` works as step 2 of `SKILL.md` says, with `<W>/findings.json` among its inputs, and the check gets `--findings <F1,F3>`. A
   risky one makes the whole risky: one approach, one doubt.
3. The page and the yes, as in step 2 of `SKILL.md`: one page for all of them.

Then fix them one after the other. **Each finding is a run of its own**, from its start to its commit. After one yes for several, `take` cuts the finding's
own parts out of the analysis, `start` says `approved`, and no analyst starts and nobody is asked again; a finding the analysis found nothing to
fix for is refused with its question, which goes in the reply:

1. `python3 <C>/scripts/findings.py take --finding <F-id> --issue-dir <I>`. It writes `<W>/report.md` and
   `<W>/finding.json`: the finding's `kind`, its place, the reviewer's suggested fix (a lead to check, not
   the cause) and `start_head`, the commit this finding starts from.
2. `python3 <S>/run_check.py start --new --command fix-work --issue-dir <I> [--depth <the level typed>]`
3. The steps of its kind, below. A finding that stops and left its last attempt in the tree ends the whole
   run there, since the next one must start clean. The reply says which were fixed and which were not.

When the proof shows that the review read the kind wrongly, `findings.py take --kind <kind>` writes the
finding again, and the run goes on from the analysis (or the restore) of that kind, its stop included.

## Wrong behaviour (`kind: behaviour`)

Steps 2 to 6 of `SKILL.md`, as for any defect: reproduce it, see a test fail, make the smallest fix. When the
analysis ends with the outcome `test` (the code is right, only its test is missing), take it
again with `--kind test` and go on there.

## A missing or weak test (`kind: test`, S18)

The code is right, so no test can fail on it today. The proof goes the other way round: the test passes on
the code as it is, and fails when the line it guards is broken.

1. **Analyse.** The `defect-analyst` works as step 2 of `SKILL.md` says, with `<W>/finding.json` among its inputs. Its
   outcome is `test`: the criterion, and in `guarded` the one line that gives the behaviour and what it reads broken.
   Check it with `check_analysis.py`, which says the settings, and take the stop, as in step 2 of `SKILL.md`.
2. **Write the test.** The `test-engineer` writes it at every value of `checks.test-writer`: no code is written here, so
   nothing is kept apart from it. From its brief:
   `python3 <S>/agent_brief.py --agent test-engineer --job guard --run <W> --input "what to check"=<W>/parts/tests.md --input "the feature page"=<page> --text <C>/reference/guard-request.md`
   Never tell it the guarded line or the break.
3. **Show the bug first**: `python3 <C>/scripts/guard_check.py --analysis <W>/analysis.json --cmd "<focused command>"
   --log-dir <W>/checks --out <W>/checks/guard.json`. It breaks the line in a throwaway copy, never in the
   person's files. Not `ok`: read `plain`. Green on the broken copy: the test goes back to its writer, told in
   the product's words what it must notice and never the line. Red on the code as it is: the behaviour is
   wrong; take it again with `--kind behaviour`. At most `tries` rounds, then stop and ask.
4. Freeze the test (`check_scope.py snapshot`, with `--analysis` and `--shows` as in step 3 of `SKILL.md`), then the scope, the floor and the tests `checks.test-scope` picks as in
   step 5 of `SKILL.md`. The scope is empty: any change to the product's code fails the check.

## A lowered quality bar (`kind: bar`, S19)

1. No agent starts here: nothing is analysed or written. Alone, write the page by
   `_shared/asking-a-person.md` from what `finding.json` says was lowered and what comes back, check it with `stop_page.py`,
   and take the stop first. On a no, record it with `--declined` and stop: nothing is put back.
2. `python3 <C>/scripts/restore_bar.py --finding <W>/finding.json --out <W>/checks/restore.json` puts the
   threshold, the test or the rule back from git, as it was before the change, and runs the floor guard again,
   also when `checks.quality-guard` is off: this one finding of it is what the person asked to have fixed.
   `by_hand` names a place git holds no earlier line for: take the skip or the suppression off by hand, that line
   and nowhere else (the one edit this command makes itself, since a script names it exactly), and run it again with `--check`. When the new code itself is unfinished (a stub, an error
   that is swallowed), there is nothing to put back: take it again with `--kind behaviour`.
3. The scope: `check_scope.py check --restored <W>/checks/restore.json --start-head <start_head> --issue <n>
   --work <W> --out <W>/checks/scope.json`. Then the tests `checks.test-scope` picks, as in step 5 of `SKILL.md`. A suite that fails
   now shows what the lowered bar was hiding: put nothing down again, stop and ask, and name what fails.

## The commit, and what comes next

One commit for each finding, as in step 6 of `SKILL.md`, with no tick: its type is `fix`, its subject says
what now holds and ends with the finding and the issue, `fix(refunds): pay a refund once (F3, #12)`, or `(F3, PAY-123)`, and `(F3)` alone when `start` printed no `named`. Its
body says how it was proved: "the test failed before the fix and passes after it", "the test fails when the
line it guards is broken", or "the quality bar stands as it did before the change". Confirm it with
`fix_run.py check-commit --start-head <start_head> --issue <n> --finding <F-id>`, with `--tests` and `--scope`
for wrong behaviour, `--tests` alone for a test, `--scope <the files of restore.json>` for the bar.

At `full` the run record is `<evidence>/fix-work-<YYYYMMDD-HHMMSS>.md`, with seconds, since two findings can end in
one minute. Its first line names the finding and the pull request, and so do the first words of a summary.

Reply with each finding by its id: what was wrong, what holds now, how it was proved. `/merge-work` comes
next: its review pushes the commits, checks these findings and reads what changed since, and then the change lands.
`/review-work` does the review alone.
