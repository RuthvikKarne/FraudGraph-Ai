# ADR 0004: Scoped sessions and evidence-first reports

Status: accepted design for implementation.

Decision: same-origin secure server sessions, CSRF/origin protection and per-resource role/scope checks. Evidence bundles are filtered before retrieval and resolved again at citation verification. LLM providers are optional and have no direct write/financial tools. Reports stay drafts until human review; citations are versioned and support is checked separately from existence.

Alternatives: browser-stored bearer tokens enlarge exposure; role-only filtering misses case boundaries; unrestricted text-to-query tools create injection risk; pretending an unavailable LLM succeeded corrupts product/research evidence.

Consequences: server session lifecycle and durable permission checks are required. Deletion/retention may invalidate report evidence. Export/review and verification failure states must be visible. Security controls described here still require implementation and tests.
