This defect is light work: you write the test that shows it and then the fix, in this one session, in this order.
1. Write the test first, through the product's own interface, with the `author-failing-tests` skill in its `defect` mode. Correct any existing test that expects the wrong result.
2. Before you change any code, run the red check you are given, and then the line that freezes the tests. Go on only when both say `"ok": true`: the test failed on the code as it is, because of the defect.
3. Make the smallest change that removes the cause, with the `author-code` skill in its `fix` mode. Change only the files of the scope, never a test, and list anything else under "Noticed but not touching".
Return the JSON of both skills, with the test files, the focused test command and the full-suite command.
