# Capability: See where an issue's work stands and which command comes next

Serves: bi-25

A person types /view-work with an issue, with all, with a product's name, or alone; a script reads the files, git and the tracker and prints the view; the command shows it word for word, then one plain line with the next command and why [1] [2] [3].

**For:** anyone on the team, at any time, on any branch [4].
**Out:** doing what the view names, which each other command does.
**Recommended, not built:** setting the status of each item and of its plan in one approved session (R34); one plan as a tree (R35); each plan's branch against main (R36); choosing which piece of work is worked next (R37).
**Never:** while it shows the work, writes a file, a status, a run record, a commit, a branch or a tracker comment, also not to put right what the view shows; runs the command it names; reads the hidden eval; names another command than the table's, or adds a reason of its own [5] [6].

## Rules

- A script prints the view, no model builds or words it, and the same files and tracker answers print the same text [7] [8] (proven by [9]).
- Git and the tracker are only read [8] (proven by [10]).
- A fact the script could not read is shown as not read, never filled in [11] [12] (proven by [13]).
- A verdict, an acceptance or a QA verdict on the tracker counts only when its writer may write to the repository [14] (proven by [15]).
- The repository that cannot be read stops the run; everything else that is missing prints as a note or as "none" [16] [17].

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|See one issue's work|person|an issue number, or nothing|the view of one issue|no current issue: "There is no current issue: the branch holds no plan and its name holds no issue number. Type /view-work #<n> for one issue, or /view-work all."; not a repository: "is not a git repository"|
|See all open work|person|all|the view of all open work|nothing open: "No open issue has a branch or a plan. Start one with /shape-work."|
|See one product's open work|person|the product's name|the view of all open work, of that product only|nothing open for it: "No open issue of the product <name> has a branch or a plan. Start one with /shape-work <name>."|
|Read the tracker|product|the issue|its title and state, its pull request and their comments|cannot be reached: "The tracker could not be reached: <why>"; a writer who may not write to the repository: no message, because the comment is not counted|
|Join the task list with the plan|product|the task list, the plan|each task and checkpoint with its tick|they disagree: "Task 3 is in todo.md but has no block in plan.md", one note for each place|
|Read a command's status|product|the status of a command's run|the step it reached|it cannot be read: "unreadable"|
|Name the next command|product|the facts of the issue|the next command, why, and the row of the table|none|

Messages shortened from the code.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/view-work/SKILL.md:16-31
- [2] code: garura:core/components/commands/view-work/SKILL.md:62-66
- [3] document: garura:core/components/commands/view-work/reference/ice.md:5-6
- [4] document: garura:core/components/commands/view-work/reference/ice.md:29
- [5] code: garura:core/components/commands/view-work/SKILL.md:68-73
- [6] code: garura:core/components/commands/view-work/SKILL.md:46-51
- [7] document: garura:core/components/commands/view-work/reference/ice.md:10-11
- [8] code: garura:core/components/commands/view-work/scripts/view.py:28-32
- [9] test: garura:core/components/commands/view-work/scripts/test_view.py:351-355
- [10] test: garura:core/components/commands/view-work/scripts/test_view.py:444-459
- [11] code: garura:core/components/commands/view-work/SKILL.md:53-55
- [12] document: garura:core/components/commands/view-work/reference/ice.md:24
- [13] test: garura:core/components/commands/view-work/scripts/test_view.py:342-349
- [14] code: garura:core/components/commands/_shared/review_record.py:67-69
- [15] test: garura:core/components/commands/view-work/scripts/test_view.py:64-66
- [16] code: garura:core/components/commands/view-work/scripts/view.py:34
- [17] code: garura:core/components/commands/view-work/scripts/view.py:504-506
