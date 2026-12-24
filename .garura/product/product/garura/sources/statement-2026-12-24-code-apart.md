# What the product owner said, for #1206 and #1207

The need, in the product owner's words: "to support orchestrated ways of working across multiple repositories".

The product owner approved this business intent as worded ("4 yes"):

- Title: Garura supports orchestrated ways of working across multiple repositories
- Outcome: a team's work runs from one home, with several executors at once, each in the right repository.
- Why: teams keep their code in several repositories, and Garura knew one folder.
- Asked by: a team lead.
- Proof: two executors finish work in two repositories at once, and nobody steers them.
- Must not: use another folder without a word, put Garura's files in the team's code, or blame one executor for another.

The capability under it: work on code that lives outside the home.

Its features:
1. Say where the code is.
2. Stop on a wrong code folder.
3. Give each executor its own copy.
4. Judge an executor by its own changes.
5. Name an issue only where its id means something.
6. Find an issue's commits.

On one issue in several repositories: "yes. and if 1 issue needs multiple repos, then we spawn multiple executors, 1 per repo".
So an executor is one issue in one repository, and the issue is done when the last repository it needs has landed.

Where issues and requests are kept, Jira included, stays under bi-35. Its feature "Find the folder of the issue the work is on"
changes: when home and code are apart, the home's branch does not name the issue; the issue is the one typed, else the one the
session works on.

Nothing of this is built yet for a person: the features are wanted, not described from code. The approved design, which stands beside
this file, says how each behaves; take behaviour and the plain lines from it, and leave how it is built out of the model.

The number bi-36 is taken by another piece of work that has not landed: number the new intent bi-37.
Write only this. Other issues of the same intent (a team that merges itself, a risk asked twice, a good run marked incomplete, a model
that keeps up with the team's commits) come later and are not to be written now.
