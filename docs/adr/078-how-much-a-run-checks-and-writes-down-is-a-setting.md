# ADR 078 — How Much a Run Checks and Writes Down Is a Setting

**Status:** Accepted — amended in part by [ADR 085](085-a-person-approves-one-analysis-of-a-change-in-seven-parts-before-anything-is-built.md): the page of /fix-work and the last page of /specify-product show the analysis of the change; every fix waits for the yes, and human.fix-work is no longer read
**Date:** 2026-12-14
**Level:** framework
**Decided by:** the product owner, who accepted the proposal · **Decided in:** #1084 (rewrite of Garura into 11 commands)
**Supersedes:** none
**Amends:** ADR 037 — a decision keeps its trace in the run only where `evidence` is `full`; the citation on a product page, a design or an ADR stays at every value · ADR 074 — §4, whether the test writer and the builder are apart is the setting `checks.test-writer`
**Affects:** `core/config.yaml`; `core/components/commands/_shared/` (`settings.py`, `depth.py`, `run_check.py`, `approvals.py`, `agent_brief.py`, `doubt.py`, `rollback.py`); the `SKILL.md`, `ice.md` and `run.yaml` of each command; the installer; `docs/standards/command-standard.md` (rules 3, 7, 9, 13, 14, 15); `docs/standards/harness-standard.md` (principles 5, 6, 10, 11)
**ICE impact:** In each command the scenarios on the run record, the run check and the depth change; no command loses its stop, its limits or what its agents never receive.
**Business intent check:** none — how a run works; no business intent and no kind changes.
**Related:** ADR 037, ADR 072, ADR 074, #1084

## Context

On one brief the 11 commands cost about three times the reference commands. At the light depth 534,400 output tokens were measured: 182,400 were the thinking of the fresh-eyes reviewer, 91,300 the commands' own thinking, 50,600 the fixes after a review, and 59,600 short commands, records and starting agents. Keeping records cost $3.66 of $22.12, the same at every depth, and $6.60 of a standard build (`docs/evals/bakeoff/results-11-commands.md`). One setting, `depth`, decided everything at once, so a team that wanted one check less had to give up all of them.

## Decision

### 1. Each check, and the evidence a run leaves, is a setting of its own

`evidence`, eight `checks.*` settings and `screen-flows` are in the config, each on `auto`. `depth` is a preset that gives every `auto` its value. The table is in the [usage guide](../usage/README.md#how-deep-to-work). One script resolves them for each run and each part; no command decides one.

The values `auto` takes, as the product owner set them on 2026-12-14:

| Setting | light | standard | deep |
|---|---|---|---|
| `evidence` | off | summary | full |
| `checks.fresh-review` | off | once | twice |
| `checks.reviewer-thinking` | low | medium | high |
| `checks.code-reviewers` | 1 | 3 | 4 |
| `checks.test-writer` | same | separate | separate |
| `checks.hidden-tests` | off | all | all |
| `checks.quality-bar` | basic | checkpoint | every-task |
| `checks.quality-guard` | on | on | on |
| `checks.doubt-check` | off | once | twice |
| `screen-flows` | a Markdown page with the wires drawn in text | wireframes in HTML | properly designed pages |

Three of these were agreed first and are built since 2026-12-14: `checks.fresh-review` at standard, `checks.doubt-check` at deep, and the three kinds of screens. They are #1104 (screens can be seen as wires or designed pages, and deep checks risky work twice).

### 2. What a person sets wins, and the run says so

A value a person set wins over the depth, also for risky work. The run names it in one line, and the run check names each check that was turned off and asks for none of its steps.

### 3. A risky part is raised alone

At light, a feature or a task that touches sign-in, permissions, secrets, money, deletion, or health or identity records gets the standard values for itself. The rest of the run stays light: the added code reviewers read only the risky tasks. Settings about the whole run are not raised by a part: `evidence`, `checks.fresh-review`, `checks.hidden-tests`, `checks.doubt-check` and `checks.quality-guard`.

### 3a. An agent reads the documents at standard and deep

The fresh-eyes review of the product model, the screens, the design and the plan is off at light, runs once at standard and twice at deep, each time with a new reviewer. At light the person who approves the page is the only one who checks the documents, and the run says so. `checks.fresh-review` changes it at any depth.

It costs time: before the settings, it took 34 of the 91 minutes of a standard brief. With the review off, a standard brief cost $16.85 and 44 minutes; with it on, and the reviewer thinking harder than it does now, $23.11 and 83 minutes. What it costs today is measured when #1104 is built.

### 3b. The hidden tests start at standard

`checks.hidden-tests` is off at light for the whole run, also for what is risky; a person can still set `must-never` or `all` there. `/validate-work` then never says that more passed than it checked: the functional lens reads "not run: hidden tests are off at light", the verdict names what was checked and what was not, and the sign-off repeats it. While the hidden tests are off, it always runs the project's own test suite once and calls it that.

### 3c. Risky work is doubted before its code, from standard up

`checks.doubt-check` is off at light and on at standard and deep. Before a task or a fix that touches something risky, the command writes its approach and the contract it must meet, and a fresh-eyes reviewer, who gets those and never a claim that they are right, looks for faults: once at standard, twice at deep, each time with a new agent, the second time at what the first one changed. The stop that was there already then shows what it found. Work whose words do not mean risk is cleared with a reason, so the check never blocks without a way on.

### 4. Some things stay at every value

The product pages, the design, the ADRs, who approved what and when in their own words (`runs/approvals.md`), the verdicts, the accepted findings, the rollback plan of each merge (`runs/rollback.md`, and on the pull request), the stops, and what each agent never receives.

### 5. What was not checked is said, and owed

With the quality guard off, the review's comment, the merge page, `/view-work` and the sign-off say that nobody looked for a weakened bar.

## Consequences

### Positive

- At light a run makes one record-keeping call, or three where a person approves its page, and each task of a build one; before, 5 to 16, and five for each task.
- A team can turn one check off, or one up, without moving the rest.

### Negative / Risks

- At `evidence: off`, the default at light, nothing shows later that each step was done, or what the agents opened. The limits on their briefs still hold.
- At light one risky task no longer makes the whole review a standard one, so a risk its words do not show is read by one reviewer.
- Ten settings are more to know than one; the defaults need no one to touch them.
- At light nothing the builder did not write checks what a feature does, not even a risky one, until a person turns the hidden tests on.
- A risky task at standard costs one more agent, on the approach and one or two pages.

## Alternatives Considered

- **Make light lighter and keep one setting** — a team that wants hidden tests but no fresh-eyes review still could not say so.
- **Keep every record and make it cheaper** — most of the cost is the calls themselves, each of which reads the conversation again.

## For the Person Who Accepts This

### The default depth now leaves a shorter record

- **What and where:** `evidence: auto` at `standard` is `summary`: one record of at most 150 words and one check, in place of the full record.
- **What is wrong, or worth knowing:** a decision's trace to the line of a practice page is kept only at `full`.
- **Why it matters:** a team that must show how each decision was made needs `evidence: full`.
- **What this decision does:** the setting is there, and the config's comment says what each value keeps.
- **What you decide:** nothing; settled on acceptance: `standard` keeps the summary. The line of the source on each product page, design choice and ADR stays at every depth.

## Work This Creates

- Build the three changes of #1104 and measure the clinic brief again at each depth that changed.
- Done on 2026-12-13: the clinic brief measured with these settings, from $22.12 to $12.57 at light and from $23.11 to $16.85 at standard.

## References

- `docs/evals/bakeoff/results-11-commands.md`
- `core/config.yaml`
