# AI PR Reviewer – Proposal & Design (v2)

**Audience:** 4–5 internal devs • **Goal:** actionable, low-friction PR reviews that combine static analysis with an agent for explanations, suggestions, and structured outputs.

---

## 1) Objectives & Non‑Objectives

**Objectives**

- Reduce reviewer time per PR by 30–50% while improving signal-to-noise.
- Produce **three outputs** on every run: (1) PR summary, (2) inline comments, (3) full report.
- Keep the system **tool‑first**: static analyzers are primary; LLM augments.
- Minimize infra and vendor lock‑in; allow swapping OpenAI/Anthropic later.

**Non‑Objectives (v1)**

- Full multi‑agent orchestration with long‑lived memory.
- Autonomous code commits/merges.
- Repository‑wide refactors.

**Success Metrics**

- Mean review time ↓ 30% after 2 weeks.
- Inline comment precision ≥ 0.8 (human rater agrees it was useful/correct).
- False‑positive rate ≤ 10% (flagged by reviewers).
- P95 end‑to‑end latency ≤ 6 min for PRs < 1K changed LOC.

---

## 2) High‑Level Architecture

```
Developer → PR opened/updated
   ⤷ CI Hook → Job Queue (Redis/SQS)
       ⤷ Worker (Python) orchestrator
            1. Collect findings (linters, Semgrep, tests, coverage)
            2. Prepare context (diffs, file slices, blame, changelog)
            3. Call Reviewer Agent (OpenAI Responses or Claude Agent SDK)
                • Tools:
                   - collect_findings (read‑only; cached)
                   - suggest_patch(file, finding)
                   - generate_inline_comment(finding)
                   - policy_lookup(rule_id)
                • Returns: summary, inline[], report
            4. Arbiter (deterministic): cap counts, severity filter, dedupe
            5. Publishing: post inline comments; attach report artifact; post summary

```

**Why single agent + tools?**

- Lowest complexity for v1; still preserves separation of concerns via tool boundaries.
- Easy to graduate to multi‑agent later (agents‑as‑tools, or LangGraph/Agent Framework) without rewriting tool layer.

---

## 3) Component Design

### 3.1 Orchestrator (Worker)

- Language: Python 3.11
- Responsibilities: dequeue job, hydrate context, call agent, enforce budgets, publish outputs.
- Budgets: max files=100; max token/bandwidth per PR; per‑file timeouts.
- Failure modes: soft‑fail to “static only” if agent step times out; never block CI.

### 3.2 Reviewer Agent (pluggable)

- Option A: **OpenAI Responses API (+ Agents SDK later)**
- Option B: **Claude Agent SDK**
- Selection is env‑driven (`PROVIDER=openai|anthropic`).
- Input: compacted context (diff chunks + findings + repo metadata).
- Tool calls: JSON‑schema function calling for deterministic I/O.
- Output contract (see §4): `summary`, `inline_comments[]`, `report`.

### 3.3 Tools (called by the agent)

- `collect_findings(pr_ref) → Findings[]` (cached; read from orchestrator store)
- `suggest_patch(file_path, start_line, end_line, finding) → UnifiedDiffPatch`
- `generate_inline_comment(finding) → InlineComment`
- `policy_lookup(rule_id) → PolicyText`
- All tools are **pure functions** (idempotent, deterministic), implemented in Python.

### 3.4 Arbiter (deterministic, non‑LLM)

- Rank: Severity DESC, Confidence DESC, Novelty (dedupe near‑duplicates).
- Caps: Inline ≤ 10; Summary bullets ≤ 7; Report length ≤ N chars.
- Enforce project‑level ignores/allowlists.

### 3.5 Publishers

- SCM: GitHub/Bitbucket/GitLab adapter interface.
- Writes: summary (PR comment), inline comments (per‑file), report artifact (markdown/HTML).

---

## 4) Data Contracts (JSON Schemas)

### 4.1 Finding

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "Finding",
  "type": "object",
  "required": ["id", "rule_id", "severity", "file", "start", "end", "message"],
  "properties": {
    "id": {"type": "string"},
    "rule_id": {"type": "string"},
    "severity": {"type": "string", "enum": ["critical", "high", "medium", "low", "info"]},
    "confidence": {"type": "number", "minimum": 0, "maximum": 1},
    "file": {"type": "string"},
    "start": {"type": "integer"},
    "end": {"type": "integer"},
    "message": {"type": "string"},
    "evidence": {"type": "string"}
  }
}

```

### 4.2 InlineComment (agent tool output)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "InlineComment",
  "type": "object",
  "required": ["file", "line", "body"],
  "properties": {
    "file": {"type": "string"},
    "line": {"type": "integer"},
    "body": {"type": "string"},
    "suggested_patch": {"type": "string", "description": "unified diff"}
  }
}

```

### 4.3 UnifiedDiffPatch

```
--- a/<file>
+++ b/<file>
@@ -start,count +start,count @@
- old
+ new

```

### 4.4 Summary (agent output)

```json
{
  "key_changes": ["…"],
  "top_risks": [
    {"title": "…", "why_it_matters": "…", "severity": "high"}
  ],
  "quick_wins": ["…"],
  "meta": {"files": 17, "changed_loc": 842}
}

```

### 4.5 FullReport (agent output)

```json
{
  "overview": "…",
  "sections": [
    {"title": "Security", "items": ["…"]},
    {"title": "Performance", "items": ["…"]},
    {"title": "Style/Consistency", "items": ["…"]}
  ],
  "appendix": {"tool_versions": {"eslint": "x.y.z", "semgrep": "x.y.z"}}
}

```

---

## 5) Prompting Strategy

**System Prompt (Reviewer Agent)**

- Role: senior engineer reviewing the PR.
- Tenets: correctness > cleverness; prefer minimal patches; cite rules/policies; never fabricate test results; ask for tool calls when uncertain.
- Output: strictly conform to JSON contracts; do not exceed caps; avoid restating raw linter text—explain root cause and impact.

**Developer Message (inputs)**

- PR title/description, diff digest, commit messages, top‑N findings, file blame/context (last 20 lines around finding), project policies.

**Tool Use Guidance**

- Call `suggest_patch` when a concrete, localized fix is viable.
- Call `policy_lookup` if a rule/guideline is referenced.
- Defer if uncertainty > 0.4 and no test coverage info; output a question for human follow‑up.

---

## 6) Provider Abstraction

```
AgentProvider
  ├─ OpenAIResponsesProvider
  └─ ClaudeAgentSDKProvider

```

- Both implement `run_reviewer(context) → {summary, inline_comments[], report}`.
- Env‑switchable, identical contracts; retry/backoff performed in orchestrator.

---

## 7) Observability & Evaluation

- **Tracing:** request/response, tool calls, token/costs, latencies (OpenTelemetry + JSON logs).
- **Artifacts:** store agent outputs + context per PR for 7 days (S3/GCS).
- **Golden Set:** 20 historical PRs with human‑labeled comments; nightly regression.
- **Telemetry:** usefulness rating emoji in PR comment; capture via webhook.

**Quality Harness**

- Offline evaluator: compare inline comments vs. ground truth using embeddings for semantic match; compute precision/recall.

---

## 8) Deployment & CI/CD

- **Runtime:** single worker container (Docker) + Redis/SQS + small Postgres for cache/metrics.
- **Secrets:** provider API keys via vault/sealed secrets.
- **Scaling:** 1–3 replicas; jobs keyed by PR SHA.
- **CI Hook:** GitHub/Bitbucket/GitLab app delivering PR events.

---

## 9) Security & Privacy

- Scope SCM tokens to repo; read/write PR comments only.
- Optional: redact secrets from diffs (regex allowlist + entropy filter) before agent.
- Store minimal context; purge artifacts after TTL.

---

## 10) Costs & Budgets (initial)

- Token budget per PR: ≤ $0.20 for <1K LOC changes (frontier 2025 pricing estimate).
- Guardrails: max tool calls per finding=2; truncate context windows with rank‑by‑salience (files touched, severity, blame recency).

---

## 11) Roadmap & Milestones

**M0 (Week 1–2):** Skeleton

- Queue/worker, SCM webhooks, collectors for ESLint/Semgrep/pytest.
- Hardcoded report/summary without LLM.

**M1 (Week 3–4):** Single‑agent integration

- Provider abstraction, first prompts, tool contracts.
- Inline comments (≤5) + summary (≤5 bullets).

**M2 (Week 5–6):** Quality & guardrails

- Arbiter caps, dedupe, policy lookup; golden‑set harness.
- P95 < 6 min; precision ≥ 0.7.

**M3 (Week 7–8):** Polish & opt‑in features

- Patch suggestions; config file (`.ai-reviewer.yml`) for per‑repo rules.
- Optional: retrieve internal docs (RAG) for policy.

---

## 12) Migration Paths (if complexity grows)

- **Agents‑as‑tools:** split `SecurityAuditor` as a secondary agent callable by Reviewer.
- **LangGraph / Microsoft Agent Framework:** encode state machine with retries, human‑in‑the‑loop gates, and durable memory.
- **Computer‑use:** add browser/file tools for UI‑only artifacts if needed.

---

## 13) Acceptance Criteria (for v1 cut)

- End‑to‑end run produces summary, ≤10 inline comments, and a report file on every PR event.
- Zero crashes block CI; soft‑fail path verified.
- Golden‑set precision ≥ 0.8 on inline comments.
- Configurable caps per repo.

---

## 14) Open Questions

- Preferred SCM target (GitHub vs Bitbucket vs GitLab) for first integration?
- Programming languages in scope for analyzers (JS/TS, Python, PHP, …)?
- Do we allow the agent to propose multi‑file patches, or single‑hunk only in v1?
- Retention policy for artifacts (7/14/30 days?).

---

## 15) Appendix – Example Contracts

**Tool: suggest_patch – request**

```json
{"file_path":"src/app.ts","start_line":120,"end_line":130,"finding_id":"F-1234"}

```

**Tool: suggest_patch – response (unified diff)**

```
--- a/src/app.ts
+++ b/src/app.ts
@@ -124,7 +124,7 @@
- const timeout = config.timeout || 10000
+ const timeout = Number(config.timeout ?? 10000)

```

**InlineComment example**

```json
{"file":"src/app.ts","line":125,"body":"Use explicit number coercion to avoid string timeouts","suggested_patch":"<diff>"}

```

**Summary example**

```json
{
  "key_changes":["Refactor payment flow","Add retry logic"],
  "top_risks":[{"title":"Potential double‑charge on retry","why_it_matters":"idempotency unclear","severity":"high"}],
  "quick_wins":["Extract magic numbers in retry policy"],
  "meta":{"files":9,"changed_loc":312}
}

```

---

# Addendum A: Bitbucket Cloud Listener & Publisher (Autonomous Mode)

**Goal:** The agent listens to PR events and performs a full review automatically. End state: human reviewers are optional.

### A.1 Event Intake (Bitbucket Cloud)

- **Webhook events**: `pullrequest:created`, `pullrequest:updated`, `pullrequest:comment_created`, `pullrequest:comment_updated`, `pullrequest:fulfilled`.
- **Listener**: HTTP endpoint receives events → validates HMAC → enqueues job `{pr_id, repo, event_type, attempt}`.
- **De‑dupe**: collapse bursts (pushes) via a 30–60s debounce key per PR SHA.

### A.2 Autonomous Review Flow

1. **Collect context**: PR metadata, diff, diffstat, changes, target branch policy, recent failures (CI), codeowners.
2. **Static analysis**: ESLint/Semgrep/pytest/etc. cacheable outputs.
3. **Reviewer Agent**: generate `summary`, `inline_comments[]`, `report` using tool calls and caps.
4. **Publisher**:
    - Post/update a single **PR summary** comment (idempotent; edited in‑place).
    - Post **inline comments** anchored to lines; group by file.
    - Post **suggestion comments** for small patches (unified diff payload).
    - **Reply** to threads (triage, Q&A); mark resolved when fix lands.
5. **Gate decision (autonomy)**:
    - Compute **Risk Score** per PR (severity × confidence × coverage × blast radius).
    - If `Risk ≤ threshold` and CI green → **Approve** (optionally auto‑merge if branch protection allows).
    - If `Risk > threshold` → **Request changes** with top N blocking items.

### A.3 Modes & Rollout

- **Shadow Mode** (week 1–2): comment only, no approvals.
- **Advisory Mode** (week 3–4): can Approve/Request Changes behind a flag.
- **Autonomous Mode** (week 5+): default approver; humans optional.
- Toggle via repo config `.ai-reviewer.yml`.

### A.4 Safety & Guardrails (replace human reviewers responsibly)

- **Blockers that always require human** (configurable):
    - Secrets detected, auth/crypto code, migrations altering data, `package.json`/dependency changes, CI pipeline files, critical infra IaC.
- **Test/coverage gates**: If statements covered < target or CI is red → never auto‑approve.
- **Size gates**: PR > 2K changed LOC → advisory only.
- **Protected paths**: paths requiring codeowner approval; agent never overrides.
- **Confidence gates**: only auto‑apply suggestions when `confidence ≥ 0.8` and patch is ≤ 10 lines.
- **Audit**: every decision has a machine‑readable rationale attached to the PR.

### A.5 Approvals & Merging

- **Approve/Unapprove** via Bitbucket API; optional **Auto‑merge** after approvals using branch rules.
- **Fail‑safe**: if publishing fails or CI is flaky → revert to advisory and notify channel (Slack/email).

### A.6 Observability for Autonomy

- Decision log (risk inputs, scores, threshold used).
- Metrics: approvals issued, reversions, false‑positive/negative rates, average time to green.
- Drift alerts if precision on golden set drops below SLO.

### A.7 Acceptance Criteria (Autonomous)

- Zero critical regressions in golden‑set over 2 weeks.
- P95 latency ≤ 6 min for PRs <1K LOC.
- Inline comment precision ≥ 0.85; missed‑blocker rate = 0 on golden‑set blockers.
- ≥80% of low‑risk PRs auto‑approved without human edits.

### A.8 Minimal Bitbucket Client (pseudo‑code)

```python
class BBClient:
    def get_pr(self, repo, pr): ...
    def get_diff(self, repo, pr): ...
    def get_diffstat(self, repo, pr): ...
    def post_comment(self, repo, pr, body, inline=None, parent=None): ...
    def resolve_comment(self, repo, pr, comment_id, resolved=True): ...
    def approve(self, repo, pr): ...
    def request_changes(self, repo, pr, reason): ...
    def create_task(self, repo, pr, text, comment_id=None): ...

```

**Suggestion format (fallback)**: inline comment contains a unified diff fenced block; developers click *Apply suggestion* in UI when available, or patch manually.

---

# Addendum B: Human Replacement Targets & SLOs

**End Goal:** Human reviewers become optional on low‑risk PRs. Humans remain for high‑risk or protected areas.

**SLOs**

- Missed‑blocker rate on golden‑set: 0 over rolling 30 PRs.
- Overall precision (usefulness) ≥ 0.85.
- Auto‑approval coverage ≥ 70% of PRs under risk threshold for 4 consecutive weeks.

**De‑risk Plan**

- 2‑week shadow evaluation → 2‑week advisory with thresholds → flip to autonomous per repo.
- Weekly review of false positives/negatives; adjust thresholds and guardrails.

# Strategy (at a glance)

1. **Route by risk/size**: small/low-risk PRs auto-approve fast; large/messy PRs get tiered review (advisory first, targeted blocks).
2. **Slice the diff**: only feed the agent the *changed hunks + tight context*, never whole files.
3. **Prioritize**: rank files/hunks by severity signals (security, prod code, deps/migrations) and review those first.
4. **Budgeted passes**: do multiple cheap passes instead of one giant expensive run (static tools → targeted LLM checks → optional deep dive).
5. **Deterministic gates**: the arbiter enforces caps/thresholds and decides auto-approve vs request-changes.

---

# 1) PR routing modes (automatic)

Let the worker choose a mode per PR:

- **Fast-track (auto-approve)**
    
    Criteria (all true): LOC ≤ 300, no protected paths, CI green, no secrets, no dep changes, author reputation good (configurable).
    
    Action: Agent generates summary + 0–3 inline comments; if clean → approve.
    
- **Standard review (advisory or autonomous)**
    
    300 < LOC ≤ 2,000 or minor protected paths touched.
    
    Action: Full pipeline with caps (inline ≤ 10). Can auto-approve if Risk Score low.
    
- **Large PR mode (targeted + staged)**
    
    LOC > 2,000 or “blast radius” high (migrations, dep bumps, auth/crypto).
    
    Action:
    
    - Stage A: run **static tools + structural checks** only; post a scoped summary and **blocking checklist**.
    - Stage B (budget available): **targeted LLM passes** on the top K risky hunks/files.
    - Autonomy: advisory only unless all gates pass and risk is low.

---

# 2) Diff slicing & context compaction

For every finding/hunk:

- Include **±20–30 lines** of context, not the whole file.
- Provide **file header (imports, class signature)** and **callers/callees** if available.
- Collapse repeated boilerplate (e.g., snapshots, generated files).
- Never attach binary or large JSON blobs; reference them with hashes/paths.

---

# 3) Prioritization heuristics (rank first, review in order)

Compute a priority score per hunk/file:

```
priority = 3*severity_signal + 2*protected_path + 2*dep_change + 2*migration +
           1*coverage_drop + 1*hotspot(blame) + 1*high_churn + 1*perf_sensitive

```

- **severity_signal**: output from Semgrep/ESLint/linters (critical/high findings).
- **protected_path**: `auth/`, `payments/`, `infra/`, IaC, secrets, CI files.
- **dep_change**: lockfiles, `package.json`, `requirements.txt`, etc.
- **migration**: DB migrations/schema changes.
- **coverage_drop**: lines changed without corresponding tests.
- **hotspot**: files with frequent bugs/rollbacks (git blame signal).
- **perf_sensitive**: endpoints, critical paths.

Review top N first (e.g., **top 30% of the file/hunk score mass**), then stop if budget is exhausted.

---

# 4) Budgets & passes (keep costs/latency sane)

- **Budget units**: tokens, wall time, and “review slots” (max LLM calls).
- **Pass 1: Static** (always): linters, semgrep, tests/coverage, secret scan.
- **Pass 2: Targeted LLM**: only for top-ranked hunks; ≤ 1 call per hunk.
- **Pass 3: Deep dive (optional)**: only if remaining budget and still risky.

**Hard caps** (editable per repo):

- Max files reviewed by LLM: 30 (large mode) / 80 (standard) / ∞ (small).
- Max inline comments posted: 10 (standard/large), 3 (fast-track).
- Max patch suggestions per PR: 5; each ≤ 10 changed lines.

---

# 5) Deterministic arbiter (the final say)

- Computes **Risk Score**:
    
    ```
    Risk = w1*critical_findings + w2*dep/migration + w3*coverage_gap +
           w4*blast_radius + w5*LLM_uncertainty
    
    ```
    
- **Auto-approve** if Risk ≤ threshold **and** CI green **and** no “always human” rules triggered.
- Otherwise **request changes** with the top blocking items, or post advisory notes in large mode.

“Always human” triggers (examples):

- Secrets detected, crypto/auth code touched, DB migrations, CI pipeline edits, lockfile churn > 200 lines, binary changes.

---

# 6) Parallelism & caching

- **Sharded review**: process files in parallel workers by directory/language.
- **Memoize** tool outputs per file hash (re-use across PR updates).
- **Incremental**: on update events, re-review only changed hunks.

---

# 7) Example repo config (`.ai-reviewer.yml`)

```yaml
modes:
  fast_track:
    max_loc: 300
    allow_protected_paths: false
    max_inline: 3
    auto_approve: true
  standard:
    max_loc: 2000
    max_inline: 10
    auto_approve: true
  large:
    min_loc: 2001
    max_inline: 10
    auto_approve: false   # advisory by default

gates:
  require_human_paths:
    - "infra/**"
    - "migrations/**"
    - ".github/workflows/**"
    - "auth/**"
  max_patch_suggestion_lines: 10
  max_patch_suggestions: 5
  coverage_min_delta: -2      # % drop allowed

prioritization:
  weights:
    severity_signal: 3
    protected_path: 2
    dep_change: 2
    migration: 2
    coverage_drop: 1
    hotspot: 1
    high_churn: 1
    perf_sensitive: 1
  top_mass_percent: 30

budgets:
  standard:
    max_llm_calls: 120
    max_llm_files: 80
    time_limit_sec: 240
  large:
    max_llm_calls: 60
    max_llm_files: 30
    time_limit_sec: 300

publishing:
  cap_inline: 10
  cap_summary_bullets: 7
  report_max_chars: 15000

```

---

# 8) Prompts/tooling tweaks for big PRs

- **System prompt**: emphasize *triage first*. If tokens are tight, ask the agent to request more tool context for a specific hunk rather than hallucinate.
- **Tools**:
    - `get_hunk_context(file, start, end, window=30)`
    - `policy_lookup(rule_id)`
    - `suggest_patch(file, hunk_id)` (return unified diff, ≤10 lines)
- **Style**: For large PRs, prefer **questions** when uncertain (“Is X intentional? It may affect Y”), vs. long explanations.

---

# 9) Branch policy to speed simple PRs

- Enable **fast-track** on feature branches: if the agent approves and CI is green, auto-merge into the feature branch (not main).
- Require **human review** only when merging feature → main if the PR is flagged “risky” or touches protected paths.
- Result: small/safe changes move quickly; large/risky ones get the scrutiny.

---

# 10) Rollout plan tuned for big PR reality

- **Week 1–2**: Shadow mode on all PRs. Measure token/costs and precision, tune weights.
- **Week 3**: Enable fast-track auto-approve for LOC ≤ 300.
- **Week 4**: Enable autonomous approvals in **standard mode** if Risk ≤ threshold and CI green.
- **Large mode** stays advisory** until precision ≥ 0.85 on your golden set; then consider selective autonomy for non-protected paths.

---

If you want, I can drop this into your canvas as an “XL PR handling” section and add a starter `prioritize_hunks()` function plus the worker logic that selects the mode per PR.
