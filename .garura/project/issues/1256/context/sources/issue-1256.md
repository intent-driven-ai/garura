# The panel: Done lately lists finished issues only, and Drift lists every finished issue that is not processed yet

In the orchestrator panel, Done lately and Drift do not talk about the same thing. Done mixes issues with pull requests, and Drift leaves out finished issues that still have to be processed.

## What each section is for (the product owner, 2026-12-28)

- **Done lately:** the issues that are finished. An issue comes in when it is closed as done, not because of a title. It shows the last 7.
- **Drift:** the finished issues whose result is not yet in the product model or in the project's context. Something can drift only once it is done. It shows all of them, since each still has to be processed.
- **Both name the issue's number.** So the same issue can stand in both: finished, and still to be processed.

## What happens today (`work_list.py minute`, on 2026-12-28)

**Done lately**
- Pull requests with no issue stand in it as if they were issues: #1236 ("V3.1.0"), #1237 (the installer), #1231 (show designs in the chat). Three of the first seven lines are pull requests.
- For these the title is that of a commit with its first words taken off, which gives lines such as "V3.1.0".

**Drift**
- **It misses finished work.** #1240 closed on 27 December, and six pages of the product model are out of date because of it. #1247 closed on 28 December. Neither stands in Drift: both name a feature that the model holds, and the panel looks at nothing more.
- **It happened again on 2026-12-30, with #1249 and #1262** (one analysis before anything is built; the approval page showed the wrong part). Both were finished, `/learn-work` had not run on either, and neither stood in Drift. The product owner asked: "if these are done, why don't they show up in Drift?" The features named for them exist in the model, and that is all the panel looks at. The more carefully an issue's features are named, the surer it is to be missing from Drift.
- **The other way round, it shows what is not drift.** The model was rebuilt on 2026-12-28 (#1258), and since then a dozen lines say "not in the model: fn-...", only because a feature got another name. #1206 and #1216 stand there, though both were learned from.
- **It does not look at the project's context at all.** Whether `/learn-work` has run on an issue is not asked. On 28 December #1196, #1198, #1240 and #1247 had not been learned from.
- "26 landed issues name no feature of the model" names none of them.
- It looks back only as far as the tracker's last 30 and a number of days, so older work drops out without having been processed.
- Four lines are sentences that somebody typed, and go only by hand.

## What should happen

1. **Done lately** lists closed issues only, newest first, by the time they were closed. An issue closed as not planned is no finished work. A merged request with no issue has no place there.
2. **Drift** asks two questions of each finished issue:
   - Does the product model say what this built? `/learn-work` answers that when it compares the pages.
   - Has the project learned from it? The issue's folder has the record of the `/learn-work` run.
   
   The line says which is missing, such as "#1240: not learned yet" or "#1206: 2 pages of the model are old".
3. **An issue leaves Drift by itself** when `/learn-work` has finished on it, also when there was nothing to learn.
4. **Drift is complete.** It has no limit of days or number. From which issue on it counts is a setting of the project, so that work from before Garura does not fill it.

This takes in #1239 (landed work stays in Drift after the product model has caught up with it).

**Must never:** an issue disappears from Drift unprocessed.

Serves: garura fn-hold-drift-until-model-catches-up fn-list-what-landed


## Comments

Changed by the product owner's decision of 2026-12-30 in #1271: `/learn-work` no longer touches the product model; that becomes the work of Argus. So an issue leaves Drift when `/learn-work` has finished on it, and the question "does the product model say what this built?" needs another answer than `/learn-work`. Settle in the design whether the panel still asks it before Argus does.

Proposed to the product owner on 2027-01-01, when they put this issue first: Drift leaves the product model out until Argus looks after it, and lists each finished issue that /learn-work has not finished on. The page of /specify-product confirms it. Seen that day: 14 lines of Drift say "not in the model" only because the model was rebuilt and its features got other names. #1216 and #1198 stand there although the project learned from both. Nothing that a person does takes those lines away.
