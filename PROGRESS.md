# Progress Log

This log tracks notable steps and milestones for the AI PR Reviewer prototype.

2025-10-15
- Added product.md, AGENTS.md, and todo.md to align goals and conventions.
- Implemented contracts (schemas + Pydantic models) and unit tests.
- Built in-memory queue with debounce and webhook skeleton (FastAPI) + tests.
- Added publisher stub, provider stubs, and orchestrator skeleton + tests.
- Implemented deterministic tool stubs (collect_findings, suggest_patch, policy_lookup, generate_inline_comment) + tests.
- Added findings normalizers for ESLint, PHPCS, Semgrep + fixtures and tests.
- Wired orchestrator to inject findings; added demo loader and demo script.
- Fixed demo script to support Pydantic v2 printing.

Next
- Extend demo to include inline comments generation from findings.
- Begin M1 static pipeline: run analyzers offline via cached outputs; publish a summary with counts.

