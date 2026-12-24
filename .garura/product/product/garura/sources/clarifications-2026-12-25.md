# Answers to what the fresh-eyes review of 2026-12-25 asked (#1206, #1155)

From the one who builds it; an assumption until the product owner's yes.

1. More work after a landing: when the issue's work in a repository has landed and its branch is gone, the next run starts a new branch from the base
   and says so. The run stops only when the lost branch held work that has not landed. Q45's proposed answer stands, and the pages say the same.
2. A fix with no plan: the request's title is what the fix's commit says now works, with the issue's id where that id means something. It closes the
   issue, or names it, by the same rule as any request. With no issue, or on the base branch, the review stops with the messages it has today.
   The broken promise is the feature and the criterion the analysis of /fix-work names; it goes to the reviewers as the one criterion the change
   claims, with its feature page, and the coverage reviewer and the missing-test rule work on it. With no product model, or no criterion named, the
   request leaves that part out and the reviewers hold the change to the reported defect alone. The defect is given beside the criteria, not in place
   of them.
3. One executor for each repository of an issue is the rule. That the first version refuses a second repository beside work that has not landed is a
   step of the build; it stays in Q44 alone.
4. A copy is cleared once the issue's work in that one repository has landed; the issue's other repositories do not hold it back.
5. /view-work: a fix with no plan goes to the review, not to planning. The page on the next command and the page on a pull request's state change with it;
   for an issue in several repositories the view shows the branch, the request and the landing of each.
6. A repository the issue works in that is no longer set stops the run, before any other way of choosing one. The message: "<issue> is in <repository>,
   which is no longer set under `code:` in .garura/core/config.yaml. Those set are <repositories>."
7. The yes to a set-up command, and when a copy is cleared or kept, were not asked for by the product owner. They are proposals of the one who builds it:
   word them so.
8. The yes to a set-up command belongs in the list of yeses that no setting turns off.
9. A copy is kept when it holds a file git does not know that neither the set-up nor a build tool made, whatever its name, such as a local database, and
   when a secret file the set-up made was changed since. The message names the files. What a build tool made, such as node_modules or dist, goes with the
   copy, and its folders are named.
