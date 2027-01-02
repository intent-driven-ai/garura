# After /learn-work on several issues, only one of them counts as learned from

One `/learn-work` run can learn from several issues. Afterwards only one of them counts as learned from, and Garura still takes the others for issues that nobody has learned from.

**Steps**
1. Run `/learn-work garura --issues 1224,1240,1246,1247,1282,1283`, say yes, and land the lessons.
2. For each of the six issues, run `python3 .claude/skills/view-work/scripts/view.py current --issue <n> --json` and read `facts.learned`.

**What happens**

| Issue | `learned` |
|---|---|
| #1246 (one known lesson stopped a whole run of /learn-work) | true |
| #1224 (every run writes agent-usage.json) | false |
| #1240 (/learn-work finds what the next builder must know) | false |
| #1247 (no limit of words on what a person approves) | false |
| #1282 (the page of /specify-product shows why and the exact change) | false |
| #1283 (one yes to that page also confirms its features) | false |

The run keeps its record and the approval only in the folder of the issue whose work landed last, #1246. `/view-work` looks in each issue's own folder, and finds nothing for the other five. The start of the run also names only #1246, so the commit that the command prescribes would read "lessons of #1246", and the heading of the run record names #1246 alone.

**What should happen**
- After a run over several issues, each of them counts as learned from.
- The run record and the commit name all the issues of the run.

**Why it matters**
Somebody would run `/learn-work` on the five issues again.

**Where:** `named` in what `run_check.py start` prints, and the run record, in `core/components/commands/_shared/`; `learned` in `core/components/commands/view-work/scripts/view.py`.

Seen on main a5dd18dd.

Serves: garura fn-find-lessons

