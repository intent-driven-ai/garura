# Eval step libraries

One step library for each surface kind a hidden eval runs on: every sentence an eval step may use,
each one an exact action or check that a runner does with no agent. The rules of an eval:
`standards/rules/eval-format.md`.

## Contents

| Path | Surface kind | Consumers |
|------|--------------|-----------|
| `steps-command-line.yaml` | command line, including a Claude Code command run in a test project | the command that writes the hidden eval, the runner that runs it |

A library for the browser page, the mobile app and the backend endpoint is added when a feature
first needs it.
