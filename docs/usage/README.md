# Using Garura

This guide walks one piece of work through the 11 commands, from a product owner's brief to merged,
checked and accepted code. What each command reads and writes in detail is in
[commands](../components/commands.md).

The example is the clinic brief used in Garura's own tests
([`docs/evals/bakeoff/briefs/clinic/`](../evals/bakeoff/briefs/clinic/)): a small physiotherapy
clinic wants patients to book, move and cancel their own appointments online, with reminders, so
that fewer patients miss their visit. The outputs shown below are shortened and illustrative; a real
run's words will differ.

## Before you start

Install Garura into the project (see the [README](../../README.md#install)) and open
`.garura/core/config.yaml`. The defaults are a good start: the person confirms the product model,
the UX, the technical design, the task list, the merge and the lessons, and every other step runs
without stopping. Turn a stop `on` or `off` under `human:`.

**Without a tracker.** A project with no git remote needs no GitHub, no GitLab and no extra setup:
the install writes `platform: local`, and every command takes the same steps. Issues, comments and
pull requests are files on your machine, under `.garura/project/issues/<n>/` (`issue.md`,
`comments.md`, `pr.json`). Git ignores them, so a comment never changes the branch it is about; back
them up if you need them elsewhere. `/merge-work` merges with git into your base branch, and each
command says in one line which remote step it skipped. To move to GitHub or GitLab later, set
`platform:` and `trackers.work` in the config.

**How deep to work.** `depth: standard` in the config is right for most work; see
[How deep to work](#how-deep-to-work) for `light` and `deep`, and for the settings you can change one by one.

**What you read.** At each stop a command shows you one page of at most 600 words: what you approve,
what changed since last time, the assumptions that matter most, the questions that are open, each with
a proposed answer, and links to the full files. Your reply is recorded in your own words.

At any point, `/view-work` tells you where the work stands and which command comes next.

## 1. Say what you want: `/specify-product`

The product owner pastes the brief:

```
/specify-product We run a small physiotherapy clinic ... (the whole brief)
```

The brief names the users, the need and a measure ("no-shows fall below one in twelve within three
months"), so the command writes the model straight away. It keeps the brief byte for byte under
`product/sources/`, and writes:

- business intents, for example "Patients book and manage their own visits" with its proof (fewer
  than one no-show in twelve within three months);
- capabilities with an Actions table, for example *Cancel a visit*: who (the patient), what they
  give, what they get back, and when it is refused with the exact message;
- one feature page per thing a person does, each with its Intent, Context and Expectation, and
  "Must never" lines such as "a patient cancels someone else's visit";
- `DATA.md`: the things the product keeps (patients, physiotherapists, working hours, visits) and
  their states.

Every number cites its line of the brief, such as `(brief.md:14-15)` for the 24-hour free
cancellation; anything the brief does not say carries an assumption tag. Nothing names a
technology. A fresh-eyes reviewer compares the model with the brief, and then the command shows one
page with every open question at once, each with a proposed answer:

```
Q2  How does a patient prove who they are without a password?
    Proposed: a one-time code sent to the phone number they booked with.
    Rests on: brief.md:22 ("must not make patients create a password"); assumption A3.
```

The product owner answers and says "yes". Only then do the pages move to `confirmed`.

**A change of mind.** Later the clinic sends `change.md`: a waitlist, and no late-cancellation
fee after all; three late cancellations block online booking instead. Run `/specify-product` again
with it. The command applies the decision everywhere: the fee feature shrinks to a short stub that
names what replaced it, and every page that still mentioned the fee is rewritten.

## 2. Design the screens: `/design-ux`

```
/design-ux
```

It writes one flow page per journey (book a visit, move it, cancel it, the front desk's day view),
each screen with its empty, loading, error and success states. Every refusal of the feature pages is
named in an error state by its row of the Actions table, `Cancel a visit > less than a day is left`;
the words the person reads stay in that one row. Each flow states its accessibility floor
(keyboard path, focus order, labels, contrast, motion). It never changes `product/`; where the
model is silent it writes a question instead.

## 3. Decide how to build it: `/design-tech`

```
/design-tech
```

It reads what the repository already uses and follows it. It writes `design/DESIGN.md` (the stack
with a documentation link for each choice, storage for every thing in `DATA.md`, one interface for
each action, one error code for each refusal, and how a repeated booking request is recognised),
the quality bar in `CONSTRAINTS.md` (for example, the test command, coverage and the page-speed
budget, each with the tool that checks it), and a proposed ADR for each choice that is hard to undo,
such as how a patient signs in. The person approves, and the ADRs they accept are marked accepted.

## 4. Plan the work: `/shape-work`

```
/shape-work patient self-booking
```

It finds the issue for the work or opens one, say `#42`, cuts `feature/42-patient-self-booking`,
and writes `tasks/plan.md` and `tasks/todo.md`:

```
- [ ] Task 1: Set up the test runner and the linter from CONSTRAINTS.md
- [ ] Task 2: A patient books a first visit of 45 minutes
- [ ] Task 3: A patient cancels a visit up to 24 hours before
- [ ] Checkpoint: booking and cancelling work end to end
...
```

Every acceptance criterion and "Must never" line of the planned features is covered by a task. It
also writes a hidden eval for each feature into the issue's folder, where no builder reads it. The
tech lead approves the list.

## 5. Build it: `/build-work`

```
/build-work          # the next open task
/build-work auto     # every open task, after one approval
```

For each task, a test writer writes the tests from the feature pages and proves each one fails.
A builder, who never sees those tests, writes the code; a script runs the project's tests and tells
the builder in plain words which criteria still fail. A floor guard stops the task if anything
skips a test, adds a suppression comment, leaves a stub, lowers a threshold or adds an exception.
Each task ends in its own commit with its tick in `tasks/todo.md`. A task that still fails after
three rounds, or that touches something risky, stops and asks.

## 6. Review it: `/review-work`

```
/review-work
```

It checks every task is ticked, pushes the branch and opens the pull request with `Closes #42`.
A code reviewer, a security auditor and a coverage reviewer read the change at once, each without
seeing the others. The verdict follows a rule: any Critical or Required finding, a floor-guard hit
or an uncovered criterion means changes are requested. It is posted once on the pull request, worst
problem first, and every finding has an id, such as F1.

Two things never block on their own. A match of the mechanical scan is a hint: the reviewers look at it,
and it counts only when one of them reports the same problem. A test that could be stronger is optional:
a test finding must be fixed only when a criterion or "Must never" line has no test that would fail if
it broke.

Files that Garura's own install laid in your project are not reviewed, and the review says how many it left
out. So you can update Garura on a branch and get a review of your own work only.

For each finding that must be fixed, you choose:

- **Fix it.** Say "fix it", or name the findings, then run `/review-work` again:

  ```
  /fix-work --finding F1,F3
  ```

  The fixes land in the pull request under review, one commit for each finding. The second review checks
  the last findings and the lines changed since, not the whole change again. It says what is fixed, what is
  not and what is new. When you ask for a deeper review than the last one, it reads the whole change again
  and says so.
- **Accept it as it is**, with your reason:

  ```
  /review-work --accept F2 --reason "Refunds are switched off until spring"
  ```

  It no longer blocks the merge and no later review raises it. It stays on the list of what is owed:
  `/view-work` shows it, and so does the sign-off in `/learn-work`. When the finding is a weakened quality
  bar, add the day the acceptance ends, with `--until 2027-03-01`.

## 7. Land it: `/merge-work`

```
/merge-work
```

It checks the pull request is approved, its checks pass and nothing conflicts, shows what will land
and the command that would roll it back, and waits for your "yes". Then it merges, pulls `main`,
deletes the branch and makes sure the issue is closed.

When the review asked for changes, the page lists each finding that still must be fixed and the two ways
on. To merge with one as it is, name it and say why: "accept F2 because refunds are switched off until
spring". "Approved" alone accepts nothing. Failing checks and conflicts always stop the merge.

## 8. Check it from outside: `/validate-work`

```
/validate-work #42
```

A script runs the hidden eval, step by step, with no agent and no score; it passes only when every
scenario passes. Auditors check performance, accessibility and security against `CONSTRAINTS.md`.
The verdict is posted on the pull request or the issue. A failing scenario names its criterion, for
example `fn-cancel-visit/never-1`, and points to `/fix-work`.

## Any time: `/fix-work`

```
/fix-work A patient could cancel another patient's visit by changing the link
```

It files a Bug issue when none exists, cuts `fix/<n>-<slug>`, finds the root cause, has the test
writer prove the defect with a test that fails today, has the builder make the smallest fix, and
commits the test with the fix. A report the model does not cover (say, "patients want to pay
online") is a new need and goes back to `/specify-product`.

After a review, the same command fixes a finding, on the pull request's own branch. How it proves the
fix depends on the finding:

| The review says | What `/fix-work` does |
|---|---|
| The product does the wrong thing ("a refund is paid twice") | The same as for any bug: a test that fails today, then the smallest fix |
| A promise has no test, or a weak one, and the code is right | Writes the test, sees it pass, then breaks the line it guards in a throwaway copy and sees it fail there. Your files are never broken, and no product code changes |
| The quality bar was lowered (a threshold, a skipped or deleted test, a silenced check) | Puts it back from git as it was before the change, and runs the floor guard again |

A finding that is unknown, already fixed or accepted is refused, and the reply says why. `/view-work` shows
which findings are still open and, once they are fixed, that `/review-work` comes next.

## 9. Learn from it: `/learn-work`

```
/learn-work #42 --uat "Signed off. I booked, moved and cancelled visits as a patient and as the front desk."
```

It collects what happened (review findings, fixes, what the builder noticed but did not touch) and
drafts each lesson as a rule, such as "When a refusal has no quoted message in the feature page,
propose one in design-ux, because the builder will otherwise invent it". You approve which lessons
become context updates, which become ADRs, and which changelog lines are added. With `--uat`, it
records the product owner's sign-off on the issue, with what they checked, the QA verdict and every
review finding that was accepted and is still owed.

## How deep to work

`depth` in `.garura/core/config.yaml` is `light`, `standard` (the default) or `deep`. It is a preset: it gives every
setting in the table below its value. You can also set it for one run:

```
/build-work auto --depth light
/review-work #42 --depth deep
```

`light` costs less and is faster, and you give something up for it. `deep` costs more, and is for work where a
mistake is expensive.

| Setting | What it decides | Values | Default | `auto` at light / standard / deep |
|---|---|---|---|---|
| `depth` | the preset for all the others | `light`, `standard`, `deep` | `standard` | |
| `evidence` | what a run writes down about itself, and whether it is checked at the end | `auto`, `off`, `summary`, `full` | `auto` | off / summary / full |
| `checks.fresh-review` | who reads the product model, the UX, the design and the plan with fresh eyes | `auto`, `off`, `risky`, `once`, `twice` | `auto` | risky / once / twice |
| `checks.reviewer-thinking` | how hard each reviewer and auditor thinks | `auto`, `low`, `medium`, `high` | `auto` | low / medium / high |
| `checks.code-reviewers` | how many reviewers read a pull request | `auto`, `1`, `3`, `4` | `auto` | 1 / 3 / 4 |
| `checks.test-writer` | whether one session writes the tests and the code, or an agent writes tests the builder never sees | `auto`, `same`, `separate` | `auto` | same / separate / separate |
| `checks.hidden-tests` | what the hidden eval covers | `auto`, `off`, `must-never`, `all` | `auto` | must-never / all / all |
| `checks.quality-bar` | when the checks of `CONSTRAINTS.md` run | `auto`, `basic`, `checkpoint`, `every-task` | `auto` | basic / checkpoint / every-task |
| `checks.quality-guard` | whether a script stops a change that weakens the quality bar | `on`, `off` | `on` | on at every depth |
| `screen-flows` | whether `/design-ux` writes a page for each flow of screens | `auto`, `on`, `off` | `auto` | off / on / on |
| `human.<command>` | whether the command waits for your yes | `on`, `off` | see the config | |
| `models.*` | which model does which job | a model's name | see the config | |
| `build-work.tries`, `fix-work.tries` | rounds before a task that still fails comes back to you | a number | `3` | |
| `merge-work.style` | how a pull request lands | `squash`, `merge`, `rebase` | `squash` | |
| `platform`, `trackers.work` | where the code and the issues live | `github`, `gitlab`, `local` | from the git remote | |

**Change one thing.** Keep the preset and set what you want different:

```yaml
depth: light
checks:
  hidden-tests: all      # every criterion, though the rest is light
```

What you set wins over the depth, also for risky work, and each run says so in one line. A value or a name the
commands do not know stops the run and names the ones there are.

**What is risky is raised, alone.** A feature or a task that touches sign-in, permissions, secrets, money, deletion, or
health or identity records gets the `standard` values at light, for itself. The fresh-eyes review then reads only those
features and what they touch, and two more reviewers read only those tasks. Everything else stays light. The command
says which part was raised and which word raised it.

**What each value of `evidence` leaves behind.**

| | `off` | `summary` | `full` |
|---|---|---|---|
| A record of the run | none | at most 150 words | everything it read, did, decided and left open |
| A check at the end that every step was done and no agent opened what it may not see | none | one | one, and each decision with the line it rests on |
| What you approved, when and in which words (`runs/approvals.md`) | kept | kept | kept |
| The product pages, the design, the ADRs, the verdicts, what you accepted | kept | kept | kept |

With no run records, `/view-work` shows when a command was started and says that nothing more is kept, and
`/learn-work` says what it has no record of to learn from.

**How a light build goes.** `/build-work` reads the design, the quality bar and the capability pages once, and then, for
each task, only that task's feature pages. It writes the tests, runs them and sees them fail, and writes the code until
they pass. One script then wants both results, runs the quality guard, makes the task's own commit and names the next
task. Your session's own model does the work, so start the session on the model you want to build with.

**What you give up with `light`.** A mistake in the product model or the plan is found by you, or by the code that
follows it, unless the feature is risky. The tests and the code are written in one session, so a misreading of the
feature page can end up in both. The hidden eval shows only that the forbidden things do not happen. One reviewer reads
the change, and the comment on the pull request says what nobody looked at. And nothing shows later that each step
was done.

**What stays on at every depth.** The product model, a source or an assumption tag behind every rule, tests that fail
before the code exists, the quality guard unless you turn it off, what each agent may never see, and every stop that
waits for you. With the quality guard off, the review, the merge page, `/view-work` and the sign-off say that nobody
looked for a weakened quality bar, and it stays owed.

**The writer's model.** `models.writer` is for `/specify-product`, `/design-ux`, `/design-tech` and `/shape-work`. The
install writes it into these four commands, so run the install again after you change it. Claude Code uses it for the
turn in which you type the command; in auto mode, in plan mode and after your reply at a stop it uses the session's own
model. When the two differ the command says so in one line; to be sure, type `/model opus` first.

## Where things are

| What | Where |
|------|-------|
| The product model | `product/` |
| The UX and the technical design | `design/ux/`, `design/DESIGN.md` |
| The quality bar | `CONSTRAINTS.md` |
| Decision records | `docs/adr/` |
| The plan of the change | `tasks/plan.md`, `tasks/todo.md` |
| What you approved, each run's record, the questions, the hidden eval | `.garura/project/issues/<n>/` |
| Your settings | `.garura/core/config.yaml` |
