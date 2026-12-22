# Phase 11 evidence graph

The in-memory reference store records immutable evidence IDs/versions, content hashes, workspace and case scope, type, text and optional dataset step. It supports deterministic term retrieval and one/two-hop bounded traversal over an allowlist of relations. It checks scope before returning each node, so a relationship cannot reveal inaccessible neighbor text.

Run `python -m unittest tests.test_evidence -v`. This is a local reference only; Neo4j integration, document parsing, embeddings, persistence, user authorization, access revocation and production indexing are not implemented. The database must be treated as a projection; source of truth remains versioned files/transaction records. Do not put sensitive evidence into logs or synthetic examples and do not use this module as multi-user authentication.

Current term ranking is occurrence count, not semantic relevance. The content hash identifies exact UTF-8 text but does not authenticate its source. Dataset step filtering belongs to the graph schema; document availability timestamps need a richer contract before production retrieval.
