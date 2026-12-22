# Contributing

This repository is an incomplete research prototype. Contributions should preserve that distinction and must not claim unrun experiments, validated fraud performance, or production readiness.

## Before a change

- Read [engineering standards](docs/engineering-standards.md), the [roadmap](docs/roadmap.md), current [project status](PROJECT_STATUS.md) and relevant phase report.
- Keep event time, observation time and label availability separate. Unknown labels are not negative examples.
- Do not add raw/restricted datasets, credentials, provider secrets or private evaluation records.
- Review dependency licenses, versions and installation scripts before introducing dependencies. Do not run unreviewed upstream scripts.
- Record consequential design choices in `DECISIONS.md` and update task/status/test documents for each phase.

## Local validation

Use Python 3.11 and an isolated environment. `requirements-ci.txt` lists direct pinned dependencies; it is not a hash-locked cross-platform environment. Run `python -m pip check`, `python scripts/validate_docs.py`, and `python -m unittest discover -s tests -v`. Report skipped tests and environment failures as such. Do not present synthetic fixture metrics as benchmark evidence.

## Pull requests

Describe behavior, files changed, commands actually run, outcomes, limitations and any migration/recovery effect. Include tests for boundary and failure behavior. Keep reports as drafts pending human review. Avoid screenshots that imply a validated product while browser acceptance is outstanding.
