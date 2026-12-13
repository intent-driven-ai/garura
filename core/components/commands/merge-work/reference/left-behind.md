# Files nobody can place (S17)

`left_behind.py sort` was not sure about the files in `unsure`: no task names them and this branch never changed them.
They are decided once, before the review. `<C>`, `<S>`, `<I>` and `<W>` are as in `SKILL.md`. `answered: true` means the
person answered about them in this run already: do what they said, and ask nothing.

**With `stop` on**, the person decides, with one short question a file:

1. Write it to `<W>/files/stop-draft.md`: a paragraph for each file, at most 60 words, with no heading and no page around
   it. Say what the file is, in the words of someone who opened it; what you propose, and why in one sentence (its
   `answer` and `rests_on`); and what to type. For example:

   > `notes/todo.txt` is a note to call the bank, with one line added today. I propose to leave it out, because no task
   > names it and nothing this work changes is near it. Type: commit it, leave it out, or ignore it.

   Only when the person asks what an answer does: **commit it** puts the file into this work, to be reviewed and to land
   with it; **leave it out** sets it aside and gives it back at the end; **ignore it** adds a line to `.gitignore`.
2. `python3 <S>/stop_page.py --command merge-work --issue-dir <I> --files --draft <W>/files/stop-draft.md`, show
   `<W>/files/stop.md` exactly as it is, and wait. "Sounds good" decides nothing; ask again.
3. Record it: `python3 <S>/run_check.py stop --command merge-work --issue-dir <I> --files --answer "<their words, as
   typed>"`.

**With `stop` off**, nobody is asked, so none of them is committed: all are left out, and the reply names them.

Then do what was decided:

- commit: a group of its own for `commit-files`, with the groups `sort` printed;
- ignore: add the line to `.gitignore` and commit that file (`chore: ignore <what>`);
- leave out: `python3 <C>/scripts/left_behind.py aside --issue-dir <I> --files <each file>` (with `stop` off, `--unsure`
  in place of `--files ...`). It copies each file to `<W>/aside/` and cleans the tree.

**However the run ends**, also when it stops on the review's findings or on an error, put them back:
`python3 <C>/scripts/left_behind.py back --issue-dir <I>`. Not `ok`: a file changed meanwhile, so the person's newer one
stays. Tell them its `plain` line, which names both places. A `note` from `sort` says the same of an earlier run.
