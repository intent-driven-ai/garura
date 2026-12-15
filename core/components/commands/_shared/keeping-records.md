# Keeping records at `full`

`run_check.py start` prints `evidence`: `off`, `summary` or `full`. This page is for `full` alone; at
`off` and `summary` no command opens it, and nothing on it is done. `<I>`, `<W>` and `<S>` are the ones
of the command, and `<checkpoint>` and `<evidence>` are the places `start` printed.

1. **The status.** After each step, rewrite `<checkpoint>/<command>.json` with the keys the command names,
   and keep the ones that are there. A script the command names for it writes it instead. When it
   names a step that is not done, say where the last run stopped and go on from there.
2. **What a decision rests on.** A skill writes each decision that rests on a practice page to
   `<W>/rests-on/<skill>.json`; write the `rests_on` an agent answers with to
   `<W>/rests-on/<agent>.json` (with `-<task>` when it worked on one task).
3. **The stop.** Run `stop_page.py` on the draft before you show the page, and show `<W>/stop.md`. With
   the stop off, record it: `python3 <S>/run_check.py stop --command <command> --issue-dir <I> --skipped`.
4. **The run record.** Write what the command's last step lists to `<evidence>/<command>-<YYYYMMDD-HHMM>.md`,
   in plain words: what the run read, did, decided (each with what it rests on) and left open.
5. **The close.** `python3 <S>/run_check.py check --command <command> --issue-dir <I> --record <that file>`
   adds the settings and the result to the record, and sets the status to `done` only when every step
   left its output, in order, the stop was answered or skipped by its setting, and no agent opened what
   it may not see. Not `ok`: do the step it names and run it again. What cannot be put right leaves the
   run **incomplete**, and the reply says what is missing. Never write `done` by hand.
