# Vocabulary of the search

The search (`search.py`) matches words, so it has to be told which words engineers use for the same thing. This file tells it. Change it here: no code changes
with it, and the index is made again by itself at the next search.

How to add to it:

- **Words that mean the same**: one line for one thing, its names with commas between them. Only words that can stand for each other. Leave out a word that also has
  another common meaning.
- **Words that belong together**: a subject, a colon and the words that belong to it. They count much less than words that mean the same.
- **Technologies, Regions, Industries**: an entry lies inside the one above it that stands further to the left. Other names stand in brackets. A rule for the European Union holds for a
  project in France, and a page about Spring Boot is for a project in Java. Under Technologies the outermost names are the sides of a product: a choice for one side rules out another
  one for that side and says nothing about the other sides. What stands under "Any side" rules out nothing. Do not add a name that is also an ordinary word, such as "go" or "health": the search looks for these names in what a request says about its project.

Where it comes from: on 2026-12-14 a model wrote the first two lists from the titles, headings and most telling words of the pages of Phoenix context. It saw no request of any test. The three
trees were written by hand from general knowledge. Do not add a word because one test request misses its page: add it because engineers use it.

## Words that mean the same

- accessibility, a11y, wcag, screen reader
- sign in, log in, login, logon, sign-in
- sign up, signup, registration, create account
- authentication, authn, identity verification
- authorization, authorisation, authz, access control, permissions
- sso, single sign-on
- mfa, 2fa, two-factor, multi-factor authentication
- password, passcode, passphrase
- postgres, postgresql
- database, datastore, db
- kubernetes, k8s, gke
- gcp, google cloud
- aws, amazon web services
- vm, virtual machine
- ci, continuous integration
- pull request, merge request, pr
- repository, repo, codebase
- bug, defect
- debugging, troubleshooting, fault finding
- rollback, roll back, undo release
- deployment, deploy, rollout
- production, prod, live environment
- uat, user acceptance testing
- canary release, canary, cohort rollout
- feature flag, feature toggle, kill switch
- llm, large language model, language model
- prompt injection, jailbreak
- guardrails, safety rails
- eval, evals, evaluation suite
- sub-agent, subagent, child agent
- human in the loop, hitl, human approval
- fan-out, parallel agents, parallel execution
- adr, decision record, architecture decision record
- idsd, intent-driven development
- acceptance criteria, success criteria
- tdd, test first, test-driven development
- unit test, unit tests
- end-to-end test, e2e, end-to-end testing
- test double, mock, stub, fake
- linter, linting, lint
- refactoring, simplification, code cleanup
- observability, o11y
- telemetry, instrumentation
- on-call, pager duty
- latency, response time
- p95, 95th percentile
- p99, 99th percentile
- rate limiting, throttling, rate limit
- caching, cache
- idempotency, idempotent, duplicate-safe
- seo, search engine optimisation, search engine optimization
- aeo, answer engine optimisation
- geo, generative engine optimisation
- cms, content management system
- pim, product information management
- cdp, customer data platform
- personalization, personalisation
- ecommerce, e-commerce, online store, online shop
- sms, text message
- real-time, realtime
- co-editing, collaborative editing, simultaneous editing
- drag-and-drop, drag and drop
- pci, pci-dss, pci dss
- psp, payment provider, payment gateway
- ssr, server-side rendering
- ssg, static site generation
- frontend, front-end, client-side
- backend, back-end, server-side
- navigation, nav
- dark mode, dark theme

## Words that belong together

- sign-in: password, session, one-time password, mfa, sso, login, account recovery
- tokens and claims: jwt, signature, issuer, expiry, revocation, signing key, claims
- access control: roles, permissions, ownership, allowlist, least privilege, profile
- security: threat model, attacker, secrets, cors, csrf, encryption, exploit, audit trail
- secrets and network: secret manager, service account, firewall, ssh, https, private network
- privacy: personal data, consent, sanitized data, data retention, audit
- agents: agent loop, tool calling, orchestration, autonomy, guardrails, grounding, harness
- agent orchestration: supervisor, worker agent, pipeline, dispatcher, multi-agent, handoff
- judging: judge, score, verdict, criteria, retry, convergence
- agent testing: evals, fake model, scripted answers, test cases, promotion gate, transcripts
- models: frontier model, small model, model routing, bedrock, vertex ai, tokens, inference
- context: prompt, knowledge, instructions, long-term memory, short-term memory, standards, context window
- human approval: sign-off, escalation, yes, question, checkpoint, irreversible action
- proof: evidence, verification, trace, recorded result, fingerprint, citation
- intent: expectation, feature page, scenario, assumption, builder, hidden eval
- testing: test suite, assertion, regression, coverage, vitest, testcontainers, fixture
- code review: finding, severity, blocker, diff, approval, checklist, pull request
- quality gates: quality floor, threshold, ratchet, sonarqube, snyk, gitleaks, exception
- git workflow: commit, branch, hotfix, merge, release, commit message
- planning work: task, increment, sizing, plan file, checkpoint, split
- debugging: reproduce, root cause, logs, stack trace, error, symptom
- delivery measurement: dora, deployment frequency, change failure, one-shot, cognition, speed
- deployment: release, staging, promotion, backup, migration, cutover, environments
- cloud hosting: cloud run, cloud sql, bucket, cdn, container, docker, vercel
- architecture: modular monolith, microservices, module boundaries, service mesh, bounded context, event bus
- interfaces: api contract, error format, validation, versioning, idempotency key, schema
- observability: logs, metrics, alert, spans, correlation id, tracing
- performance: budget, slow, memory, query, index, page speed, start-up
- web apps: react, next.js, astro, tailwind, zustand, hydration, server components
- backend stacks: node.js, typescript, spring boot, kotlin, express, nestjs, orm
- ui design: design tokens, components, palette, typography, theme, primitive, card
- responsive layout: mobile-first, breakpoints, grid, desktop, sidebar, drawer
- forms and states: inline validation, autosave, spinner, toast, skeleton, empty state, confirmation
- accessibility: keyboard, focus, aria, alt text, contrast, semantic html
- analytics: funnel, events, goals, retention, attribution, drop-off, conversion
- content: authoring, publishing, translation, templates, editors, assets
- commerce: catalog, cart, checkout, orders, sku, storefront, merchandising
- payments: refund, chargeback, fraud, card, wallet, tokenisation
- marketing: campaign, landing page, reach, seo, acquisition, search visibility
- notifications: push, email, in-app, nudge, channel, preferences, frequency
- collaboration: presence, comments, mentions, sharing, activity feed, crdt
- personalization: segmentation, targeting, audience, recommendations, decisioning, visitor

## Technologies

- Back end
  - Java (jvm, java-kotlin-spring)
    - Spring Boot (spring framework)
    - Quarkus
    - Micronaut
  - Kotlin (java-kotlin-spring)
    - Ktor
  - .NET (dotnet, c#, csharp)
    - ASP.NET
  - Python
    - Django
    - FastAPI
    - Flask
  - Node.js (nodejs, node-typescript, ssr-node)
    - Express.js
    - Fastify
    - NestJS
  - Golang (go language)
  - Ruby
    - Rails (ruby on rails)
  - PHP
    - Laravel
    - Symfony
  - Rust language
  - Scala
- Front end
  - React (reactjs)
    - Next.js (nextjs)
    - Remix framework
  - Angular
  - Vue (vuejs)
    - Nuxt
  - Svelte
    - SvelteKit
  - Astro
- Mobile
  - iOS (swiftui)
  - Android (jetpack compose)
  - Flutter
  - React Native
- Cloud
  - Google Cloud (gcp, google cloud platform)
    - Cloud Run
    - Cloud SQL
    - Vertex AI (vertex)
  - AWS (amazon web services)
    - Bedrock
  - Azure (microsoft azure)
- Any side
  - JavaScript
    - TypeScript

## Regions

- Europe
  - European Union (eu)
    - Austria (vienna)
    - Belgium (brussels)
    - Denmark (copenhagen)
    - Finland (helsinki)
    - France (french, paris, lyon)
    - Germany (german, berlin, munich, frankfurt)
    - Greece (athens)
    - Ireland (dublin)
    - Italy (italian, rome, milan)
    - Netherlands (dutch, amsterdam)
    - Poland (warsaw)
    - Portugal (lisbon)
    - Romania (bucharest)
    - Spain (spanish, madrid, barcelona)
    - Sweden (stockholm)
  - Norway (oslo)
  - Switzerland (swiss, zurich, geneva)
  - United Kingdom (uk, britain, england, scotland, wales, london)
- Middle East
  - Gulf states (gcc, gulf cooperation council)
    - Bahrain (manama)
    - Kuwait
    - Oman (muscat)
    - Qatar (doha)
    - Saudi Arabia (ksa, riyadh, jeddah)
    - United Arab Emirates (uae, dubai, abu dhabi, sharjah)
  - Israel (tel aviv)
  - Turkey (istanbul, ankara)
- Asia
  - China (beijing, shanghai)
  - Hong Kong
  - India (indian, delhi, mumbai, bangalore, bengaluru)
  - Indonesia (jakarta)
  - Japan (japanese, tokyo)
  - Malaysia (kuala lumpur)
  - Philippines (manila)
  - Singapore
  - South Korea (seoul)
  - Thailand (bangkok)
  - Vietnam (hanoi)
- North America
  - Canada (canadian, toronto, montreal)
  - Mexico (mexico city)
  - United States (usa, new york, california, texas)
- South America
  - Argentina (buenos aires)
  - Brazil (sao paulo, rio de janeiro)
  - Chile (santiago)
  - Colombia (bogota)
- Africa
  - Egypt (cairo)
  - Kenya (nairobi)
  - Morocco (casablanca)
  - Nigeria (lagos)
  - South Africa (johannesburg, cape town)
- Oceania
  - Australia (sydney, melbourne)
  - New Zealand (auckland)

## Industries

- Financial services (finance industry)
  - Banking (bank, banks, lender)
  - Insurance (insurer)
  - Investment (asset management, brokerage)
- Health care (healthcare, health industry)
  - Hospitals (hospital, clinic, clinics)
  - Pharma (pharmaceutical, pharmacy)
  - Medical devices
- Public sector (government, municipality)
- Education sector (school, university)
- Retail
  - Online retail (ecommerce, online shop, online store)
- Travel industry (airline, hotel, tourism)
- Logistics (freight, parcel service)
- Manufacturing
  - Automotive (car maker)
- Energy sector (power grid)
- Telecom (telecommunications, mobile operator)
- Media industry (publishing house, broadcaster)
- Real estate (property management)
