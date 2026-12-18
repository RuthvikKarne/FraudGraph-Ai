# Engineering standards

Use a modular monolith and explicit domain interfaces before services. API, ML and generation layers must not import UI code. Dataset adapters own schema semantics. Model serving consumes versioned artifacts; training does not mutate serving objects.

Python interfaces use type hints and validated Pydantic boundary models. TypeScript uses strict mode and runtime Zod validation at external boundaries. OpenAPI becomes the source for client contracts; do not maintain divergent handwritten duplicates. SQL changes require Alembic migrations with tested upgrades and rollback/recovery notes.

Configuration comes from environment variables and validated settings. Commit only a redacted example. No tokens, raw financial records or restricted datasets in source control. Fail closed for missing authorization; use parameterized queries. Logs redact sensitive fields and include correlation IDs.

All timestamps are UTC with source granularity retained. Financial amounts use decimal plus currency, never binary float for accounting. IDs are stable and dataset-qualified. Data, model, prompt and evidence versions are immutable references. Idempotency covers ingestion, background jobs and feedback submission.

Add tests with each feature: unit behavior, boundary validation, integration and temporal leakage checks. Explicitly test unknown labels, unavailable providers, duplicate events, authorization denials, insufficient evidence, budget exhaustion, candidate rejection and crash recovery. Use pytest, Vitest and Playwright when their components arrive. CI will run lint/type/tests for changed components; phase reports must record real commands and outcomes.

Keep benchmark data and large generated artifacts external with hashes/manifests. Reproducible seeds do not guarantee bitwise GPU determinism; document nondeterministic operations and tolerances. Runtime and quality measurements require hardware/config metadata.

Record ADRs for material choices and alternatives. PRs describe concrete behavior, validation and limitations. Maintain phase gates, requirements traceability and known risks. Dependency versions are locked only after resolution and smoke tests on supported runtimes. Audit source license and transitive notices before distribution; no automated upstream script execution.

Accessibility and error handling are feature acceptance criteria. UI risk labels must be understandable without color. Reports remain drafts until human review. The basic demo must remain useful without an LLM or heavyweight external services.
