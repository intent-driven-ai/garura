Adapted from addyosmani/agent-skills@57d90c8 skills/observability-and-instrumentation/SKILL.md, references/observability-checklist.md (MIT)

# Reviewing for observability

## When this applies

Use this shelf when a change will run where people depend on it and adds a new endpoint, service,
background job, queue, retry, external call or alert. A person on call must be able to tell what the
system is doing, and why, from the outside, without reading the source. `review-work` reads this
shelf when a change of this kind is in the diff, and `validate-work` checks the telemetry once the
change runs. The reviewer is a fresh-context agent: it receives the diff, the telemetry output when
there is any, and this shelf, and **never receives** the author's reasoning or the other reviewers'
findings. This shelf is not for fixing a failure that is happening now (see
`knowledge/review/debugging.md`) or for speeding up measured slowness (see
`knowledge/review/performance.md`).

## Start from the questions on-call will ask

Telemetry with no question behind it is noise. The change, or its pull request, names two to four
questions a person on call will ask about this feature, for example:

- What share of payments succeed on the first try, and what share only after a retry?
- When a payment fails for good, why: a provider error, a timeout or bad input?
- Is the provider slower than usual?

Each new log line, metric, span and alert answers one of them. A reviewer who finds no questions
raises a Required finding: the instrumentation cannot be judged.

## Pick the signal that fits the question

| Signal | Answers | Cost | Example |
|---|---|---|---|
| Structured log | What happened in this one case? | Grows with traffic | `payment_failed` with the provider's error code |
| Metric | How often, how fast, in total? | Fixed per series | p99 latency of calls to the provider |
| Trace | Where did the time go across services? | Per request, usually sampled | One slow checkout, step by step |

Metrics show **that** something is wrong, traces show **where**, logs show **why**.

## The checklist

**Logs**
- Each log line is structured (JSON) with a stable event name and fields a machine can query, not a
  sentence built by string interpolation.
- A correlation ID is created or accepted at the boundary, attached to every line and span, and
  passed on with every outgoing call and queue message.
- When several entry points (a scheduler, a replay endpoint, a manual run) write to one log, each
  line names its entry point, set where the run starts and passed on with the correlation ID.
- Levels mean one thing each: `error` when an invariant broke and someone may need to act, `warn`
  when something degraded but was handled, `info` for a significant business event, `debug` off in
  production.
- No secret, token, password or unmasked personal data appears in any line. Fields are allowlisted;
  whole request bodies and auth headers are never logged. External calls log endpoint, status,
  latency and attempt count only.

**Metrics**
- Every endpoint and every external dependency has rate, errors and duration.
- Every resource (queue, pool, host) has utilisation, saturation and errors; every queue has depth
  and processing time.
- Latency is a histogram read at p50, p95 and p99, never an average.
- Labels come from small fixed sets (route template, status class such as `5xx`, provider name).
  A user ID, tenant ID, email, raw URL, request ID or error text as a label is a defect: each
  distinct value makes a new series.

**Traces**
- Tracing starts before anything else loads, with automatic instrumentation for HTTP, RPC and
  database clients.
- Trace context crosses every boundary, including queue messages.
- Hand-made spans wrap only meaningful units of work, with the attributes on-call filters by, and
  never secrets or personal data.
- Sampling is low by default and keeps every error where the tooling allows it.

**Alerts**
- An alert fires on a symptom people feel (error rate, p99 latency, queue age), not on a cause (CPU,
  disk, one restart); causes go on a dashboard.
- Each alert is actionable, links to a runbook of at least three lines (what it means, the first
  check to run, whom to call), and has a threshold and duration backed by a target or past data.
- Two levels only: page (people are hurt, act now) and ticket (degraded, act this week).
- Each new alert was fired once on purpose and reached the right channel.

**Proof the telemetry works**
Instrumentation is code and can be wrong. The change shows evidence that an error forced in a test
environment was found in the logs by its correlation ID, that test traffic produced the expected
metric series with sane values, that one request was followed end to end with no broken spans, and
that an induced failure was diagnosed from telemetry alone.

## Severity

| Level | Meaning | Examples |
|---|---|---|
| **Critical** | Telemetry leaks secrets or personal data, or will take the metrics system down. Blocks the merge. | A token in a log line; a user ID as a metric label |
| **Required** | A failure of the new code would be invisible or impossible to trace. Fixed before merge. | Retries or external calls with no telemetry; no correlation ID; latency as an average; an alert with no runbook |
| **Optional** | Telemetry works but answers its question poorly. | A cause-based alert that pages; a dashboard with a 30-day default range |
| **Nit** | Naming or level choices with little effect. | An `info` line that should be `debug` |

Each finding names the file and line, the on-call question it leaves unanswered, and the specific
change that answers it.

## Excuses that do not hold

| Excuse | Answer |
|---|---|
| "I will add logging once it works." | Then the first incident is when you find out you are blind. |
| "More logs give more visibility." | Unstructured noise slows an incident; three queryable events beat three hundred sentences. |
| "A user ID label makes debugging easier." | It makes the metrics system fall over. Put it in logs and traces. |
| "Alert on everything, tune later." | A noisy pager teaches people to ignore it, and the tuning never comes. |

## Related

- `knowledge/review/security.md` — what must never reach a log.
- `knowledge/review/debugging.md` — using this telemetry when something breaks.
- `knowledge/review/performance.md` — the budgets these metrics guard.
