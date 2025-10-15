# AI PR Reviewer (Prototype)

A minimal, event‑driven PR reviewer skeleton that produces a summary, a few inline comments (from static findings), and a simple report. It starts conservative and is designed to be swapped to real providers/publishers later.

## Quick Start (fastest)

Prereqs: Python 3.11+, optionally `uv` for zero‑install runs.

- Start API (webhook + demo endpoint):
  - `uv run --python 3.11 --with "fastapi>=0.110" --with "uvicorn>=0.29" --with "pydantic>=1.10,<3" uvicorn services.webhook_listener:APP --reload`
- Start worker (event loop):
  - `uv run --python 3.11 --with "pydantic>=1.10,<3" scripts/worker.py`
- Hit demo endpoint (shows JSON on screen):
  - `curl http://127.0.0.1:8000/demo/review`

You’ll get a summary, inline_count (>0), and report overview. This uses fixture findings only; no external calls.

## Post to a Bitbucket PR (sandbox)

1) Fill `.env` (copy from `.env.sample`) or export env vars:
- `BITBUCKET_WORKSPACE=your_workspace`
- `BITBUCKET_REPO_SLUG=your_repo`
- Auth (choose one):
  - `BITBUCKET_TOKEN=...` (Bearer)
  - or `BITBUCKET_USERNAME=...` and `BITBUCKET_APP_PASSWORD=...` (Basic)
- Optional: `PUBLISHER=api` (defaults: stub)

2) Post a stubbed review to PR `PR_ID` using fixtures:
- `export PR_ID=123`
- `uv run --python 3.11 --with "requests>=2.31" --with "pydantic>=1.10,<3" python scripts/post_stub_review.py`

This posts a summary, a few inline comments, and a report overview to the PR.

## Event‑Driven Flow (local)

- API: receives Bitbucket webhooks at `POST /bitbucket/webhook` (HMAC optional). It enqueues a job.
- Worker: `scripts/worker.py` dequeues and runs the orchestrator, which:
  - builds a minimal context,
  - uses fixture findings to generate inline comments if the provider returns none,
  - publishes via a stub or the Bitbucket API (env‑selectable).

Demo endpoint: `GET /demo/review` enqueues and processes a one‑off job and returns JSON.

## Install with pip (alternative)

- `python3 -m venv .venv && source .venv/bin/activate`
- `pip install "pydantic>=1.10,<3" fastapi uvicorn httpx requests pytest`
- Run the same commands without `uv run`.

## Repo Map (key parts)

- `contracts/` — Pydantic models + JSON schemas
- `services/webhook_listener.py` — FastAPI app (webhook + demo)
- `services/orchestrator.py` — queue → provider → publisher
- `services/publisher/bitbucket.py` — stub (in‑memory recorder)
- `services/publisher/bitbucket_api.py` — real Bitbucket API client (v1)
- `services/findings/` — normalizers + fixture loader
- `services/inline/generator.py` — ranks findings, generates inline comments
- `agent/` — provider stubs and tools
- `scripts/worker.py` — event loop; `scripts/post_stub_review.py` — one‑off publish

## Tips

- Webhooks from Bitbucket to local: use a tunnel (e.g., ngrok) and set `BITBUCKET_WEBHOOK_SECRET`; the worker will process arrivals.
- Keep `PUBLISHER=stub` while developing; switch to `api` for sandbox posting.
- Tests: `uv run --python 3.11 --with "pydantic>=1.10,<3" --with "fastapi>=0.110" --with "httpx>=0.24" --with "pytest" pytest -q` (all offline).

## Safety & Scope (v1 prototype)

- No CI blocking; offline unit tests only. No LLM calls yet (provider stubs).
- Inline comments are generated deterministically from fixture findings to keep signal high.

