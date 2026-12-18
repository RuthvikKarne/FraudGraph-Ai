# Failure recovery design

Targets below are design objectives, not tested guarantees. Local mode tolerates one worker and single-machine failure; full mode will need operational backup infrastructure.

| Failure | Detection | Recovery / invariants |
| --- | --- | --- |
| API crash during write | Uncommitted transaction / client timeout | Transaction rollback; retry same idempotency key; return committed response if present |
| Worker dies | Heartbeat missed / lease expired | Re-lease durable job; checkpoint stages; output uniqueness prevents double-visible effects |
| Database unavailable | Failed connection/readiness | Fail requests 503; worker pauses; no in-memory acceptance of durable writes |
| Candidate OOM/timeout | Worker exit/deadline | Mark failed, settle actual budget, keep champion, clean incomplete temp artifact after lease reconciliation |
| Projection behind | Watermark mismatch | Return projection_stale or bounded authoritative fallback; rebuild shadow generation |
| Provider timeout/rate limit | Typed provider error | Two bounded retries within original deadline; retain evidence bundle; report unavailable, no fake response |
| Corrupt model artifact | Hash/schema validation on load | Quarantine artifact, restore verified champion/state checkpoint, append incident audit |
| Promotion race | Expected generation mismatch | Reject stale request; reevaluate against current champion; do not overwrite pointer |
| Disk full | Write error/free-space alarm | Reject new artifact jobs; never publish partial artifact pointer; preserve source manifest |
| Backup/restore mismatch | Manifest/hash mismatch | Stop serving restored model/projections until validation passes |

Job states: queued -> running -> succeeded/failed/cancelled. Lease 60 seconds, heartbeat every 15 seconds, reclaim only after expiry. A monotonic fencing token accompanies writes so an old worker cannot complete after another owns the lease. Retry transient transport errors at 1/2/4-second backoff with jitter, maximum three job attempts within deadline; provider retries also consume this enclosing budget. Permanent validation/auth failures are not retried. Reconcile abandoned reservations using lease/job state and recorded measured time; unknown usage is conservatively charged to reservation pending review.

Artifact writes use temporary file, flush, hash verification, atomic rename then database registration. Failure before registration leaves an orphan eligible for cleanup after a grace period, never an active model. Graph indexes and MLflow tracking can be regenerated from primary manifests; tracking outage does not invalidate an otherwise durably recorded experiment.

## Backup objectives and restore runbook

Proposed full-mode RPO: 24 hours with daily backups; RTO: 4 hours for the initial dataset scale. Lower RPO requires tested WAL/archive infrastructure and revised cost assumptions. No high-availability promise. Local mode offers manual snapshots only, with loss since the last successful snapshot.

Procedure to implement and rehearse in Phase 20:

1. Pause new mutations/jobs and wait for active leases or fence them; record a consistent source/projection/deployment watermark.
2. Capture database snapshot and referenced artifact manifest with hashes, code revision and migration revision. SQLite backup must use its backup API, not copy an active database file.
3. Store encrypted backup outside the source volume with restricted access; log backup identity and verify readability/hash manifest.
4. Restore into an isolated environment with external providers disabled and outbound delivery blocked. Validate schema revision; run approved migrations before opening writes.
5. Check foreign keys, row counts, artifact hashes, champion feature schema/state offset and label availability. Reset stale leases; reconcile budget reservations and idempotency records.
6. Rebuild graph/vector projections from authoritative sources; compare counts and sample evidence resolution at recorded cutoffs.
7. Revoke restored sessions, rotate secrets if compromise is suspected, exercise a synthetic read/prediction/review flow, then explicitly enable traffic.
8. Record measured data loss and restore duration against RPO/RTO; failures keep the restored environment isolated.

These are procedures, not executable restore commands yet: database adapters and deployment profiles do not exist in Phase 1. The rehearsal is a release gate, not claimed complete.
