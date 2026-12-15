# Files nobody can place (S17)

`left_behind.py sort` was not sure about the files in `unsure`: no task names them and this branch never changed them.
They are decided once, before the review. `<C>`, `<S>`, `<I>` and `<W>` are as in `SKILL.md`. `answered: true` means the
person answered about them in this run already: do what they said, and ask nothing.

**With `stop` on**, the person decides, with one short question a file:

1. `python3 <C>/scripts/left_behind.py ask --issue-dir <I>` writes the question to `<W>/files/stop-draft.md`: a paragraph
   for each file, at most 60 words, with what it is, what is proposed and why, and what to type.
2. `python3 <S>/stop_page.py --command merge-work --issue-dir <I> --files --draft <W>/files/stop-draft.md`, show
   `<W>/files/stop.md` exactly as it is, and wait. "Sounds good" decides nothing; ask again. Only when the person asks
   what an answer does: **commit it** puts the file into this work, to be reviewed and to land with it; **leave it out**
   sets it aside and gives it back at the end; **ignore it** adds a line to `.gitignore`.
3. Record it: `python3 <S>/run_check.py stop --command merge-work --issue-dir <I> --files --answer "<their words, as
   typed>"`.

**With `stop` off**, nobody is asked, so none of them is committed: all are left out, and the reply names them.

Then do what was decided, in this order:

- commit and ignore: `python3 <C>/scripts/left_behind.py commit --issue-dir <I> [--files <each file to commit>]
  [--ignore <each file to ignore>]` commits the work's own groups with them;
- leave out: `python3 <C>/scripts/left_behind.py aside --issue-dir <I> --files <each file>` (with `stop` off, `--unsure`
  in place of `--files ...`). It copies each file to `<W>/aside/` and cleans the tree.

**However the run ends**, also when it stops on the review's findings or on an error, put them back:
`python3 <C>/scripts/left_behind.py back --issue-dir <I>`. Not `ok`: a file changed meanwhile, so the person's newer one
stays. Tell them its `plain` line, which names both places. A `note` from `sort` says the same of an earlier run.
