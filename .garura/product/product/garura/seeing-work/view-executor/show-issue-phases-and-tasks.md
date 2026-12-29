# Feature: Show the phases and tasks of the issue a session works on

Recommended: R80, from a document

Serves: bi-48   ·   Stage: confirmed - 2026-12-28

## Intent
A person who types /view-executor sees the issue of their session as six phases and the tasks of each, whether a command or plain words do the work; the state of a command's task rests on proof, never on an agent saying it is done, and nothing of the work changes because of it [1] [2] [3] [4].

## Context
- Who: the person whose session does the work, at the coding tool in the project [3]; the product, which sets the issue up and keeps the panel's notes for them [5] [6]; the agent of the session, which names the phase and keeps the tasks when no command does the work [7].
- Depends on: A14, A17, A18, A32, Q31, Q32.
- Read first: bi-48; the capability's rules; "The phases and their tasks" in DATA.md; Show where an issue stands and which command comes next.
- Out of scope: doing the work, starting a command or running the next one [8]; changing the state of a task; sizing a task, which /shape-work does; the look of each level, which the screens settle; the files the commands leave.

## Expectation
- What the person sees and enters:
  - /view-executor, alone or with an issue number; then the side panel, open on its summary [9], or on the list of its several issues [10]. The first time on an issue the panel sets the work up at once, so it is never blank [5] [8]: it says "Setting up", then shows the phases and the tasks [11].
  - The summary: the issue's title, the six phases, each with its state and count, what runs now and the next command, as "Next: /design-ux #14" [12] [13].
  - A phase: its tasks by state, each in a few words, such as "Research" or "Your yes to the model", with its mark, its colour and who it waits on [14] [15] [16]; one task for each thing the work brings up [17] [18] [19].
  - A task: its state and since when, who does it, what it waits for, its question with the proposed answer, and what shows it is done [14].
  - To put the phase right: /view-executor with a phase's name, as /view-executor design; or, inside a phase, the line "The work is in this phase" [20] [21].
  - Where the agent keeps the tasks: those tasks, in the phase it named, with "named by Claude" beside the phase [11].
  - Opened again: the same tasks and times as before, with what happened since [6].
- When it is refused:
  - Open the executor panel > the session has the orchestrator panel
  - Set up an issue > the phase is not clear
  - Set up an issue > the issue is not found
  - Name the phase of the work > not a phase
  - Ask the agent to keep its tasks > a command does the work
  - Put the next command in the prompt > the prompt holds text
- What the product keeps:
  - Nothing until the issue is known [22]; then the executor's notes of the issue, as DATA.md names them [23].
  - In them, in one file for each issue: the kind of work, each phase and its state [24], the phase the person named [25], each task with when it started and ended [24], and the tasks the agent wrote down [26] [27] [28].
- What it sends:
  - One short note to the agent, once, where no command does the work: name the phase, keep its tasks in your task list in a few words each, mark each start and end, and none while a command runs [29].
  - Nothing else: the next command stands in the prompt, and the person reads it and presses Enter [30] [31].
- Rules:

  **Opening the panel**
  - The issue is the number typed, else the one of the running command's record, else the session's name, else the branch [32]. A session may have several (A32).
  - No issue is no refusal: the panel opens, says so in yellow with how to give one, and shows this session's work, which moves to the issue once there is one [33].
  - A session has the executor panel or the orchestrator panel, never both, and opening one never opens the other [34].

  **Setting an issue up the first time**
  - It reads the issue, what commands left, the plan, the pull request and the conversation [35]. A running command, or what earlier ones left, sets the phase. With nothing done, a feature starts in Product and a bug in Code [36]; a bug's report is its Product phase [37].
  - It lays down the usual tasks of this phase and the later ones, the done ones ticked [38] [8].
  - It looks only where the project's setting says [10]; an issue not found there keeps nothing, and the session's work still shows (A18).

  **Putting the phase right**
  - The two ways to name the phase, the command and the line, do the same [21].
  - The panel keeps the phase the person named, and never works out another in its place [39].
  - When the work itself moves, the panel follows: a command typed later shows in its own phase at once [40], and a bug /fix-work finds to be a new need or a design change goes back to Spec or Design [41] (Q32).

  **Where each phase stands**
  - A phase is done at its last yes or, with that stop off, its last task; Code, when the pull request is merged [42].
  - Not needed: this kind of work skips it. Skipped: a later phase is done, this left no record. Check again: an earlier phase changed since [43].
  - Several issues are listed, each with phase and count; Enter opens one. A single issue opens straight on its phases [10].
  - With nothing running it says "Nothing is running." and the next command [44].

  **The usual tasks of a phase**
  - "The phases and their tasks" in DATA.md lists each phase's commands and usual tasks, each step's short name, and the six tasks no command has a step for [17] [45] [46].
  - For a bug, Code holds the steps of /fix-work in place of plan and build [47].
  - The depth of the run decides which usual tasks apply [48].
  - A command's steps are read each time; a step with no short name shows in the command's own words [49].
  - Garura's own housekeeping shows only when it fails [50].

  **The tasks this piece of work brings up**
  - DATA.md lists them by phase, under "Found while working", from an interview's questions and the choice between options to a failed check and the changelog lines [17].
  - Build tasks and checkpoints come from the plan and the task list, which are only read [51] [52].
  - Only build tasks have a size, XS, S or M, and L in older plans; every other task shows who it waits on [53].
  - A build task shows what it delivers and where it stands: tests, code, commit [54].
  - Of the hidden eval, the panel shows only whether it was written and whether it passed [55].

  **The state of each task**
  - An agent saying it is done never makes a command's task done: each state rests on proof, and a half-written page is no proof [4].
  - Work that no command does is the one difference: the agent keeps those tasks in its own list and marks each start and end, and the panel copies what it marks [27] [29].
  - In progress, violet [56]: its agent or script runs, or it is the running command's first unfinished task [57].
  - Done, green: its proof is there, newer than the task before it, its agent ended [58].
  - Planned, sky blue. Will be blocked, hollow sky blue: it waits for a blocked task. Blocked by the person, yellow, also when its tries ran out. Blocked by another issue, coral [56]. Left out, grey: by a setting or the person's answer [59]. Check again, yellow: done, and an earlier phase changed since [60].
  - Whether a step is done comes from the reader that checks a run at its end [61].
  - A question asked only in chat blocks only when the coding tool says it waits [62].

  **Work that no command does**
  - The note goes at setup when the phase is not clear, or later, when work starts that no command does [63].
  - Each task is copied as the agent adds or finishes it [27].
  - Plain words that fit a command are no hand work: the agent picks the command and the panel follows it [64].

  **Moving through the panel**
  - Up and down move between lines; Enter or a click opens one; Left, Backspace or Esc goes back one level; Esc on the first level gives the keyboard back to the prompt and leaves the panel open [65]. With several issues their list is the first level [10].
  - The panel takes the keyboard when it opens, and again on a click or the coding tool's own key; typed text goes to the prompt [66].
  - The keys work while the agent works; a question of the coding tool's own has them first [67].
  - When the work moves on, the panel stays and its top line says so [68].

  **The next command, ready to send**
  - A need or a feature: /specify-product. A bug: /fix-work [69]. An approved spec with no design: /design-ux [70].
  - Until there is a plan, the panel names the command of the next phase; from then on, the one /view-work names (Q31).

  **The panel's notes**
  - The file stands in the issue's folder of the main checkout, stays out of git, and stays when a worktree is removed after the merge [71].
  - Opened again, the panel reads the file and adds only what happened since [6].
  - When the file is gone, the panel builds it again from what the commands left; only the times and the tasks the agent wrote down are lost [72].
  - The phases, their order and the short names are kept in one file of the panel, and a change there needs no other change [73].
- Acceptance criteria:

  **Opening the panel**
  - Given no issue, when the panel opens, then it says so and how to give one [74]
  - Given the panel is open, when a command runs, then it leaves the same files as with the panel closed [75]
  - Given a closed panel and work that went on, when it opens again, then it has caught up [76]
  - Given a session with the orchestrator panel, when /view-executor is typed, then it says so and opens nothing [77]
  - Must never: a command runs and the panel, never opened in this session, reads or writes anything [78]
  - Must never: a closed panel goes on reading [79]

  **Setting an issue up the first time**
  - Given a bug, when the panel opens, then Spec and Design show "not needed" and the next command is /fix-work [80]
  - Given an approved spec and no design, when the panel first opens, then Product and Spec are done and Design's usual tasks are planned [81]
  - Given issues kept as files and #14 only on GitHub, when the panel opens on #14, then it says so and names the setting [10]
  - Must never: an issue's kind alone decides the phase of work already begun [82], or an issue with notes is set up again [6]

  **Putting the phase right**
  - Given a phase that is wrong, when the person types /view-executor design, then the panel shows Design and keeps it [25]
  - Given the panel open inside Design, when the person opens "The work is in this phase", then the work is in Design [21]
  - Must never: the panel puts back the phase it had worked out, on its own [39]
  - Must never: naming a phase stops or starts any work [83]

  **Where each phase stands**
  - Given a typed /design-tech, when it starts, then the panel shows Design within 2 seconds [84]
  - Given a spec changed after the plan's yes, when the panel shows, then Design and Code say "check again" [85]
  - Given a merged pull request and a checkpoint nobody ticked, when the panel shows, then Code is done and it reads never ticked [86]
  - Given a session on #17 and #19, when the panel opens, then both show, with phase and count [10]
  - Must never: a phase shows as done before its last yes, while its stop is on [42]
  - Must never: a skipped phase stops the work [87]

  **The usual tasks of a phase**
  - Given a run at light, when the panel shows, then no task appears that light leaves out [88]
  - Given a command gains a step, when it runs, then the step shows with no change to the panel [89]
  - Given a bug, when Code is opened, then it lists find the cause, your yes, the failing test, the fix, the checks and the commit [47] [90]
  - Must never: a housekeeping step that worked shows [50]
  - Must never: a usual task is added to the command's own task list [51]

  **The tasks this piece of work brings up**
  - Given a plan of 11 tasks with 4 done, when Code is opened, then it reads "4 of 11 done" and counts what is left by size [91]
  - Given a technical design that waits on three open areas, when Design is opened, then the task that settles them is blocked and names the three [92]
  - Given a review finding that must be fixed, when Code is opened, then the finding is a task [93]
  - Must never: what the hidden eval holds is shown [94]
  - Must never: the panel ticks a task in the task list [95]

  **The state of each task**
  - Given a page that waits for a yes, when the panel shows, then that task is blocked and the command's later tasks will be blocked [96]
  - Given a half-written spec, when its agent still runs, then the task is in progress [97]
  - Given a change in the session or a newer file, when 2 seconds have passed, then the panel shows it [98]
  - Given a done Design task, when the spec changes, then it says "check again" [60]
  - Must never: a half-written page makes any task done, or an agent saying it is done makes a command's task done [4]
  - Must never: the panel records a result for a command [99]

  **Work that no command does**
  - Given work that no command does, when the agent writes its tasks down, then they show in the phase it named, also after they are finished [100]
  - Given a bug that a session designs by hand, when the panel opens, then the agent names the phase and the panel shows it, not Code [101]
  - Given a review the session started itself, when it runs, then it is a task: who reviews, how long, done when ended [102]
  - Must never: the agent gets the note while a command does the work [103]
  - Must never: the agent gets the note while the panel is closed [2]

  **Moving through the panel**
  - Given the summary, when the person presses Enter on a phase, then its tasks show, and Enter on a task shows it [104]
  - Given the list of issues, when the person presses Enter on one, then its phases show [10]
  - Given an open task, when the person presses Left, Backspace or Esc, then it goes back one level [104]
  - Given a person inside a phase, when the work moves on, then the panel stays and its top line says so [105]
  - Must never: the panel moves the person to another phase or level on its own [68]
  - Must never: typed text goes to the panel [66]

  **The next command, ready to send**
  - Given an empty prompt, when the person presses Enter on the next command, then it stands in the prompt and nothing is sent [106]
  - Given a prompt that holds text, when the person presses Enter on the next command, then the text stays as it was [107]
  - Must never: the panel starts a command, also while it sets an issue up [8] [108]
  - Must never: the panel answers a question for the person [109] [108]

  **The panel's notes**
  - Given an issue that was set up before, when the panel opens again, then its tasks and times are still there [110]
  - Given the notes were deleted, when the panel opens, then the phases and the commands' tasks are back [72]
  - Must never: the notes are committed [111]
  - Must never: a command reads the notes or changes because of them [112]
- Example: Priya's session works on #14. She types /view-executor, and the panel opens on #14: Product done, Spec in progress, "4 of 7 done, 3 left, 2 need you". She opens Spec, then "Your yes to the model", and presses Esc twice to be back. Once the spec is approved she presses Enter on "Next: /design-ux #14", reads it in the prompt, and sends it herself. While #14 is built, the panel shows "5 Cancel a visit", M: tests done, code running, commit to come. A small script makes it show Code too early; she types /view-executor design, and it shows Design until she types /shape-work. #22, a bug she works on by hand, shows Design, "named by Claude". A week after #14 merged and its worktree is gone, the panel still shows when each task ended.

## Sources
- [1] person: statement-2026-12-28-features-19-to-26.md:8
- [2] document: view-executor-definition-and-design.md:25-26
- [3] document: view-executor-definition-and-design.md:16-18
- [4] document: view-executor-definition-and-design.md:119
- [5] document: view-executor-definition-and-design.md:56
- [6] document: view-executor-definition-and-design.md:75
- [7] document: view-executor-definition-and-design.md:261
- [8] person: statement-2026-12-24-review.md:1
- [9] document: view-executor-definition-and-design.md:210
- [10] person: interview-2026-12-24.md:1
- [11] document: view-executor-definition-and-design.md:72
- [12] document: view-executor-definition-and-design.md:212
- [13] document: view-executor-definition-and-design.md:228-229
- [14] document: view-executor-definition-and-design.md:210-216
- [15] document: view-executor-definition-and-design.md:136-151
- [16] document: view-executor-definition-and-design.md:136-184
- [17] document: view-executor-definition-and-design.md:86-94
- [18] document: view-executor-definition-and-design.md:82-83
- [19] document: view-executor-definition-and-design.md:81
- [20] document: view-executor-definition-and-design.md:72-73
- [21] document: view-executor-definition-and-design.md:227
- [22] document: view-executor-definition-and-design.md:58
- [23] document: view-executor-definition-and-design.md:70
- [24] document: view-executor-definition-and-design.md:277
- [25] document: view-executor-definition-and-design.md:354
- [26] document: view-executor-definition-and-design.md:275-278
- [27] document: view-executor-definition-and-design.md:270-271
- [28] document: view-executor-definition-and-design.md:277-278
- [29] document: view-executor-definition-and-design.md:263-268
- [30] document: view-executor-definition-and-design.md:228
- [31] document: view-executor-definition-and-design.md:31-32
- [32] document: view-executor-definition-and-design.md:38-39
- [33] document: view-executor-definition-and-design.md:49
- [34] document: view-executor-definition-and-design.md:546-547
- [35] document: view-executor-definition-and-design.md:59-61
- [36] document: view-executor-definition-and-design.md:63-64
- [37] document: view-executor-definition-and-design.md:45
- [38] document: view-executor-definition-and-design.md:68-69
- [39] document: view-executor-definition-and-design.md:73
- [40] document: view-executor-definition-and-design.md:43
- [41] document: view-executor-definition-and-design.md:51-52
- [42] document: view-executor-definition-and-design.md:121-122
- [43] document: view-executor-definition-and-design.md:113-115
- [44] document: view-executor-definition-and-design.md:202-205
- [45] document: view-executor-definition-and-design.md:597-608
- [46] document: view-executor-definition-and-design.md:610-612
- [47] document: view-executor-definition-and-design.md:92
- [48] document: view-executor-definition-and-design.md:96
- [49] document: view-executor-definition-and-design.md:99-100
- [50] document: view-executor-definition-and-design.md:594-595
- [51] document: view-executor-definition-and-design.md:28
- [52] document: view-executor-definition-and-design.md:245
- [53] document: view-executor-definition-and-design.md:97-98
- [54] document: view-executor-definition-and-design.md:215-216
- [55] document: view-executor-definition-and-design.md:34
- [56] document: statement-2026-12-24-colours.md:1
- [57] document: view-executor-definition-and-design.md:106
- [58] document: view-executor-definition-and-design.md:107
- [59] document: view-executor-definition-and-design.md:108-112
- [60] document: view-executor-definition-and-design.md:115
- [61] document: view-executor-definition-and-design.md:248-249
- [62] document: view-executor-definition-and-design.md:328-329
- [63] document: view-executor-definition-and-design.md:263-264
- [64] document: view-executor-definition-and-design.md:46
- [65] document: view-executor-definition-and-design.md:218-223
- [66] document: view-executor-definition-and-design.md:231-232
- [67] document: view-executor-definition-and-design.md:234
- [68] document: view-executor-definition-and-design.md:233
- [69] document: view-executor-definition-and-design.md:44-45
- [70] document: view-executor-definition-and-design.md:339
- [71] document: view-executor-definition-and-design.md:275-276
- [72] document: view-executor-definition-and-design.md:279-280
- [73] document: view-executor-definition-and-design.md:281-282
- [74] document: view-executor-definition-and-design.md:336
- [75] document: view-executor-definition-and-design.md:335
- [76] document: view-executor-definition-and-design.md:250-251
- [77] document: view-executor-definition-and-design.md:580
- [78] document: view-executor-definition-and-design.md:334
- [79] document: view-executor-definition-and-design.md:361
- [80] document: view-executor-definition-and-design.md:338
- [81] document: view-executor-definition-and-design.md:339, 350-351
- [82] document: view-executor-definition-and-design.md:65-67
- [83] document: view-executor-definition-and-design.md:31-33
- [84] document: view-executor-definition-and-design.md:337
- [85] document: view-executor-definition-and-design.md:344
- [86] document: view-executor-definition-and-design.md:345-346
- [87] document: view-executor-definition-and-design.md:33
- [88] document: view-executor-definition-and-design.md:340
- [89] document: view-executor-definition-and-design.md:349
- [90] document: view-executor-definition-and-design.md:193-197
- [91] document: view-executor-definition-and-design.md:171-173
- [92] document: view-executor-definition-and-design.md:155-159
- [93] document: view-executor-definition-and-design.md:91
- [94] document: view-executor-definition-and-design.md:363
- [95] document: view-executor-definition-and-design.md:31, 362
- [96] document: view-executor-definition-and-design.md:341-342
- [97] document: view-executor-definition-and-design.md:343
- [98] document: view-executor-definition-and-design.md:252
- [99] document: view-executor-definition-and-design.md:249
- [100] document: view-executor-definition-and-design.md:347-348
- [101] document: view-executor-definition-and-design.md:352-353
- [102] person: statement-2026-12-25-who-does-what.md:15
- [103] document: view-executor-definition-and-design.md:264
- [104] document: view-executor-definition-and-design.md:356-357
- [105] document: view-executor-definition-and-design.md:358
- [106] document: view-executor-definition-and-design.md:359-360
- [107] document: view-executor-definition-and-design.md:229
- [108] document: view-executor-definition-and-design.md:364
- [109] document: view-executor-definition-and-design.md:31
- [110] document: view-executor-definition-and-design.md:355
- [111] document: view-executor-definition-and-design.md:276
- [112] document: view-executor-definition-and-design.md:275
