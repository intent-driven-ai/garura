# Sending to the Tracker

The rule for a command whose script answers with `waits`. On some trackers nothing is written until the
person has seen it: the script has written nothing and says what waits. This file is not context. The install
lays it beside the installed skills, at `_shared/sending-to-the-tracker.md`.

`waits` holds three things:

- `page`: what would be written, in plain words.
- `send`: the lines that write it, in order.
- `ask`: whether the person is asked first.

## What to do

1. **Show `page` exactly as it is.** Say in one sentence what happens after a yes.
2. **`ask` is true:** wait for the person's typed yes. "Sounds good" or "whatever you think" is not a yes. When
   the page they just said yes to in this run named this very write, that yes counts and you do not ask again.
   **`ask` is false:** go on.
3. **Run each line of `send` exactly as it stands,** each as a call of its own, in order. Never put it in a
   script, join it to another command or change a word: a person's own rules on what may be written look at the
   line. When their tool refuses or they turn the line down, that is a no.
4. **Run the same script again, with the same arguments.** It looks whether the write is there and goes on as
   if it had just been made. Never run a line of `send` a second time yourself.
5. **It answers with `waits` again:** the tracker did not take it. Tell the person the script's own plain line,
   and do not try a third time in this run.

## On a no

Nothing was written. When the command cannot go on without it (it has no issue to work on), stop and say so.
The person may write it in the tracker by hand and give you the issue. Otherwise go on, and name in the reply
what is still owed in the tracker.
