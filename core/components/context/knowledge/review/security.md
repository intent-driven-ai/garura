Adapted from addyosmani/agent-skills@57d90c8 skills/security-and-hardening/SKILL.md, references/security-checklist.md, agents/security-auditor.md (MIT)

# Reviewing for security

## When this applies

Use this shelf when a change accepts input from outside the code (a request, a form, a file, a
webhook, a third-party API, another process, or a model's output), signs people in or checks what
they may do, stores or sends personal or secret data, adds a dependency, or calls a language model.
`validate-work` runs the security lens with it, and `review-work` reads it when its reviewers find a
change of this kind. The security reviewer is a fresh-context agent: it receives the diff, the
running code and this shelf, and **never receives** the author's reasoning, the fix notes or the
other reviewers' findings.

## Start from the threat model, not the checklist

A control added without a threat model is a guess. Before listing findings, the reviewer spends a
few minutes thinking like an attacker:

1. **Map the trust boundaries.** Name every place untrusted data enters: requests, form fields,
   uploads, webhooks, queues, third-party responses, model output, and local values another process
   wrote (its command line, its environment, a file name on a shared folder, a path in a job). Trust
   follows who wrote a value, not which channel carried it.
2. **Name the assets.** Credentials, personal data, payment data, admin actions, money movement.
3. **Ask the six questions at each boundary.**

| Threat | Question | Usual control |
|---|---|---|
| Spoofing | Can someone pass as another user or service? | Authentication, signature checks |
| Tampering | Can data change in transit or at rest? | Integrity checks, parameterised queries, HTTPS |
| Repudiation | Can someone deny an action later? | An audit log of security events |
| Disclosure | Can data leak? | Encryption, field allowlists, generic errors |
| Denial of service | Can it be overwhelmed? | Rate limits, size caps, timeouts |
| Elevation | Can a user gain rights they should not have? | Authorisation on every request, least privilege |

4. **Write the abuse case beside the use case.** For each feature, ask how it could be misused; that
   misuse is the first test to ask for.

A reviewer who cannot name the trust boundaries of a change says so as a Required finding: the
design is not ready to secure.

## The checklist

**Input and output**
- Every external input is checked at the boundary against an allowlist schema (shape, lengths,
  ranges, formats); code past the boundary uses only the parsed value.
- Every query is parameterised. No SQL, NoSQL or shell command is built from input strings.
- Output goes through the framework's escaping. Raw HTML passes an allowlist sanitiser first.
- Uploads have an allowed type list, a size cap and, where it matters, a content check. The file
  extension proves nothing.
- Redirects go only to allowed destinations. A server-side fetch of a URL a user can influence
  allows only listed schemes and hosts, rejects private and reserved addresses after resolving every
  DNS record, and does not follow redirects.
- A delete, move or overwrite whose target comes from data resolves symlinks first, then checks
  that the target sits under an allowed root, at least one level below it, with ownership evidence
  read before the call. On refusal it logs and stops; it never falls back to a wider path.

**Authentication and authorisation**
- Passwords are hashed with bcrypt (12 rounds or more), scrypt or argon2.
- Session cookies are `httpOnly`, `secure` and `sameSite` lax or strict, with a bounded lifetime.
  Session tokens never sit in storage that page scripts can read.
- Every protected endpoint checks who the caller is **and** that the caller may touch this
  resource. A missing ownership check (one user reads another's record) is Critical.
- Sign-in has a strict rate limit (about 10 tries in 15 minutes). With more than one instance, the
  limiter uses a shared store.
- Reset tokens expire within an hour and work once. Tokens are checked for signature, expiry and
  issuer.

**Data and secrets**
- Secrets come from the environment. No secret is in the code or in git history; a secret that
  reached a remote is rotated first, then purged.
- Responses and logs leave out sensitive fields (password hashes, reset tokens, full card numbers).
- Error bodies are generic; detail goes to server logs only. No stack trace reaches a user.
- Security headers are set (a CSP that starts from `default-src 'self'`, HSTS, `nosniff`, frame
  denial). CORS lists explicit origins and never uses `*` with credentials.
- Personal data is classified when its field is added, collected only for a stated purpose, kept
  only as long as a stated limit, and removable everywhere it is copied (backups, caches, indexes,
  analytics). Sharing it with an outside vendor needs consent and a processing agreement.

**Dependencies**
- One lockfile per installation root is committed, and the build never rewrites it.
- The package manager's own audit runs against that lockfile before release. Critical and high
  findings are triaged by whether the code can reach them; a deferral has a reason and a review
  date. Forced fixes are never applied automatically.
- Install scripts of dependencies are blocked until someone reads and approves them.
- A new dependency is checked for its owner, upkeep, release age, provenance and a look-alike name.
  An audit only knows published advisories; it does not catch a new malicious package.

**Language-model features**
- Model output is untrusted input: it never reaches `eval`, a query, a shell, the page's HTML or a
  file path without validation and encoding.
- The system prompt is not a security boundary; permissions are enforced in code.
- Secrets, other tenants' data and the full system prompt stay out of the context window.
- Tools the model can call have narrow permissions, and a destructive action needs a confirmation.
- Tokens, request rate and recursion depth have caps. Retrieval data is split by tenant.

## Severity

| Level | Meaning | Examples |
|---|---|---|
| **Critical** | Exploitable from outside; leads to a breach or full compromise. Blocks the merge. | Injection, a missing ownership check, a committed secret, model output run as code |
| **Required** | Exploitable under some conditions, or a missing control the boundary needs. Fixed before merge. | No rate limit on sign-in, a wildcard CORS origin with credentials, a stack trace in a response |
| **Optional** | Defence in depth with limited impact today. | A missing `Permissions-Policy` header, account lockout notices |
| **Nit** | Wording or tidiness in security code with no risk. | An unclear name on a validator |

Each Critical or Required finding names the file and line, what an attacker could do, how to show
it (a request or input that triggers it), and the specific fix. The reviewer never proposes turning
a control off as a fix, and says what the change does well as well as what it gets wrong.

## Excuses that do not hold

| Excuse | Answer |
|---|---|
| "It is an internal tool." | Internal tools are a common way in. |
| "We will add security later." | Retrofitting costs far more than building it in now. |
| "The framework handles it." | A framework gives tools; the code must still use them correctly. |
| "The audit passed." | An audit knows only published advisories. |
| "It is only model text." | That text can be a query, a script tag or a shell command. |
| "We might need the data later." | Data not held cannot leak. A possible use is not a purpose. |

## Related

- `knowledge/review/code.md` — the general code review this lens adds to.
- `knowledge/review/observability.md` — what to log about security events, and what never to log.
