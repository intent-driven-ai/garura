# When the person wants none of it (S21)

The person read the page and said no to all of it. `<S>`, `<C>` and `<I>` are as in `SKILL.md`.

1. Record the no, in their words, in place of the yes: `python3 <S>/run_check.py stop --command learn-work --issue-dir <I> --answer "<their words, as typed>" --declined`. It approves nothing and settles no question.
2. `python3 <C>/scripts/lessons.py turned-down --issue-dir <I> --reply "<their words, as typed>"`. Not `ok`: say its `plain` line and ask again.
3. Go on with Step 7, which writes nothing but a sign-off they gave, and close the run (Step 8).
