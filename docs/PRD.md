# Product requirements: FraudGraph AI

Status: Phase 0 specification; no application functionality implemented.

Full title: FraudGraph AI: Resource-Aware Temporal Graph Learning and GraphRAG for Adaptive Financial Fraud Detection and Investigation.

## Purpose and success

Build an investigation application and reproducible research platform. The primary experiment asks whether selective no/partial/full updates preserve detection quality while reducing measured training cost under drift and delayed labels. The secondary experiment evaluates evidence-grounded investigation. Success requires an executable workflow and honest comparative results, including negative outcomes. Publication acceptance and production banking readiness are not deliverables.

## Users and permissions

| User | Need | Proposed access |
| --- | --- | --- |
| Fraud investigator | Triage alerts, inspect evidence, document conclusions | Assigned cases, notes, draft reports; submit review |
| Risk analyst | Examine risk distributions and drift | Authorized transactions, aggregate risk and model reports |
| Compliance analyst | Inspect evidence lineage and review history | Approved reports and audit records; no automatic regulatory filing |
| ML engineer | Train, compare, validate and deploy candidates | Model jobs and registry; promotion requires release controls |
| Administrator | Manage users, roles and integrations | Configuration and access administration; actions audited |
| Researcher | Repeat experiments and export results | Deidentified research data and experiment artifacts |

Deployment starts with one workspace. Every query and retrieval must still enforce authorization; future multi-tenancy requires a separate design review.

## Core journey

An operator imports validated transactions. A versioned model produces risk scores and explanations. A threshold creates a reviewable alert. An investigator opens a case, explores a time-bounded graph, reads traceable evidence and requests a draft report. The verifier flags unsupported claims. The human records a disposition and, separately, verified feedback. Labels enter learning only when available. Drift signals inform a budgeted adaptation decision; a candidate must pass validation before promotion. Every step preserves provenance.

## Scope and priorities

P0: reproducible data, baselines, graph and temporal prediction, delayed-feedback evaluation, adaptation, candidate validation, authenticated investigation, traceable evidence and feedback.

P1: richer explanations, knowledge graph, retrieval comparisons, provider-independent LLM workflow, full investigation UI, model and research views, observability and deployment.

Deferred: bank integrations, autonomous transaction blocking, regulatory submissions, Kafka, independent microservices, multi-region availability, online learning on real customer data.

The flagship workspace combines graph exploration, transaction timeline, risk/model details, cited assistant output and explicit human review. Navy/slate neutrals, restrained teal actions, amber warnings and red risk indicators must use text/icons as well as color. All pages need loading, empty, error and permission-denied states. Never display invented analytics.

## Product surfaces

Authentication; overview; transaction explorer; alert center; graph explorer; case workspace; assistant; drift monitor; adaptation center; model registry; research lab; reports; administration. Each surface will consume real API contracts and expose only implemented actions. WCAG 2.2 AA is a target requiring automated and manual checks, not a claim of current conformance.

## Constraints and assumptions

Elliptic is the primary benchmark; its nodes are Bitcoin transactions, not bank accounts. Synthetic account graphs serve the demonstration. Dataset permission and redistribution terms must be checked before ingestion. Label delays in the benchmark are simulated and must be described as such. No paid LLM is required for the basic application; an unavailable provider returns an explicit unavailable state, with deterministic evidence views still usable.

The local machine is provisionally CPU-only for this project; GPU compatibility and memory feasibility are unverified. The 16-week schedule is a planning estimate, with research claims conditional on executed experiments. Scope may need reduction if resource limits prevent credible comparisons.

## Release acceptance

A new user can follow documented commands, generate deterministic synthetic data, train baseline and graph models, run chronological evaluation, investigate a prediction, retrieve cited evidence, submit verified feedback and export a reviewed report. Critical tests must pass. Every displayed metric links to an actual run or measured operational event. All known limitations remain visible. Detailed gates are in [requirements.md](requirements.md) and [roadmap.md](roadmap.md).
