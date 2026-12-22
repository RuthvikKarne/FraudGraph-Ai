# Security policy

This repository is an unauthenticated research demo, not a production service. Do not submit real financial records, secrets, personal data, credentials or sensitive case details to it. The API has no user authentication, authorization, durable audit store or persistent deletion implementation.

## Reporting a vulnerability

Do not put exploitable details, credentials or personal data in a public issue. Contact the repository maintainer privately through the GitHub account owning this repository and include affected file/commit, reproduction steps using synthetic data, impact, and a suggested safe mitigation. Allow time for triage before public disclosure. No response-time or coordinated-disclosure SLA is currently established.

## Current limitations

Security headers and input checks are defense-in-depth only. The request-size guard relies on `Content-Length`; provider prompt delimiters do not prevent injection; no formal security review has occurred. Do not deploy publicly or connect real data. See the [threat model](docs/architecture/threat-model.md) and [Phase 17 status](PROJECT_STATUS.md).
