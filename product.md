# AI PR Reviewer — Product Brief (Prototype)

## Problem
Developers spend significant time on PR reviews. Skeptics lose trust when bots post noisy or subjective feedback. We need a reviewer that saves time, stays precise, and never blocks CI.

## Goals (v1 prototype)
- Reduce reviewer effort by focusing on high-signal findings and concise outputs.
- Produce three artifacts per PR: summary, inline comments, and a full report.
- Keep architecture simple: a single reviewer agent with deterministic tools and caps.
- Start conservative (shadow mode, high confidence) to build trust.

## Non-goals (v1)
- Autonomous merges or long-lived multi-agent memory.
- Repository-wide refactors or multi-file bulk patches.
- Complex infra; vendor lock-in.

## Users & Workflow
- When a PR is opened or updated on Bitbucket, the system enqueues a job, collects context (diff and static analysis findings), calls the reviewer agent (later), and publishes outputs.
- Modes: shadow (comment only), advisory (approve/request changes flags), autonomy (later, guarded).

## Scope (initial)
- SCM: Bitbucket.
- Codebase languages: Symfony (PHP), JavaScript (jQuery), MySQL.
- Static analyzers prioritized; LLM augments with explanations and patches for localized fixes.

## Outputs & Quality Targets
- Summary: key changes, top risks, quick wins (<= 7 bullets total).
- Inline comments: up to 10, anchored to files and lines, with optional small unified diffs for suggestions.
- Full report: structured sections (Security, Performance, Style or Consistency) with an appendix for tool versions.
- Precision target (prototype): >= 0.8 on inline comments once measured; begin with high-confidence filters.

## Guardrails
- Never block CI; soft-fail to static-only when dependencies fail.
- Confidence thresholds and caps enforced outside the LLM (arbiter).
- Early rollout excludes subjective style nits; focus on bugs, security, and obvious performance issues.

## Rollout
- Week 1-2: Shadow mode with high-confidence filter; publish value via summaries.
- Week 3-4: Advisory mode opt-in; tighten or relax thresholds based on feedback.
- Later: Optional autonomy with strict gates (size, coverage, protected paths).

## Data & Privacy
- Minimize stored context; short TTL for artifacts (configurable later).
- Optional redaction for secrets in diffs (future milestone).

## Metrics
- Time saved (qualitative at prototype stage), precision of inline comments (thumbs or up-down as proxy), latency, and token or cost tracking (later).

## Roadmap Snapshot
- M0: Contracts and scaffolding (in-memory queue, webhook skeleton, provider or tool stubs, tests). Golden set deferred, hooks in place.
- M1: Static pipeline end-to-end (webhook -> findings -> publisher stub).
- M2: Agent integration, provider abstraction, tool loop; introduce golden-set evaluation.
- M3: Arbiter and config; idempotent publishing.
- M4: Observability and rollout.

