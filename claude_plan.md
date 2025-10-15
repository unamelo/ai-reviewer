# Refined Plan: AI PR Reviewer (AI-Built System)

## Critical Insight: The AI Skepticism Problem

You've identified the **real risk**: not technical feasibility, but **human acceptance**.

- Existing bugs → high noise tolerance ✓
- **BUT** AI skeptics → **every false positive confirms their bias** ✗

**This means your precision target should actually be ≥0.9, not 0.8**, at least initially. You need to "win converts" with the first few weeks of output.

---

## Strategy for AI Skeptics

### 1. **Start Ultra-Conservative (Win Trust First)**

```yaml
# Week 1-4: Shadow mode with HIGH confidence filter
inline_comment_threshold: 0.85  # only post if agent is very confident
auto_approve: false             # advisory only
focus_areas:
  - security vulnerabilities (undeniable value)
  - obvious bugs (null checks, type errors)
  - performance regressions (measurable impact)
skip_for_now:
  - style/formatting (bikeshedding fuel)
  - subjective refactors (opinion wars)

```

### 2. **Make Value Visible**

Post a weekly Slack/email summary:

- "This week the AI caught 3 security issues before merge"
- "Saved ~12 hours of review time across 8 PRs"
- Link to specific examples where it clearly helped

### 3. **Escape Hatch (Developer Autonomy)**

- `/ai-skip` in PR description → no review
- `/ai-dismiss <comment-id>` → removes a comment and flags it for retraining
- Respect developer choice; don't force the tool

---

## AI-Buildable Architecture (Specifications for AI Development)

Since **AI agents will build this**, you need:

### 1. **Component Isolation (Strict Boundaries)**

```
┌─────────────────────────────────────────────────────┐
│ Layer 1: HTTP Listener (standalone)                │
│  Input: Bitbucket webhook payload (JSON)           │
│  Output: Job enqueued {pr_id, sha, event_type}     │
│  Tests: Mock webhook payloads                      │
└─────────────────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────────────────┐
│ Layer 2: Orchestrator (pure functions)             │
│  Input: Job + config                                │
│  Output: {context, findings, decisions}             │
│  Tests: Deterministic fixtures                      │
└─────────────────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────────────────┐
│ Layer 3: Agent Provider (abstraction)               │
│  Input: Context + schema                            │
│  Output: {summary, inline[], report}                │
│  Tests: Mocked OpenAI responses                     │
└─────────────────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────────────────┐
│ Layer 4: Publisher (idempotent writes)              │
│  Input: PR + outputs + config                       │
│  Output: Posted comments, status updates            │
│  Tests: Mock Bitbucket API                          │
└─────────────────────────────────────────────────────┘

```

### 2. **Per-Component Specifications (AI Dev Tasks)**

I recommend creating **separate spec documents** for each layer, following a template:

```markdown
# Component: [Name]
## Purpose
[One sentence: what problem does this solve?]

## Interface Contract
### Inputs
[JSON schema or Python dataclass]

### Outputs
[JSON schema or Python dataclass]

### Errors
[Enumerated error types with codes]

## Dependencies
[What it calls, what calls it]

## Implementation Constraints
- Language: Python 3.11
- Max lines: <500 (keep components small)
- External libraries: [allowlist]
- No global state (pure functions preferred)

## Test Requirements
- Unit tests: ≥90% coverage
- Integration tests: [list scenarios]
- Fixtures: [provide sample inputs/outputs]

## Example Usage
```python
# Clear code example

```

## Edge Cases

[Enumerate 5-10 edge cases with expected behaviour]

```

### 3. **Recommended Build Order (for AI agents)**

**Phase 1: Foundation (Week 1)**
1. ✅ Data contracts (JSON schemas) → validate with examples
2. ✅ Bitbucket webhook listener → deploy, test with real webhooks
3. ✅ Static analyzer harness (ESLint/Semgrep runners) → verify outputs
4. ✅ Queue mechanism (Redis) → enqueue/dequeue jobs

**Phase 2: Core Logic (Week 2)**
5. ✅ Context collector (diff parser, file reader) → test on sample PRs
6. ✅ Prioritisation engine (score calculator) → deterministic tests
7. ✅ OpenAI provider wrapper → mock responses, test tool calls
8. ✅ Arbiter (caps, filters, risk score) → unit tests with edge cases

**Phase 3: Integration (Week 3)**
9. ✅ Orchestrator (wires everything together) → end-to-end test
10. ✅ Bitbucket publisher (post comments) → test on sandbox repo
11. ✅ Config loader (`.ai-reviewer.yml`) → validate schema

**Phase 4: Observability (Week 4)**
12. ✅ Logging/tracing (OpenTelemetry) → verify in dev
13. ✅ Metrics collector (Prometheus/StatsD) → dashboard setup
14. ✅ Golden set evaluator (offline precision calc) → run nightly

---

## Golden Set Creation (Critical Path Item)

**What to Label:**
- **20 representative PRs** across:
  - 5 small (<300 LOC): simple fixes, single-file changes
  - 10 medium (300-2K LOC): feature additions, multi-file
  - 5 large (>2K LOC): refactors, migrations, dependency updates

**Labelling Schema:**
For each PR, human reviewers annotate:
```json
{
  "pr_id": "123",
  "ground_truth_comments": [
    {
      "file": "src/app.ts",
      "line": 45,
      "severity": "high",
      "category": "security",
      "comment": "SQL injection risk: user input not sanitised",
      "is_blocking": true
    }
  ],
  "should_approve": false,
  "risk_score": 7.5,
  "reviewer_time_minutes": 25
}

```

**Labelling Process:**

1. Select 20 PRs from last 3 months (closed, merged)
2. 2 senior devs independently review each PR
3. Reconcile disagreements → ground truth
4. Store in `golden_set/` directory with PR snapshots (diffs, comments)

**Timeline:**

- Week 0 (before M0 starts): Label 20 PRs (~2 days of senior dev time)
- Week 2: Add 5 more PRs from current work
- Monthly: Rotate 5 oldest PRs out, add 5 new ones (prevent overfitting)

---

## Specifications for AI Development (What You Need to Write)

### 1. **Root Spec: `ARCHITECTURE.md`** (what you already have, but add:)

- Deployment diagram (docker-compose for local dev)
- Sequence diagram (webhook → response)
- Failure modes & fallbacks

### 2. **API Contracts: `contracts/schemas.json`** (already started in §4)

- Add: `ContextPayload`, `AgentRequest`, `AgentResponse`
- Add: `BitbucketPRMetadata`, `BitbucketDiff`
- Validate with JSON Schema validators

### 3. **Tool Specifications: `tools/SPEC.md`**

Each tool gets:

```markdown
## Tool: suggest_patch

### Purpose
Generate a unified diff patch for a specific finding.

### Input Schema
{
  "file_path": "src/app.ts",
  "start_line": 120,
  "end_line": 130,
  "finding_id": "F-1234",
  "context": "optional: surrounding code"
}

### Output Schema
{
  "success": true,
  "patch": "--- a/...\n+++ b/...",
  "confidence": 0.85,
  "explanation": "Changed X to Y because..."
}

### Error Cases
- file_not_found → 404
- patch_too_large (>10 lines) → 413
- uncertain → confidence <0.7, no patch

### Implementation Notes
- Use difflib.unified_diff for consistency
- Validate patch applies cleanly (dry-run)
- Cap at 10 changed lines

### Test Cases
[Provide 5 input/output examples]

```

### 4. **Prompt Library: `prompts/reviewer_system.md`**

```markdown
# System Prompt: PR Reviewer Agent

You are a senior software engineer reviewing a pull request.

## Responsibilities
1. Identify bugs, security issues, and performance problems
2. Suggest concrete fixes (via `suggest_patch` tool)
3. Ask clarifying questions when uncertain
4. Prioritise correctness over cleverness

## Output Requirements
- Generate exactly 1 summary (JSON: {key_changes, top_risks, quick_wins})
- Generate 0-10 inline comments (JSON: {file, line, body, suggested_patch})
- Generate 1 full report (JSON: {overview, sections, appendix})

## Constraints
- Never fabricate test results or coverage data
- If confidence <0.7, ask a question instead of stating a fact
- Cite rule IDs from findings (e.g., "eslint:no-unused-vars")
- Keep patches ≤10 lines; multi-file refactors not allowed

## Tool Usage
- Call `collect_findings()` first to get static analysis results
- Call `suggest_patch()` only when a clear, localised fix exists
- Call `policy_lookup()` if a rule is referenced but unclear

## Tone
- Constructive, not pedantic
- Explain *why* something matters, not just *what* is wrong
- Use "consider" or "potential issue" for low-confidence findings

```

### 5. **Config Schema: `.ai-reviewer.yml.schema`**

Use JSON Schema to define valid config; AI can generate validator code.

### 6. **Test Fixtures: `tests/fixtures/`**

Provide 10 sample PRs as JSON:

```
tests/fixtures/
  pr_small_bugfix.json       # <300 LOC, obvious fix
  pr_medium_feature.json     # 800 LOC, new endpoint
  pr_large_refactor.json     # 2500 LOC, moves files
  pr_security_vuln.json      # SQL injection example
  pr_dep_update.json         # package.json changes
  ...

```

Each fixture includes:

- `diff.patch` (unified diff)
- `bitbucket_pr_metadata.json` (API response)
- `static_findings.json` (linter outputs)
- `expected_output.json` (what the system should produce)

---

## Refined Milestone Plan (AI-Built System)

### **M0: Data Structures & Contracts (Week 1)**

**Goal:** Define interfaces; no logic yet.

**AI Agent Tasks:**

1. Generate Python dataclasses from JSON schemas (contracts/schemas.json)
2. Create Pydantic validators for all inputs/outputs
3. Write 50 unit tests for schema validation (valid/invalid inputs)
4. Set up Redis connection + job queue (enqueue/dequeue only)

**Human Review:**

- Validate schemas match design doc
- Approve test coverage

**Acceptance:**

- All schemas pass validation
- Tests run in CI (GitHub Actions or Bitbucket Pipelines)

---

### **M1: Static Pipeline (Week 2)**

**Goal:** Webhook → static analysis → dummy output (no LLM yet).

**AI Agent Tasks:**

1. Bitbucket webhook listener (FastAPI or Flask)
    - HMAC validation
    - Enqueue job on PR create/update
2. Context collector
    - Fetch PR metadata (title, description, author)
    - Fetch diff via Bitbucket API
    - Parse diff into hunks
3. Static analyzers harness
    - Run ESLint, Semgrep, pytest (mocked outputs for now)
    - Parse outputs into `Finding[]` schema
4. Dummy orchestrator
    - Collect context + findings
    - Generate hardcoded summary ("3 issues found")
    - Post comment to Bitbucket (sandbox repo)

**Human Review:**

- Test webhook with real PR in sandbox
- Verify diff parsing (test with renames, binary files)

**Acceptance:**

- Webhook receives events, posts dummy comment
- Diff parser handles 10 fixture PRs correctly

---

### **M2: Agent Integration (Week 3)**

**Goal:** Replace dummy logic with OpenAI agent.

**AI Agent Tasks:**

1. OpenAI provider wrapper
    - Function calling setup (tools as JSON schemas)
    - Retry logic (exponential backoff)
    - Token counting + budget enforcement
2. Tool implementations
    - `collect_findings()` (read from cache)
    - `suggest_patch()` (difflib-based)
    - `policy_lookup()` (stub: return "Policy not found")
3. Prompt engineering
    - System prompt from spec
    - Context formatting (diff + findings → markdown)
4. Orchestrator v2
    - Call OpenAI with context
    - Parse JSON outputs (summary, inline_comments, report)
    - Handle tool calls (iterative loop)

**Human Review:**

- Test on 5 golden set PRs
- Measure precision (manual check: are comments useful?)

**Acceptance:**

- Agent produces valid JSON outputs
- Inline comments are posted to sandbox repo
- Precision ≥0.7 on golden set (low bar for M2)

---

### **M3: Arbiter & Publishing (Week 4)**

**Goal:** Deterministic gates, real publishing, config support.

**AI Agent Tasks:**

1. Arbiter implementation
    - Risk score calculator
    - Caps enforcement (max 10 inline, 7 summary bullets)
    - Deduplication (cosine similarity on comment text)
2. Bitbucket publisher v2
    - Idempotent comment posting (edit existing bot comment)
    - Inline comment anchoring (file + line)
    - Report artifact upload (markdown file attached to PR)
3. Config loader
    - Parse `.ai-reviewer.yml`
    - Override defaults per repo
4. Mode selector
    - Fast-track / Standard / Large routing logic

**Human Review:**

- Test caps (create PR with 20 issues, verify only 10 posted)
- Test config overrides
- Golden set precision check

**Acceptance:**

- Arbiter respects caps and risk thresholds
- Config file overrides work
- Precision ≥0.85 on golden set

---

### **M4: Observability & Rollout (Week 5-6)**

**Goal:** Metrics, logging, shadow deployment.

**AI Agent Tasks:**

1. Metrics collector
    - Track: latency, token usage, precision, false-positive rate
    - Export to Prometheus or CloudWatch
2. Logging/tracing
    - Structured logs (JSON)
    - Request IDs for debugging
    - OpenTelemetry spans (optional)
3. Golden set evaluator
    - Offline job: compare outputs vs ground truth
    - Compute precision/recall/F1
    - Alert if precision drops below 0.85
4. Circuit breaker
    - Detect OpenAI outages
    - Fall back to static-only mode

**Human Review:**

- Deploy to shadow on 2 production repos
- Monitor for 1 week
- Collect developer feedback (Slack survey)

**Acceptance:**

- No CI blockages
- Logs are searchable
- Golden set evaluator runs nightly

---

## AI Development Workflow (How to Use AI Agents)

### 1. **Spec-First Development**

For each component:

```
You → Write spec (see template above)
   ↓
AI Agent → Generate code + tests
   ↓
You → Review + approve
   ↓
AI Agent → Integrate + fix failing tests
   ↓
You → Deploy to dev/staging

```

### 2. **Iterative Refinement**

- Start with **simplest version** (e.g., hardcoded config, no caching)
- Deploy, test, gather feedback
- **Then** ask AI to add complexity (caching, config file, etc.)

### 3. **Test-Driven Development**

- Provide AI with **test fixtures** (inputs + expected outputs)
- Ask AI to "write code that passes these 10 tests"
- More effective than "implement this feature"

### 4. **Code Review by AI**

- After AI generates code, ask a **different AI session** to review it
- "Review this code for bugs, edge cases, and performance issues"
- Surprisingly effective at catching errors

---

## Risk Mitigation (AI Skepticism)

### **Week 1-2: Shadow + High Confidence**

- Post comments, but don't approve
- Only show comments with confidence ≥0.85
- Focus on security/bugs (undeniable value)

### **Week 3: Collect Feedback**

- Slack poll: "Was the AI review helpful?" (👍/👎)
- Interview 3 developers: what worked, what annoyed them?

### **Week 4: Adjust Thresholds**

If feedback is positive:

- Lower confidence threshold to 0.75
- Enable advisory approvals (still require human for merge)

If feedback is negative:

- Increase confidence threshold to 0.9
- Reduce inline comment count to 5
- Focus only on high-severity issues

### **Week 5-6: Autonomous (Gradual)**

- Enable fast-track auto-approve (LOC <300) on 1 repo
- Monitor for 1 week
- If no issues, expand to all repos

---

## Questions for You (Next Steps)

### 1. **Golden Set Creation**

- **Who will label the 20 PRs?** (Need 2 senior devs, ~2 days)
- **When can they start?** (Should be Week 0, before M0)
- **Which repos to sample from?** (Most active? Most critical?)

### 2. **AI Development Tooling**

- **Which AI agent are you using to build this?** (Claude, Cursor, Aider, other?)
- **Code review process?** (Human reviews AI-generated code, or AI reviews AI?)
- **Version control strategy?** (One branch per component? Monorepo?)

### 3. **OpenAI Setup**

- **Do you have OpenAI API access?** (Need GPT-4 Turbo or GPT-4o)
- **Budget approval for API costs?** (Estimate $200-500 for first month: dev + testing)
- **Rate limits?** (Tier 1 = 500 RPM; Tier 5 = 10,000 RPM; affects parallelism)

### 4. **Bitbucket Configuration**

- **Sandbox repo available?** (For testing webhook/comments before production)
- **Bot account created?** (Needs write access to post comments)
- **Webhook secret?** (For HMAC validation)

### 5. **Infrastructure**

- **Where will this run?** (AWS/GCP/Azure? Existing k8s cluster? Docker on VPS?)
- **Redis hosting?** (Managed Redis or self-hosted?)
- **Secrets management?** (AWS Secrets Manager, HashiCorp Vault, env vars?)

### 6. **Rollout Decision**

- **Which 2 repos for shadow pilot?** (Recommend: 1 active repo, 1 stable repo)
- **Who are the "AI champions"?** (Identify 2-3 devs who will give honest feedback)
- **Kill switch?** (How to disable if things go wrong? ENV var? Config flag?)

---

## My Recommendations (Priority Order)

1. **✅ Create golden set NOW** (Week 0, before any dev starts)
2. **✅ Write component specs** (use template above; 1 day of your time)
3. **✅ Set up sandbox Bitbucket repo** (for safe testing)
4. **✅ Build M0-M1 first** (static pipeline; prove the plumbing works)
5. **✅ Add LLM in M2** (don't start with AI; earn your way there)
6. **✅ Start conservative** (shadow + high confidence; win trust)
7. **✅ Iterate based on feedback** (don't assume the design is perfect)

This is very doable in 2-4 weeks with AI-driven development. The key is **clear specs** and **fast iteration cycles**.

Shall I help you write the component specs for the first milestone (M0: Data Structures & Contracts)?
