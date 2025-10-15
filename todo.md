# TODO: M0 - Contracts and Scaffolding (Golden set deferred)

Decisions
- SCM: Bitbucket
- Stack: Symfony (PHP), JavaScript (jQuery), MySQL
- Golden set: defer to M2; keep hooks to evaluate later
- Queue: start with in-memory; add Redis adapter later

M0 Scope (prototype/skeleton)
- Goal: end-to-end skeleton with contracts, in-memory queue, webhook intake, provider and tool stubs, and unit tests. No external network calls yet.

Tasks
- Contracts
  - [x] Create `contracts/schemas.json` with: `Finding`, `InlineComment`, `Summary`, `FullReport`
  - [x] Add example JSON for each in `tests/fixtures/contracts/*.json`
  - [x] Generate Pydantic models in `contracts/models.py` with validation
  - [x] Unit tests for validators in `tests/unit/test_contracts.py`

- Queue
  - [x] Define interface in `infra/queue/base.py` (e.g., `enqueue(job)`, `dequeue()`, `ack(id)`, `debounce(key, ttl)`)
  - [x] Implement `infra/queue/inmemory.py` (thread-safe, supports debounce)
  - [x] Unit tests in `tests/unit/test_queue_inmemory.py`

- Webhook (Bitbucket)
  - [x] `services/webhook_listener.py` (FastAPI) with `/bitbucket/webhook`
  - [x] HMAC validation using `BITBUCKET_WEBHOOK_SECRET`
  - [x] Debounce and enqueue `{pr_id, sha, repo, event_type, attempt}`
  - [x] Fixture: `tests/fixtures/webhooks/pullrequest_updated.json`
  - [x] Unit test ensures payload parses and job enqueued

- Provider Abstraction
  - [x] `agent/provider_base.py` defining `run_reviewer(context) -> {summary, inline_comments[], report}`
  - [x] Stubs: `agent/provider_openai.py`, `agent/provider_anthropic.py` (no network; return fixed dummy objects matching contracts)
  - [x] `prompts/reviewer_system.md` initial tenets and caps

- Tool Stubs (pure, deterministic)
  - [x] `agent/tools/collect_findings.py` (reads normalized `Finding[]` from orchestrator cache or fixture)
  - [x] `agent/tools/suggest_patch.py` (returns a minimal unified diff for a trivial change; guardlines and size cap)
  - [x] `agent/tools/policy_lookup.py` (returns "Policy not found" for now)
  - [x] `agent/tools/generate_inline_comment.py` (formats a comment from a `Finding`)

- Publisher Stub (no network)
  - [x] `services/publisher/bitbucket.py` with `post_summary`, `post_inline`, `attach_report` that log or introspect calls only

- Orchestrator Skeleton
  - [x] `services/orchestrator.py` wires: dequeue -> minimal context -> provider (stub) -> publisher (stub)
  - [x] Unit test invokes orchestrator on a fake job and asserts calls
  - [x] Optional loader wiring: findings injected into provider context (fixture-based)

- Tests/CI
  - [ ] Add `pytest` config and minimal runner
  - [x] Ensure unit tests run locally without network or Redis

Acceptance for M0
- [ ] Pydantic models validate example payloads from fixtures
- [ ] In-memory queue passes unit tests; debounce works
- [ ] Webhook endpoint unit test parses fixture and enqueues a job
- [ ] Provider and tool stubs import and return objects conforming to contracts
- [ ] Orchestrator skeleton processes a job end-to-end with stubs
 - [ ] Demo: script runs orchestrator once and prints published artifacts

Notes for M1/M2
- [ ] Persist per-run artifacts (context and outputs) to a temp store to enable later evaluator
- [ ] Add Redis adapter `infra/queue/redis.py` in M1 and a runtime switch
- [ ] Introduce golden-set evaluator and precision tracking in M2

Environment Vars (for later wiring)
- `BITBUCKET_WEBHOOK_SECRET` — HMAC validation secret
- `PROVIDER` — `openai` or `anthropic` (stubbed in M0)
- `AI_REVIEWER_MODE` — `shadow`, `advisory`, `autonomy` (planning only in M0)
