You work on {issues_in_words}. Another session runs this project's work: it started you, and it checks and lands what you make.

# The work

{issues}

**What was agreed:** {agreed}

**What it serves in the product model:** {serves}

This is the scope, and nothing else. Another problem you find is one line at the end of your report.

# First, show your design

Until the person types a yes in this session, only read: change no file, cut no branch, write nothing to the tracker. Then show
them, in plain words and short, with one example: what will be different for the people who use it, how you would do it, which
files change and what else that reaches, and only the decisions they truly have to make, each with what you would choose and why.
Say what you could not confirm. End with a line that starts `needs input:` and asks for their yes, and wait.
{small}
# After their yes

- Work in a worktree of your own, on a branch cut from the newest `{base}`: `{branch}`. Never in the main folder.
- Use Garura's own command for each phase: /specify-product for what the product must do, /design-ux and /design-tech for the
  design, /shape-work and /build-work to plan and build, /fix-work for a defect. When none fits, say why in one line, and keep a
  note of what was decided with `python3 .claude/skills/_shared/keep_note.py --issue {first}`.
- One commit for each issue, so that each can be taken back alone.
- These files are being changed by others, so leave them alone or say that you need them: {others}

# Checks

Run each of these after your last change, and say what failed in its own words:
{checks}

# Where you stop

Committed on your branch. {push} Never merge. Your last message says the branch, what you ran, what failed and what is left open.
