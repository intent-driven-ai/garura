# When the code is in a repository of its own

Read this only when `run_check.py start` printed `repository` or `repositories`. Garura's files are here, in its home; the code is a copy of
that repository made for this issue, in the folder `code`. The scripts of a command know both. What differs for you:

- **`<W>` is `work`**, and the command's own status file is `status`, as start printed them: each repository of an issue has its own, since
  another session may work on the same issue. `<evidence>/rollback.md` is `rollback@<repository>.md`.
- **An issue in several repositories** has one session for each, and each task of the plan names its repository. You see and do only the work of
  yours. A task that rests on one of another repository waits: say so and stop. The issue is done when each repository has landed.
- **`repositories`, with no `repository`:** `/specify-product`, `/design-ux`, `/design-tech`, `/shape-work` and `/learn-work` work in the home and
  change no code: they read it where the team keeps it, as it stands there now. There is no
  branch to switch to.
- **Files of the home.** Another session may commit there at the same moment. Where a step of any command commits files of an issue with git, use `python3 <S>/where.py commit --issue-dir <I> --message "<the subject>" [--files
  <each page of the model or the context this run wrote>]`: it commits the issue's own files and those, on the branch the home is on, the default one too.

- **Say the `where` line** to the person once, at the start: "Home: here. Code: web-app, in its own copy for PAY-123, from main."
- **Which repository.** `needs: code` from start: several are set and nothing says which. Ask the person `show`, and start again with
  `--code <their answer>`. What they typed with the command, `--code api`, goes to start. After that every script knows it.
- **The copy** is made by the script that cuts the branch, in `/build-work` the first time a task begins. It prints `code`, the folder, and `start_head`, the commit the work starts from:
  use those two wherever a step says the tree or `git rev-parse HEAD`. Where it prints `base`, that is the `<base branch>` of every step.
- **`needs: setup-yes`** from that script: a new copy is set up by a command nobody on this machine said yes to. Show the person `show`
  exactly as it is and wait. After an explicit yes run the same line again with `--setup-yes "<their whole message, as typed>"`: the script
  looks for it in the session, after the line was shown. Never run the command yourself, never say the yes for them.
- **Paths.** A file of the code is named as it stands in that repository, `src/app.ts`, in every `--files`, `--tests` and `--scope`. The
  folders of an issue and `<product>`, `<arch>` and `<ux>` are in the home. No script takes a folder for the code.
- **Git.** Never run git in the home for the code, and never in the team's own folder. A git command a step gives you for the code runs in the
  copy: `git -C <code> ...`. Garura's files are committed in the home by the scripts, and are never put into the code.
- **The id in a commit.** A subject that ends with a finding and the issue, `(F3, PAY-123)`, uses `named_in_code`; empty: `(F3)` alone.
- **`changed_by_others`** in the scope check: pages of the home somebody else changed meanwhile. Name them in the reply; they are not this fix's.
- **After the merge** the copy goes, with its branch, once nothing in it is unsaved. Work that goes on later on the same issue starts with
  `/fix-work` again: it gets a new copy from the newest base, and a request of its own.
- **A script stops** because a folder is missing, is another repository, is on another branch or holds changes that are not this work's: tell the
  person its line and stop. Never go on in another folder, and never put it right yourself.
- **The cause is in another repository** than this run's: nothing is fixed. Say which one, and that a new executor starts there:
  `/fix-work <issue> --code <that repository>`, in a session of its own.
