# What the design leaves open, answered by the one who designed it (#1206, #1207)

The product owner has not seen these yet. Each is an assumption until the yes on the page.

1. The intent is bi-37. The number in the statement is out of date: that work lands later and takes the next free number.
2. The install adds the coding tool's setting for background sessions only where code repositories are set. The product owner said yes to exactly this ("3 yes"), so it is the one exception to the rule that the install changes no setting of the coding tool without a yes. It says so in one plain line.
3. The issue closes when the last repository it needs has landed, never at the first landing. A request in a team's repository never closes the issue by its own words when the issue needs more than one repository.
4. When home and code are one folder, the branch keeps the issue's number, because Garura finds the issue by it and a branch name points at nothing. Only commits, titles, texts of requests and comments follow the rule of the id. With no git host at all, a local number stays in the commits as today: it points at nothing else. With home and code apart, the branch holds the key, or no id when the id means nothing there.
5. Pages of other commands that take the issue from the branch, close it on a merge, or write #<n>, change in the step that builds each command, not now. The new pages hold the rule for a project with code repositories set, and win there until then.
6. When home and code are apart, a request is found from the home's own record of the issue, never by a branch's number.
7. Two executors of one issue in two repositories each have working files and a record of their own, named by the repository. An executor answers for those, for its own copy, and for what its own agents wrote. What the issue shares (the plan, the task list, the notes) is only added to or ticked, one writer at a time.
8. Garura's records are committed in the home, on the branch the home is on. Each run commits only its own files. A home that is no git repository keeps them as files.
9. Each task of a plan names its repository; the cause of a defect names one too. The issue keeps the list of repositories it needs, from the plan's yes on, or from the cause.
10. The product's repositories are the ones its model lists. With several, and nothing else that says which, the person is asked once.
11. The platform set for a code repository decides where its requests open. The project's one tracker setting then says only where the issues are.
12. Each code repository has a test command of its own, in the design of the product. That changes the pages of building and validating when they are built.
13. With no base given, work starts from the default branch of the repository's host. When the set-up command fails, the run stops, names the command and its last line, and runs it again next time.
14. A change in the home that this run's agents did not write is named and not blamed, whoever made it, also a person by hand.
15. That a command refuses to work apart until it is built is a step of the build, not a rule of the product: leave it out of the model.
