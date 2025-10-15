# AGENTS.md

This file guides AI agents and contributors working in this repository. It defines conventions, scope, and constraints to keep changes safe, small, and testable. Scope applies repo-wide.

## Tech & Constraints
- Language for service code: Python 3.11.
- Web framework: FastAPI (webhook), Pydantic (contracts), pytest (tests).
- Determinism: prefer pure functions; tools must be idempotent and deterministic.
- Unit tests must run offline (no network, no Redis required for M0).
- Keep components small (< 500 lines per module when practical).

## Repository Layout (conventions)
- `contracts/` — JSON Schemas and generated Pydantic models.
- `infra/queue/` — queue interfaces and adapters (in-memory first; Redis later).
- `services/webhook_listener.py` — Bitbucket webhook endpoint (skeleton in M0).
- `services/orchestrator.py` — de-queues, prepares context, calls provider, publishes.
- `services/publisher/` — SCM-specific publishers (Bitbucket first; stub in M0).
- `agent/` — provider abstraction and tool implementations (stubs in M0).
- `prompts/` — system prompts and templates (stub in M0).
- `tests/fixtures/` — sample payloads and contract examples.
- `tests/unit/` — unit tests for contracts, queue, webhook, orchestrator skeleton.
- `golden_set/` — deferred to M2 (do not add in M0 unless fixtures only).

## Coding Guidelines
- Type hints required; enable strict mypy later (optional in M0).
- No global state; pass config via function args or injected objects.
- Log in structured form (JSON) where feasible; print is acceptable in M0 stubs.
- Do not add external dependencies without necessity; prefer stdlib.
- Keep network calls abstracted behind providers and publishers.

## Bitbucket Integration (v1)
- Handle events: `pullrequest:created`, `pullrequest:updated` at minimum.
- Validate HMAC with `BITBUCKET_WEBHOOK_SECRET`.
- Debounce bursts per PR SHA (e.g., 30-60s) before enqueue.

## Provider Abstraction
- `AgentProvider` interface: `run_reviewer(context) -> {summary, inline_comments[], report}`.
- Implement `provider_openai.py` and `provider_anthropic.py` behind the same contract; M0 may return stubbed outputs.
- Select via `PROVIDER` env var.

## Tools (deterministic)
- `collect_findings` — returns normalized `Finding[]` (from cache or fixtures in M0).
- `suggest_patch` — returns minimal unified diff for localized fixes; cap size (<= 10 lines).
- `policy_lookup` — return short policy text or "Policy not found" in M0.
- `generate_inline_comment` — produce `InlineComment` from a `Finding`.

## Testing
- Use `pytest` with unit tests focused on the modules above.
- Start with fixtures; avoid real SCM or network.
- For the in-memory queue, test enqueue, dequeue, ack, and debounce behavior.

## Env Vars (planned)
- `BITBUCKET_WEBHOOK_SECRET` — HMAC secret.
- `PROVIDER` — `openai` or `anthropic` (stubbed in M0).
- `AI_REVIEWER_MODE` — `shadow`, `advisory`, `autonomy` (planning only in M0).

## Performance & Budgets (targets)
- Prototype latency goal: keep end-to-end under a few minutes on PRs < 1k LOC when agent is enabled (later milestones).
- Caps: inline <= 10, summary bullets <= 7; enforced by arbiter (M3).

## Milestone Policy
- M0: skeleton only; no external calls; focus on contracts, queue, webhook, provider stubs, and tests.
- M1: static pipeline; wire publisher stub; still offline.
- M2: integrate agent; introduce evaluation harness (golden set).
- M3: add arbiter and config; idempotent publishing.
- M4: observability and rollout.

