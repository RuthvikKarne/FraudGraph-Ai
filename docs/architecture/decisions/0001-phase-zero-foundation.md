# ADR 0001: Phased modular foundation

Status: proposed for implementation; Phase 0 planning convention accepted.

Context: empty repository, large research/application scope, limited confirmed hardware. The source prompt includes conflicting phase numbering between its overview roadmap and detailed sections.

Decision: use detailed Phase 0–22 as the canonical sequence. Start with a modular monolith, CPU-first optional infrastructure, separate benchmark/demo schemas and immutable experiment provenance. Stop after Phase 0 until instructed.

Alternatives: microservices impose premature deployment complexity; forcing an event TGN invents timestamp detail; building UI first risks fake metrics; installing all suggested packages enlarges the compatibility surface.

Consequences: later phases add modules only when needed. SQLite mode requires PostgreSQL parity tests. GPU/cloud experiments may be necessary later. Current documentation is not evidence of implemented product capabilities.
