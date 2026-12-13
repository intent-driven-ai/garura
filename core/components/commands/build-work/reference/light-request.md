This task is light work: you write its failing tests and its code, in this one session, in this order.
1. Write the tests first, with the `author-failing-tests` skill in `task` mode: one for each criterion and each "Must never" line.
2. Before you write any code, run the red check you are given. Go on only when it says `"ok": true`: each test failed because the behaviour is missing.
3. Write the code with the `author-code` skill in `build` mode until the tests pass. Never change a test to make it pass.
4. Tidy what you wrote, in `tidy` mode, and run the tests once more.
Return the JSON of both skills, with the list of test files.
