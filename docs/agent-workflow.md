# Phase 14 controlled investigation workflow

The coordinator runs fixed deterministic stages: authorize case, retrieve scoped evidence, abstain when empty, draft report, and return a human-review result. It enforces configured step and wall-clock limits and handles access denial separately. No free-form agent chooses tools; the workflow exposes no shell, database mutation or financial action.

Run `python -m unittest tests.test_workflow -v`. This is not LangGraph orchestration, persistent execution, a production job, or an evaluated multi-agent system. The report builder must independently verify citations. Step limits are deterministic; timeout checks occur between stages and cannot interrupt a blocking provider call. Provider-level timeout and token budgets remain necessary before production integration.
