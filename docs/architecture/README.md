# Phase 1 system design

Status: design baseline for implementation, not a deployed architecture. The Phase 0 [proposal](proposal.md) is retained as historical context; this directory's detailed design and ADRs supersede its provisional choices.

| Deliverable | Design artifact |
| --- | --- |
| High/low-level architecture; C4 context/container; components | [System design](system-design.md) |
| Database ER and constraints | [Data model](data-model.md) |
| Dataset-specific financial graph | [Graph schema](graph-schema.md) |
| API contracts | [API behavior](api-contracts.md), [OpenAPI JSON](../../packages/contracts/openapi.json) |
| Sequences, lifecycle, data flow | [Workflows](workflows.md) |
| Threats, trust boundaries and access policy | [Threat model](threat-model.md) |
| Failure and restore procedures | [Recovery](recovery.md) |
| Throughput/storage/compute assumptions | [Capacity](capacity.md) |
| Decisions and alternatives | [ADR 0002](decisions/0002-runtime-and-storage.md), [ADR 0003](decisions/0003-temporal-and-promotion-contracts.md), [ADR 0004](decisions/0004-auth-and-evidence.md) |

All numeric limits are proposed initial settings, not measurements. Runtime migrations, queues, auth, inference and retrieval are not implemented. Contract checks verify design consistency only. Phase 2 starts dataset engineering after user instruction.
