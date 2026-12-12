Adapted from addyosmani/agent-skills@57d90c8 skills/performance-optimization/SKILL.md, references/performance-checklist.md, agents/web-performance-auditor.md (MIT)

# Reviewing for performance

## When this applies

Use this shelf when the spec or the project's quality floor sets a speed or size target, when
someone reports that something is slow, when a change touches a hot path (a list, a query, a
loop over many records, start-up code), or when a change adds weight to what a person downloads.
`validate-work` runs the performance lens with it. The performance reviewer is a fresh-context
agent: it receives the change, the running product or its measurements, the targets and this
shelf, and **never receives** the author's reasoning or the other reviewers' findings. It applies
to four kinds of work, not only web pages: a web page, an API response, the start-up or setup time
of a command-line tool or service, and a batch job.

## Measure first

A change made to be faster is a guess until it is measured. The reviewer holds every claim to
this order:

1. **Measure** a baseline with real numbers, under stated conditions.
2. **Find the bottleneck** in that measurement. Do not assume it.
3. **Fix that one thing**, and nothing else in the same change.
4. **Measure again** the same way: the same command, the same data, the same warm or cold state,
   repeated enough times to see the run-to-run spread.
5. **Keep or revert.** Keep the change only when it beats the spread and every test still passes.
   A neutral result is a revert. A gain that needed a test changed, skipped or deleted is a
   regression, not a gain.
6. **Guard** the number the user feels with a budget check in the build, and with monitoring
   where the product runs.

Every attempt is logged, kept or reverted, with baseline, result and why (in the pull request or a
`PERF.md`), so a dead idea is not tried again.

**Honesty rule.** A reviewer reading only source code cannot measure anything. Without measured
data it labels each finding "potential impact" and writes "not measured" in place of numbers. When
data is given, each number names its source (a lab run, field data from real users, a profile, a
benchmark). Lab and field numbers are never presented as each other. A made-up number is worse than
no number.

## Budgets for each kind of work

The project's quality floor (`standards/rules/quality-floor.md`) sets the real budgets. Where it
sets none, the reviewer proposes these starting defaults and marks them as assumptions. The web
and API figures come from the source practice; the start-up and batch figures are Garura's starting
points, to be replaced by the project's own measurements.

| Kind of work | What to measure | Starting budget |
|---|---|---|
| **Web page** | Largest Contentful Paint, Interaction to Next Paint, Cumulative Layout Shift at the 75th percentile of real users; initial script and style weight | LCP 2.5 s or less, INP 200 ms or less, CLS 0.1 or less; scripts under 200 KB and styles under 50 KB compressed on first load |
| **API response** | Latency at p50, p95 and p99 under a stated load; response size; number of queries per request | p95 under 200 ms for a simple read; the query count does not grow with the number of rows returned |
| **Start-up or setup** | Time from launch to first useful output for a command-line tool, or to ready for a service; time for a fresh install or setup | A `--help` or no-op run of a command-line tool under 0.5 s; the service's readiness time stated and checked |
| **Batch job** | Records per second, total run time for a stated data size, peak memory, behaviour when the input doubles | Memory stays flat as input grows (streamed, not loaded whole); run time grows no faster than the input |

## Where to look

| Symptom | Likely cause | How to confirm |
|---|---|---|
| Slow first page load | Large script bundle, render-blocking styles, slow server response | The network waterfall; time to first byte |
| Layout jumps | Images or embeds with no size, late fonts | Layout-shift attribution |
| Sluggish clicks | Long tasks (over 50 ms) on the main thread | A performance trace |
| One endpoint slow | One query per row (N+1), a missing or unusable index | The query log; the query plan before and after |
| Every endpoint slow at once | Connection pool exhausted, CPU or memory pressure | Time spent waiting for a connection; pool and host metrics |
| Slow start-up | Heavy imports or work at load time, network calls before the first output | A start-up profile; import timing |
| Batch slows or dies on large input | The whole input held in memory, per-record round trips | Peak memory against input size; calls per record |
| Memory keeps growing | An unbounded cache or a leaked reference | Two heap snapshots, compared |

## The checklist

**Data access**
- No query runs once per row; related data comes in the same query or one batch.
- Every list endpoint pages with a limit and a stable order.
- A new index comes with the query plan before and after; an index that did not change the plan is
  removed. Write-heavy tables count the write cost of every index.
- One connection pool per process, with `instances × pool size` under the database's limit and a
  timeout that fails fast. Pool exhaustion is diagnosed (long transactions, a missing `await`, a
  leaked client) before the pool is enlarged.

**Caching**
- A cache sits only in front of a call measured as expensive and read far more often than written.
- The cache key holds every input the result depends on: tenant, viewer, locale, permissions, flags.
- One invalidation strategy, a written staleness window, a memory ceiling, protection against a
  stampede on hot keys, and a hit rate someone watches.
- Nothing is cached whose staleness is a correctness bug (balances, permissions, stock at checkout).
  An origin error is never cached.

**Web pages**
- Images declare width and height, use modern formats and responsive sizes; the main image is
  fetched with high priority and not lazy-loaded; images below the fold are lazy-loaded.
- Routes and heavy, rarely used features are split and loaded on demand.
- Long tasks are broken up so input can run between them; non-urgent work leaves event handlers.
- Two or three font families at most, in WOFF2, preloaded when they paint the main content.

**Command-line tools, services and batch jobs**
- Start-up does no network call and no heavy import before it needs to.
- Large inputs are streamed or chunked; memory does not grow with the input.
- Work goes out in bulk calls, not one call per record.

## Severity

| Level | Meaning | Examples |
|---|---|---|
| **Critical** | Measured to break a stated budget, or a pattern that fails at the product's stated scale. Blocks the merge. | A measured p95 three times the target; a batch that loads the whole input into memory |
| **Required** | Likely to break a budget as data grows, or a guard that is missing. Fixed before merge. | A per-row query in a new list; a list endpoint with no paging; a cache key missing the tenant |
| **Optional** | A gap with contained or unproven impact. | Fonts not subset; a cache with no hit-rate metric |
| **Nit** | Tidiness in performance code with no effect. | A comment naming the wrong budget |

A finding with no measurement behind it is never above Required. Each finding names the file and
line, the evidence (or "potential impact"), and a specific fix that fits the project's own stack.
The reviewer names the stack before recommending a pattern from it.

## Excuses that do not hold

| Excuse | Answer |
|---|---|
| "It is fast on my machine." | Measure on the hardware, network and data size people use. |
| "This change is obviously faster." | Then measuring it is cheap. Unmeasured wins are how neutral complexity lands. |
| "Add an index." | Read the query plan first; every index costs every write. |
| "Raise the pool size." | A bigger pool moves the queue; find what holds the connections. |
| "It did not help, but it does not hurt." | A neutral change is a revert. |

## Related

- `standards/rules/quality-floor.md` — where a project writes its budgets.
- `knowledge/review/observability.md` — the metrics that guard a budget once it ships.
