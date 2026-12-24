# The first trial on a real Jira (#1203)

For the product owner to run, in a practice project, in this order. The made-up `acli` of the tests follows Atlassian's
documentation; this shows what the real one prints. Put your own project's key for PAY, and the key the create gives for PAY-1.
Each answer goes to a file, so it can be looked at afterwards. Nothing here holds a token; do not send the first answer on if
yours shows one.

1. **Who is signed in.** `acli jira auth login --web`, then `acli jira auth status`
   Look for: a line that starts with `Site:` and the address, as `jira.site` in the settings has it without `https://`. Garura
   reads the site from that line, and stops when there is none.
2. **What kinds the project has.** `acli jira project view --key PAY --json`
   Look for: a list named `issueTypes`, each with a `name` and `subtask`.
3. **A new issue.** `acli jira workitem create --project PAY --type Task --summary "Garura trial" --description "Please ignore" --json > create.txt 2>&1`
   Look for: JSON with the new `key`, and whether a line of text stands before it.
4. **A search right after it.** `acli jira workitem search --jql 'project = "PAY" AND statusCategory != Done ORDER BY created DESC' --fields key,summary,status,issuetype,labels --paginate --json`
   Look for: a list of issues with `key` and `fields`; whether the new issue is there at once, or how long it takes; and in
   `status` the word in `statusCategory.key` for a done issue. Then the finished ones, as the panels ask for them:
   `acli jira workitem search --jql 'project = "PAY" AND statusCategory = Done ORDER BY updated DESC' --fields key,summary,status,issuetype,labels,resolution,resolutiondate,description --limit 30 --json`
   Look for: whether every field is allowed. When one is refused, note its name and try without `resolution` first.
5. **The issue.** `acli jira workitem view PAY-1 --fields summary,status,issuetype,labels,description --json`
   Look for: the same shape, and the description as a document (`"type": "doc"`) or as plain text.
   And `acli jira workitem view PAY-1 --fields creator --json`: a `creator` with a `displayName`?
6. **A comment.** Put `{"type":"doc","version":1,"content":[{"type":"heading","attrs":{"level":2},"content":[{"type":"text","text":"Trial"}]}]}`
   in `comment.json`, then `acli jira workitem comment create --key PAY-1 --body-file comment.json --json > comment.txt 2>&1`
   Look for: an `id` in the answer. Without one, no verdict on the issue ever counts as yours. In Jira: is "Trial" a heading?
7. **The comments.** `acli jira workitem comment list --key PAY-1 --paginate --json`
   Look for: the same `id`, `author.displayName`, `created`, and the body as a document or as plain text.
8. **The move to done.** `acli jira workitem transition --key PAY-1 --status "Done" --yes --json > move.txt 2>&1`
   Look for: what a success prints. Then once more with a state that does not exist: does the refusal say so in words?
9. **The whole way.** With the settings of the usage guide: `/fix-work` with one small bug and no number, then `/review-work` and
   `/merge-work`. Look for: Claude Code asks before each of the three writes, each page names the site, one issue and one
   comment stand in Jira, and the issue is in your state for done.

What differs is changed in one file, `jira_tracker.py`.
