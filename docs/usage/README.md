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
[How deep to work](#how-deep-to-work) for `light` and `deep`.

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

Garura can work at three depths. Set it for the project with `depth:` in `.garura/core/config.yaml`,
or for one run after the command:

```
/build-work auto --depth light
/review-work #42 --depth deep
```

`standard` is the default. `light` costs less and is faster, and you give something up for it. `deep`
costs more, and is for work where a mistake is expensive.

| Step | `light` | `standard` | `deep` |
|---|---|---|---|
| Fresh eyes on the product model, the UX, the design and the plan | nobody reads them but you | one round | two rounds |
| UX design | no UX folder; each feature page says what the person sees | a flow page for each journey | the same |
| The hidden eval | the "Must never" lines only | every criterion and "Must never" line | the same |
| Building and fixing | the command writes the failing test, sees it fail, then writes the code, all in your session and with no agent | a test writer and a builder who never sees the tests | the same |
| The quality bar while building | tests, types and secrets at each checkpoint | everything in `CONSTRAINTS.md` at each checkpoint | everything, after every task |
| Review | one code reviewer and the floor guard | three reviewers and the floor guard | the three, and a second code reviewer on another model |

**How a light build goes.** `/build-work` reads the design, the quality bar and the capability pages
once, and then, for each task, only that task's feature pages. It writes the tests, runs them and sees
them fail, writes the code until they pass, runs the floor guard and makes one commit. A script checks
the order: the failing result must be there first, and the tests may not change after it. Your session's
own model does the work, so start the session on the model you want to build with. The run record says
that the tests and the code were written in one session.

**What you give up with `light`.** A mistake in the product model or the plan is found by you, or by
the code that follows it. The tests and the code are written in one session, so a misreading of the
feature page can end up in both. A criterion can be met wrongly and still pass the
hidden eval, which then only shows that the forbidden things do not happen. Nobody audits the security
of the change on its own, or checks that each promised behaviour has a test. The comment on the pull
request says so.

**What never goes light.** A task or a feature that touches sign-in, permissions, money, personal data,
deletion or secrets is worked on at `standard`, whatever the setting. The command says which part was
raised and which word raised it. In a product that is mostly about people's data, most of the work is
raised, so `light` saves little there.

**What stays on at every depth.** The product model, a source or an assumption tag behind every rule,
tests that fail before the code exists, the floor guard, the run check, and every stop that waits for
you. Each run record names the depth that was used and what was raised.

## Where things are

| What | Where |
|------|-------|
| The product model | `product/` |
| The UX and the technical design | `design/ux/`, `design/DESIGN.md` |
| The quality bar | `CONSTRAINTS.md` |
| Decision records | `docs/adr/` |
| The plan of the change | `tasks/plan.md`, `tasks/todo.md` |
| Each run's record, the questions, the hidden eval | `.garura/project/issues/<n>/` |
| Your settings | `.garura/core/config.yaml` |
