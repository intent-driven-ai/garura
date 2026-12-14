# Interface Contracts

## When this applies

Use this when `design-tech` turns a capability's Actions table into interfaces, when `build-work`
adds or changes anything another part calls, and when `review-work` checks such a change. An
interface is any boundary another piece of code depends on: an HTTP or GraphQL endpoint, a
command-line tool's flags and output, a module's public functions, a component's props, a message
on a queue, a file format another program reads.

## 1. Contract first

Write the interface before the code behind it. The contract is the spec; the code follows it. For
each action of a capability (`specify-product`'s Actions table), the contract states:

- the input, with its types and the limits the feature page sets (sizes, counts, allowed values);
- the output, kept apart from the input: it adds what the system makes, such as ids and times;
- each refusal, with its error code and the message from the feature page;
- whether a repeat call is safe (see section 6).

Commit the contract with the code that implements it: the types, the schema or the API document.

## 2. Hyrum's law: everything observable becomes the contract

With enough users, every behaviour someone can observe is depended on by somebody, whatever the
documentation promises: error message text, field order, timing, a quirk in sorting.

- Expose only what you mean to keep. If callers can see it, they will depend on it.
- Do not leak how it is built: no table names, stack traces or internal ids in responses.
- Plan how a behaviour would be removed while you design it.
- Contract tests do not prove a change is safe. A change to undocumented behaviour can still break
  a real caller.

Prefer one version of an interface that all callers use. Two live versions double the upkeep and
force callers into choosing between them.

## 3. One error format

Pick one error shape and use it on every endpoint or function of the interface. A caller cannot
plan for an interface where one call throws, another returns null and a third returns an error
object.

For HTTP, a common shape is a body of `{error: {code, message, details?}}` with one status mapping:

| Status | Meaning |
|--------|---------|
| 400 | The request is malformed |
| 401 | The caller has not proved who they are |
| 403 | The caller may see the thing, and may not do this action on it |
| 404 | The thing does not exist, or the caller may not know that it exists: the same answer, word for word, for both |
| 409 | A conflict: a duplicate, or a version that moved on |
| 422 | The request is well formed but breaks a rule |
| 500 | A fault on our side; never expose internal detail |

The `code` is for machines (`VALIDATION_ERROR`); the `message` is for people and comes from the
feature page's refusal text where it gives one.

## 4. Validate at the boundary

Check input where it enters the system, then let internal code trust the checked types.

Validate here:

- request handlers and form handlers (input from people);
- responses from outside services: always untrusted, check their shape and content before any
  logic, display or decision uses them;
- configuration and environment variables when they are loaded.

Do not validate again here:

- between internal functions that share checked types;
- in helpers that only checked code calls;
- on data just read back from your own store.

## 5. Add, do not change

Extend an interface without breaking its callers:

- add new fields as optional, with a default;
- never change a field's type, rename it or remove it while a caller uses it;
- never make an optional input required.

A change that must break callers is a migration: name it in an ADR, with how callers move and when
the old shape stops working.

## 6. Idempotency keys

A state-changing call that a client may retry (a payment, a booking, a message sent) either honours
an idempotency key or is documented as unsafe to retry. Taking the key is the contract and honouring it is the real work. A key that is taken and then handled carelessly does more harm than no key, since the client now thinks a retry is safe.

| Rule | Right | Wrong |
|------|-------|-------|
| Build the key from the intent, never from the attempt | one key the client creates once and sends again on every retry; `charge:v1:<order id>` | a fresh random id on each attempt; `<user>:<amount>` (two genuine charges of one amount merge into one); an id mixed with the current time |
| Claim the key in one atomic step | insert the key under a unique constraint, so the store picks the winner | read "not seen", act, then write: two retries can both act |
| Guard the payload | the same key sent with another body fails with `422 IDEMPOTENCY_KEY_REUSED` | answer a different request with the first response |
| Decide what an in-flight duplicate gets | reject with 409, wait a bounded time for the result, or return 202 with a status link | let the second call through because the first "seems stuck" |
| Treat a timeout as "unknown" | write down the intent before the outside call, so a crash leaves something to settle | take a timeout as a failure and retry |
| Keep keys long enough | retention outlives the longest path that can deliver the request again, including a dead-letter queue replayed days later | a 24-hour key behind a 7-day replay window |

The key comes from the client, or from the event that started the work, and never from the layer that retries. This needs a store that can enforce uniqueness in a single operation. No queue
delivers exactly once across a consumer crash: design for at-least-once delivery with idempotent
handling.

## 7. Predictable shapes

- Names follow one convention across the interface (for example plural nouns for HTTP resources,
  no verbs in paths; one case style for fields; `is`/`has`/`can` for yes-or-no fields).
- List calls are paginated from the start and say how (page and size, or a cursor).
- A partial update changes only the fields given.
- Each variant of a thing is explicit (a tagged union), so a caller handles every case.
- Ids of different things have different types where the language allows it, so one cannot be
  passed for another.

## Red flags in a review

- A call that returns different shapes depending on conditions.
- Two error formats in one interface.
- Validation scattered through internal code, or missing where outside data enters.
- A field's type changed or a field removed while callers use it.
- A list call with no pagination.
- A response from an outside service used without being checked.
- A key check written as a read followed by an insert.
- A key made from a random id or a time, regenerated on each attempt.

## Checklist

- [ ] Every action has typed input and output, committed with the code.
- [ ] Every refusal uses the one error format, with the feature page's message.
- [ ] Validation happens at the boundaries, and only there.
- [ ] New fields are optional; nothing a caller uses changed type or went away.
- [ ] Every state-changing call honours an idempotency key or says it is unsafe to retry.
- [ ] The in-flight duplicate response is a choice, written down.
- [ ] Key retention outlives the longest retry path.
