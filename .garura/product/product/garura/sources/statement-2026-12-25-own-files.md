One rule changes on the page "Find each agent that was told or opened what it may not" (fn-find-agent-leaks), for #1210 (a good run is marked incomplete because an agent read its own proof again).

- An agent may read back a file it made itself in the same run: that is no leak, and the run closes as done.
- A file is the agent's own only when all three hold: the session record shows that it made the file before it read it (a new file, not an edit of one that was there; a file that one of Garura's own scripts saved for it with --out or --log counts); nobody else in the run, neither another agent nor the command, wrote to it; and it is one of the run's working files or run records.
- Must never: because of this, an agent opens the hidden eval, the test files it may not see, or what another agent wrote, and no leak is named.
- A run is marked incomplete only for something that breaks a promise, and the message says which.

No other page changes. The product owner said yes to this design: "yes, go ahead, and do all steps to hand it back to orchestrator".
