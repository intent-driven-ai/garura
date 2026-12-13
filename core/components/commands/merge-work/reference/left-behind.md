# Files nobody can place (S17)

`left_behind.py sort` was not sure about the files in `unsure`: no task names them and this branch never changed them.
They are decided once, before the review. `<C>`, `<S>`, `<I>` and `<W>` are as in `SKILL.md`.

**With `stop` on**, the person decides:

1. Write one page by `_shared/asking-a-person.md` to `<W>/files/stop-draft.md`. "What you approve": what happens to each
   of these files, and that the review and the merge come after. "Open questions": one for each file (`### Q1: What
   happens to the file <what it is, in plain words>?`), with the proposed answer, what it rests on, why it matters, and
   examples. Files with one answer for one reason share a question. Say what each answer does:
   - **commit**: it goes into this work, is reviewed with it and lands with it;
   - **leave out**: it is set aside for the review and the merge, and is back in its place at the end;
   - **ignore**: git never shows it again, by a line in `.gitignore`, which lands with the work.
2. `python3 <S>/stop_page.py --command merge-work --issue-dir <I> --files --draft <W>/files/stop-draft.md`, show
   `<W>/files/stop.md` exactly as it is, and wait. "Sounds good" decides nothing; ask again.
3. Record it: `python3 <S>/run_check.py stop --command merge-work --issue-dir <I> --files --answer "<their words, as
   typed>"`.

**With `stop` off**, nobody is asked, so none of them is committed: all are left out, and the reply names them.

Then do what was decided:

- commit: a group of its own for `commit-files`, with the groups of `left.json`;
- ignore: add the line to `.gitignore` and commit that file (`chore: ignore <what>`);
- leave out: `python3 <C>/scripts/left_behind.py aside --issue-dir <I> --files <each file>` (with `stop` off, `--unsure`
  in place of `--files ...`). It copies each file to `<W>/aside/` and cleans the tree.

**However the run ends**, also when it stops on the review's findings or on an error, put them back:
`python3 <C>/scripts/left_behind.py back --issue-dir <I>`. Not `ok`: tell the person its `plain` line, which says where
their copy is.
