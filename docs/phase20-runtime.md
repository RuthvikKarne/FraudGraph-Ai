# Phase 20 runtime and CI status

Status: **implementation drafted, validation incomplete**.

## CI

`.github/workflows/design-checks.yml` selects Python 3.11, installs `requirements-ci.txt`, runs `pip check`, documentation validation, and the full unittest suite. The pinned CI requirements installed into the local `.venv`; `pip check` and all local tests passed. API and baseline dependencies are pinned at direct requirements, but this is not a hash-locked transitive environment. CI has not run remotely in this workspace.

## API container

`Dockerfile` packages the FastAPI demo on a Python 3.11 slim image, installs only API requirements, drops to a non-root UID, exposes port 8000 and defines a health check. `.dockerignore` excludes datasets, artifacts, tests, docs, and environment files. The base image uses a mutable tag, and no SBOM, vulnerability scan, signed image, production secret configuration, or deployed runtime is provided. Do not call the image reproducible until the base is digest-pinned and the build is exercised.

## Migrations, monitoring and restore

No database adapter, Alembic migration, durable worker, backup target or restore executable exists. Request IDs and local health are not production monitoring. RPO/RTO values remain design objectives, not tested measurements. The [recovery runbook](architecture/recovery.md) is a procedure proposal, not a completed rehearsal.

## Local checks

Run `.venv\Scripts\python.exe -m pip install -r requirements-ci.txt`, `.venv\Scripts\python.exe -m pip check`, `python scripts/validate_docs.py`, and `.venv\Scripts\python.exe -m unittest discover -s tests -v`. The local install and checks passed. Container build remains unverified; Docker CLI exists, but `docker info` reports that the Docker Desktop Linux engine named pipe is missing.
