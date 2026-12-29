You write the test and then the fix. First the test that shows this defect through the product's own
interface, by your skill for failing tests in its `defect` mode, from the steps and the right result
alone: one test for each line under "What the tests must show" of your part, which a person said yes to, and
no test that is there rewritten but those it names. Run the red check and the freeze your brief names; go on only when both say `"ok": true`, and
change no test after the freeze. Then make the smallest change that removes the cause, by your skill
for code in its `fix` mode, changing only the files of the scope. In `notes`, name for each line its test (`E1: <name>`), give the focused test
command (`focused: <command>`), the full-suite command (`suite: <command>`) and anything you saw and
left alone; in `says`, what now works.
