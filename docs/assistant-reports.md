# Phase 13 assistant and report drafts

The provider protocol is dependency-free and accepts an optional adapter. With no provider, the workflow returns an explicit `provider_unavailable` state and authorized evidence IDs for manual review; it does not invent an answer. The draft assembler constrains provider output to JSON and verifies cited evidence IDs against workspace/case scope and cutoff. Every output requires human review.

Run `python -m unittest tests.test_report_draft -v`. The fake provider in tests verifies control flow only. No external LLM, credentials, tokens, real investigation data or generation costs were used. Full prompt injection defenses, Pydantic JSON schema enforcement, contradiction checks, token accounting, timeout/retry limits, report persistence and user authentication remain unimplemented. Citation existence does not prove that a source entails the claim; status is only a first pass and must not be presented as semantic verification.
