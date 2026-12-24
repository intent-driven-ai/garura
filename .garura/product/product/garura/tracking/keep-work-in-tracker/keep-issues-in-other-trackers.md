# Feature: Keep issues in Jira, ADO or Linear

Recommended: R67, from a document

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
A team that keeps its issues in Jira, ADO or Linear uses the same commands as a team on GitHub or GitLab, with no command that names the tracker [1] [2].

## Context
- Who: a team lead, who names the tracker in the project's settings; a developer, whose commands read and write it (A9, A10) [1].
- Depends on: A9, A10.
- Read first: bi-35; fn-choose-where-work-is-kept; fn-stop-on-tracker-not-built.
- Out of scope: the code itself, which goes to the git remote whatever the tracker [4].

## Expectation
- What the person sees and enters: the tracker's name in the settings, as for GitHub or GitLab [1].
- When it is refused:
  - Reach the tracker > the host could not say or refused
- What the product keeps: the issues on that tracker (DATA.md, An issue on the tracker) [1].
- What it sends: what a command sends to GitHub or GitLab [1].
- Rules:
  - Every command that reads or writes an issue does so on Jira, ADO or Linear as on GitHub [1].
  - Jira is built: `tracker.issues` names it, an issue is its key, such as PAY-123, and pull requests stay on the git host [6].
  - Nothing is written to Jira before the person saw it and said yes [7]. ADO and Linear stop, not built yet [3].
- Acceptance criteria:
  - Given a project whose settings name Jira, when /fix-work files a defect, then, after the person's yes, the issue is on Jira [1] (proven by [8])
  - Given a project on Linear, when /view-work runs, then it shows the open issues of Linear [1]
  - Must never: a command names Jira, ADO or Linear in its own steps [2] (proven by [9])
  - Must never: a tracker named in the settings is replaced by another without a word [1]
- Example: a team on Jira types /shape-work; the issue of the work opens in its Jira project.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:45
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:33
- [3] code: garura:core/components/commands/_shared/settings.py:94
- [4] code: garura:core/config.yaml:8-14
- [5] person: statement-2026-12-21-c21-recs.md:1
- [6] code: garura:core/components/commands/_shared/settings.py:116-124
- [7] test: garura:core/components/commands/_shared/test_jira_tracker.py:247-253
- [8] test: garura:core/components/commands/_shared/test_issues_elsewhere.py:146-153
- [9] test: garura:core/components/commands/_shared/test_issues_elsewhere.py:211-220
