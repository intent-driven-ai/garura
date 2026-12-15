# #1085 Argus: a person answers everything Garura asks them, one card at a time

## What is wanted

A person opens Argus on a phone or a laptop and sees what Garura needs from them, as a short stack of cards. They swipe through it in a few minutes, and Garura carries on with their answers. They never have to open a folder of files to know what they are approving.

## Why now

Every Garura command that stops for a person now writes one page of at most 600 words: what is being approved, what changed since last time, the assumptions that matter, and the open questions, each with a proposed answer. From a first brief to a ready task list, that is about 2,300 words in all. The pages exist; what is missing is an easy way to answer them away from the terminal.

## The reviews a person does

| # | When | The person decides |
|---|---|---|
| 1 | after `/specify-product` | Is this what I asked for? |
| 2 | after `/design-ux` | Are these the right screens and steps? |
| 3 | after `/design-tech` | What is it built with, what must every change pass, and which choices are hard to undo? |
| 4 | after `/shape-work` | Is this the right list of work, in the right order? |
| 5 | during `/build-work` or `/fix-work` | The builder is stuck on a decision only I can make |
| 6 | after `/review-work` | What do we do about what the reviewers found? |
| 7 | before `/merge-work` | Does this go to main now? |
| 8 | after `/validate-work` | It failed or could not be fully checked: what next? |
| 9 | after `/learn-work` | Which lessons does the project keep, and which go to every project? |
| 10 | at the end of a release | Do I accept this work? |

Each has its own issue below. Two more cover what they share: how cards and answers pass between Garura and Argus, and how swiping works.

## What stays true

- Garura does the work. Argus shows what Garura prepared and takes the person's answers; it never decides, writes or changes anything itself.
- A swipe counts exactly like a typed "yes": it is recorded with who, when and what they saw.
- The terminal keeps working. Argus is another way to answer, never the only one.

## Done when

- [ ] A person can do all ten reviews in Argus, from a phone, without opening a file.
- [ ] Every answer given in Argus reaches the command that asked for it, and the command carries on.


