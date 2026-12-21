# Feature: Run the hidden eval by script

Serves: bi-10, bi-21   ·   Stage: confirmed - 2026-12-21

## Intent
The hidden eval runs with no agent and no score, each step done exactly as the step library says, and the lens passes only when every scenario passes.

## Context
- Who: the product, a script; no agent runs this lens [1].
- Depends on: none.
- Read first: bi-10, Name what the eval acts on.
- Out of scope: what could not be run; the project's own tests.

## Expectation
- What the person sees and enters: nothing; the result reaches the verdict [1].
- When it is refused:
  - Plan the lenses > no eval
  - Run the hidden eval > unreadable
- What the product keeps: the eval result, as DATA.md names it [2].
- What it sends: nothing.
- Rules:
  - Each step must match exactly one sentence of the step library of its file's kind of surface; one that matches none or several fails its scenario, and the steps after it never run [3] [4] (proven by [5] [6]).
  - The library is the copy kept beside the eval; else the script asks the context tool for it [7] (proven by [8] [9]).
  - Only the command line has a runner today; a scenario of another kind of surface fails, saying there is no runner [10] (proven by [11]).
  - Each scenario runs on a fresh copy of the project, without its history and the issues' folders [12] (proven by [13]).
- Acceptance criteria:
  - Given every scenario passes, when the eval runs, then the lens passes [14] (proven by [15])
  - Given one scenario fails, when the eval runs, then the lens fails [14] (proven by [16])
  - Must never: a step outside the library is done another way [3] (proven by [5])
  - Must never: the project the person works in is changed by a scenario [12] (proven by [13])
- Example: one scenario of #42 asks to "open the page"; the command-line library has no such sentence, so it fails.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/SKILL.md:44-59
- [2] code: garura:core/components/commands/validate-work/scripts/run_eval.py:409-410
- [3] code: garura:core/components/commands/validate-work/scripts/run_eval.py:146-153
- [4] code: garura:core/components/commands/validate-work/scripts/run_eval.py:275-296
- [5] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:165-173
- [6] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:278-284
- [7] code: garura:core/components/commands/validate-work/scripts/run_eval.py:319-332
- [8] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:249-253
- [9] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:255-264
- [10] code: garura:core/components/commands/validate-work/scripts/run_eval.py:265
- [11] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:182-187
- [12] code: garura:core/components/commands/validate-work/scripts/run_eval.py:299-313
- [13] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:218-223
- [14] code: garura:core/components/commands/validate-work/scripts/run_eval.py:398-404
- [15] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:140-144
- [16] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:146-151
