# What the reviews of the first steps settled, for the capability "Work on code that lives outside the home" (#1206, #1207)

The one who builds it decided these after three reviews. The product owner has not confirmed them: each that no earlier answer backs is an
assumption until their yes. Change only the pages of this capability, and what names it. Everything already confirmed stands.

1. The set-up command of a repository runs in a new copy only after the person saw the exact line, with the name of its repository, and said yes
   on that machine. The yes is kept on that machine only. A changed line is asked again. Nothing is made before the yes.
2. When that command fails, the person reads: "Setting up the copy of <repository> for <issue> failed: <the program's name>: <its last line>".
   The whole command is never shown there, because it may hold a password; nor is a password in the last line.
3. A copy is not removed when it holds an environment or secret file that the set-up did not make: nobody can make it again. What a build made is
   removed with the copy, and its folders are named.
4. An address of a repository that holds a name and password or a token is refused, and the person is told to let git's own sign-in do it.
5. A branch that already exists in the team's repository, and that this work did not make, is never used. When the issue's own branch is nowhere any
   more, the run stops and does not start again from the base in silence.
6. Where the base branch is left out, the repository's host is asked which branch work starts from; when it does not say, the run stops.
7. A command typed inside a copy, or in the team's own folder, stops and says from which folder to run it.
8. A repository that an issue works in and that is no longer set stops the run; another one is never taken instead.
9. At first an issue works in one repository at a time. A second one beside work that has not landed is refused with: "<issue> is at work in
   <repository>, and one issue in several repositories is not built yet. File an issue of its own for <repository>." The rule of one executor for
   each repository of an issue stays the aim, and comes when the plan can split the work.
10. A command that cannot work this way yet says so in its first line and changes nothing. That is a step of the build: leave it out of the model.
11. /view-work shows, for each repository an issue needs, the branch, the request and whether it landed.
12. /review-work takes a fix that has no plan and no task list, in one folder too (#1155): the request's text comes from the fix's own commits and the
    promise that was broken, and the reviewers hold the change to the defect as it was reported. This touches the pages of reviewing.

The README of the model still says that the features of this capability "stand as proposed": the product owner confirmed all six by name on
2026-12-24.
