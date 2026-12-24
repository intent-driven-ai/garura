# Sending to the Tracker

The rule for a command whose script answers with `waits`. On some trackers nothing is written until the
person has seen it: the script has written nothing and says what waits. This file is not context. The install
lays it beside the installed skills, at `_shared/sending-to-the-tracker.md`.

`waits` holds three things:

- `page`: what would be written, in plain words.
- `send`: the lines that write it, in order.
- `ask`: whether the person is asked first.

## What to do

1. **Show `page` exactly as it is, and under it each line of `send` as it is written,** in a block of code. Say in
   one sentence what happens after a yes.
2. **`ask` is true:** wait for the person's typed yes. "Sounds good" or "whatever you think" is not a yes. You need
   not ask again only when a page of this run showed these same lines and the person said yes to that page. A stop
   that was skipped showed nothing, so then you ask.
   **`ask` is false:** go on.
3. **Run each line of `send` exactly as it stands,** each as a call of its own, in order. Never put it in a
   script, join it to another command or change a word: a person's own rules on what may be written look at the
   line. Its first half checks that they are signed in to the project's own site, and nothing is written when they
   are not. When their tool refuses or they turn the line down, that is a no.
4. **Run the script again, with the same arguments,** or the one the command names here. It reads what the tracker
   answered and goes on. Never run a line of `send` a second time yourself.
5. **It says no, or that the write may already be there:** tell the person its own plain line. Never write the
   same thing another way.
   **It answers with `waits` again:** say its plain line, and do not try a third time in this run.

## On a no

Nothing was written. When the command cannot go on without it (it has no issue to work on), stop and say so.
The person may write it in the tracker by hand and give you the issue. Otherwise go on, and name in the reply
what is still owed in the tracker.
