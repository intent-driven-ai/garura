# The doubt check on risky work

`build-work` opens this page for a task, and `fix-work` for a fix, whose words the scripts marked as risky (`risk_words`:
sign-in, permissions, secrets, payments, a deletion, a data migration, a deploy or anything `git revert` cannot undo). No
code is written before the person's yes. `<T>` is `<W>/task-<id>/` for a task and `<W>/` for a fix; a call for a fix leaves
`--task <id>` out. The author is the role that does the work: the `code-builder` of the task, the `defect-analyst` of the fix.
The command writes none of it: it starts the agents, runs the scripts and shows the page.

**First, is there a yes already?** When `start`, or the task's `begin`, printed `approved` ("You approved this on <date>"), the
person said yes in an earlier run and nothing it was given to changed. Say that line, do none of the steps below, write no
approach, and go straight to the tests; the approach stands in `<T>/approach.md`. Only when the person wants another
approach do the steps follow. Without that line they all follow, also when an older yes is there: a changed approach is
doubted anew, `checks.doubt-check` times, before the person is asked. A later run takes a yes only when the session records on this
computer show it as the person's first whole reply to that page; else the person is asked again, and of a yes nobody can prove
the page quotes nothing.

1. **The author writes the approach**, or says the work is not risky. Its brief asks for `<T>/approach.md` with two parts
   and nothing else. `## Approach`: what it means to do, in three to five sentences. `## Contract`: what it must meet, a
   bullet each, word for word: the criteria and "Must never" lines with their ids, what the design says about this part,
   each line of `revert_flags`. No reason for it, never that it is right: the reviewer must not know. When the work does
   not really touch the risk, the author writes no approach and hands in a `says` that starts "Not risky:" with why; the
   command passes those words on as `--not-risky "<why>"`, and nothing below follows.
2. **Have it doubted**, with `checks.doubt-check` on `once` or `twice`. `python3 <S>/doubt.py brief --command <command>
   --issue-dir <I> --task <id>` writes the brief. Refused: the author puts right what it names (a new brief of the same
   job). Start the `fresh-eyes-reviewer` agent on `models.reviewer` with the `prompt` line it prints and no other word, at
   the `effort` it prints. When it ended: `handoff.py next --role fresh-eyes-reviewer`, then `python3 <S>/doubt.py keep
   --command <command> --issue-dir <I> --task <id>`, which writes its findings to `<T>/doubt.md`.
3. **The author classes each finding** and keeps the approach right: a real fault changes the approach; a trade-off keeps
   it, and the page says what it costs; noise is dropped, with why. The findings are no verdict: the author decides. It is
   the same job, so the author is woken when `wake` says so, else a new one starts with the files.
4. **On `twice`, a second look**, also when nothing changed: step 2 again. The approach says nothing of what was found or
   changed, so the new reviewer never knows that another one looked; `keep` writes `<T>/doubt-2.md`, and step 3 follows.
   There is no third look.
5. **The page.** For a fix the author puts what each look found into the analysis, under `doubt`: `{"look": 1, "found": "...", "then": "<its class, and what
   changed because of it>"}` for each finding, and changes the approach and whatever else follows from it there; `analysis.py page --command fix-work --issue-dir <I> --doubt` makes the page from
   it, with the findings under Context. For a task the author writes `<T>/stop-draft.md` by `_shared/asking-a-person.md`: "What you approve" says the
   approach as it is now, and what cannot be undone; a part `## What the doubt check found` holds each finding in a line,
   with its class and what changed because of it, or that it found no fault; after two looks, what "the first look" and
   "the second look" found. With the check `off`, steps 2 to 4 are left out, and that part says that nobody doubted the
   approach. When an older yes counts no longer, the script itself writes on the page when it was given, what the approach was
   then and what it is now: the author writes nothing of it, and the command shows it as it stands. The command checks the page
   with `python3 <S>/stop_page.py --command <command> --issue-dir <I> --doubt --task <id> --draft <T>/stop-draft.md`,
   shows `<T>/stop.md` exactly as it is, and waits. This is the one stop, in auto mode too. Refused: the author puts it
   right.
6. **Record their yes**: `python3 <S>/run_check.py stop --command <command> --issue-dir <I> --doubt --task <id> --answer
   "<their words, as typed>"`, also with the check `off`, where it waits for no findings. Only then is the first test written.
   They want it another way: the author changes the approach and the page, and the command shows the new page. An approach
   that changes after the yes lets nothing end: go through the steps again.
