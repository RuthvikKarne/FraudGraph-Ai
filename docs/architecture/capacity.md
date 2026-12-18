# Capacity and scaling analysis

All figures are assumptions for planning. No load test, ML benchmark or memory profile has executed. Confirm physical RAM/disk before Phase 2 data imports. The observed GT 710 2 GB is not a supported-acceleration claim; start on CPU.

## Initial envelope

100,000 demo transactions, 200,000 edges, 10 concurrent users, 10 API reads/second, ingestion bursts of 1,000 rows, one training job and one investigation generation job at a time. Ordinary read target: p95 <500 ms and <1% errors over five minutes. Inference is asynchronous: provisional single-item CPU scoring target <2 seconds excluding queue delay, to be revised after profiling. LLM latency is separately reported and bounded by 60-second workflow deadline.

| Item | Calculation | Estimated base size |
| --- | --- | --- |
| Transactions | 100,000 x 1 KB serialized | 100 MB |
| Edges | 200,000 x 200 bytes | 40 MB |
| Five prediction versions | 500,000 x 400 bytes | 200 MB |
| Audit events | 1,000,000 x 500 bytes | 500 MB |
| 166 float32 feature values per demo-sized node set | 100,000 x 166 x 4 | 66.4 MB dense array only |
| 100,000 embeddings, dimension 384, float32 | 100,000 x 384 x 4 | 153.6 MB vectors only |

Using decimal MB, base operational rows total about 840 MB before feature/vectors. Budget 2–3x for relational indexes/overhead (~1.7–2.5 GB), plus raw sources, model checkpoints, graph projection and logs. Keep at least two complete backup generations on separate storage; do not count them as runtime free space. Embedding dimension is illustrative, not a chosen model. Full graph training also needs activations, gradients, optimizer state and framework overhead; array size alone is not a feasibility estimate.

Provisional local development envelope: 4 logical CPU threads, 8 GB available RAM, 10 GB free working space; not confirmed on this machine and not a minimum proven by tests. Full multi-service mode may need substantially more. Stop/scale fixtures down if measured peaks exceed 70% of available RAM. Training uses bounded neighbor sampling; do not run all experiment variants concurrently.

Queue stability requires arrival rate below measured service rate. If a worker takes 2 seconds per scoring job, it serves at most 0.5 jobs/second; 10 jobs/second would accumulate backlog. Therefore batch scoring and separately measured inference workers are needed for high ingestion volume. API read throughput does not imply model inference throughput. Report queue wait, execution and end-to-end latency separately.

## Evolution triggers

Scale query indexes/pagination first after profiling. Add worker processes only when measured CPU/memory headroom permits. Introduce a broker when database polling/queue contention becomes a measured bottleneck. Split inference from API when model loading/memory independently constrains API replicas; split training for accelerator isolation; split retrieval when its index growth or access boundaries require it. Each change needs a new ADR, load test and cost estimate. Kafka, microservices and multi-region failover are not baseline requirements.

Research cost records include CPU wall/process time, threads, peak RSS, updates/parameters and optional GPU metrics. Currency estimates require dated unit prices and explicit conversion; wall-clock time is not an energy estimate. Idle periods, validation and rejected candidate costs remain visible.
