# Capability: Check by script and by auditors whether the built work does what was promised

Serves: bi-10, bi-21, bi-22

The built work of an issue is checked by the hidden eval, run by a script, and by auditors of speed, accessibility and security, and gets one verdict per lens and overall, posted as one comment [1] [2].

**For:** a tester, a tech lead or a developer, on the issue's branch or on the merged work [3].
**Out:** fixing what fails (/fix-work); reviewing the change (/review-work); writing the eval (/shape-work) [4].
**Never:** changes code, tests, the eval, the model, the screens or the design; runs a step another way; guesses a value or a number [4].

## Rules

- Scripts plan the lenses, run the eval and decide the verdict; the command judges nothing and names no context page [5] (proven by [6]).
- The auditors run on the reviewer's model, thinking low at light, medium at standard, high at deep [7] [8].
- The hidden tests are off at light, also for risky work, and run in full at standard and deep; a project may keep only the "Must never" lines [9].
- The person's stop before posting is off unless the project turns it on [10].
- A missing quality bar, number, tool or test command stops nothing: its lens is skipped with the reason [11] [12] (proven by [13]).
- For merged work, on the default branch, the person types the issue's number [14].

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Validate the work|person|issue, product, depth, lenses, address|the QA verdict|start fails: no message, because its line is shown; no issue on the base: no message, because it is asked for; unknown lens: "unknown lens <name>; the lenses are ..."|
|Plan the lenses|product|quality bar, screens, design, settings|the lens plan|no eval: "this issue has no hidden eval"; hidden tests off: "not run: hidden tests are off"; no quality bar: "there is no CONSTRAINTS.md"; no performance number: "CONSTRAINTS.md sets no performance number"; no usable row: "has both a number and a tool"; no screen: "the product has no screen"; no test command: "the technical design names no test command"|
|Name the eval's values|test engineer|the names|the names map|none|
|Run the hidden eval|product|eval, names map, step library|the eval result|unreadable: "the eval could not be read"|
|Run the project's own tests|product|the test command|their result|ran none: "ran no test"; cannot start: "could not start"; too long: "did not end within <n> seconds"|
|Audit a lens|auditor|its lens of the plan, the code, the design, the bar|its findings|auditor stopped: "could not work, so its lens is incomplete"|
|Give the verdict|product|each lens's result|the verdicts, the comment|no answer: "gave no answer that could be read"|
|Approve the verdict|person|their words|the yes|not a plain yes: "the reply is not a plain yes; nothing was posted"|
|Post the verdict|product|the comment|one comment|host silent: "the host did not say"; nowhere: "no open pull request and no filed issue"; refused: "the tracker refused the comment"|
|Close the run|product|the commit and tree at the start|the run record|a file changed: no message, because each file is named and the run stops; a secret: "looks like a secret"; run check fails: no message, because the run closes as incomplete|

"Auditor": of speed, accessibility or security. Messages shortened from the code.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:core/components/commands/validate-work/reference/ice.md:5-7
- [2] document: garura:README.md:148
- [3] document: garura:core/components/commands/validate-work/reference/ice.md:31-32
- [4] code: garura:core/components/commands/validate-work/SKILL.md:130-136
- [5] code: garura:core/components/commands/validate-work/SKILL.md:10-14
- [6] test: garura:core/components/commands/validate-work/scripts/test_run_manifest.py:52-64
- [7] code: garura:core/components/commands/validate-work/SKILL.md:67-68
- [8] code: garura:core/config.yaml:74-76
- [9] code: garura:core/config.yaml:85-89
- [10] code: garura:core/config.yaml:128
- [11] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:93-103
- [12] person: Q5
- [13] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:116-125
- [14] code: garura:core/components/commands/validate-work/SKILL.md:23-24
