# Phase 12 retrieval evaluation

The dependency-free retrieval module compares a normalized term-frequency cosine proxy, a weighted lexical/vector hybrid, and one-hop graph neighbors. It reports Precision@K, Recall@K, MRR and nDCG@K from caller-provided judged evidence IDs. Ties resolve by stable evidence ID.

Run `python -m unittest tests.test_retrieval -v`. The vector mode is explicitly a lexical proxy, not an embedding model. There is no persistent index, semantic encoder, graph database or adjudicated human question set. Test fixtures are unit examples, not retrieval-quality results. Do not claim GraphRAG gains from these tests. Real evaluation requires case-level train/test separation, human-reviewed relevant evidence, access filtering and equal retrieval budgets as defined in docs/research-specification.md.
