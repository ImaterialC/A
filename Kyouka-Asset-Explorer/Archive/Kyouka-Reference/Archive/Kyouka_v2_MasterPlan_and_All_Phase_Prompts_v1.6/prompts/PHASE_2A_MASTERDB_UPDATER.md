# CODEX PROMPT — PHASE 2A: MasterDB Reader Lease, WAL Safety and Updater

**Prerequisite:** Phase 1B G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_2A.md, this prompt and Phase 1B G8 only.

**Allowed files:** src/kyouka/db/master_db.py and updater.py; tests/test_phase2a_*.py. Do not edit StateStore DDL, FTS, resolver, CDN, pipeline, Delta, services or UI.

## Tasks

1. Implement active DB discovery. Support active_path=None without failing application startup.
2. Implement WAL-aware read-only open selection using DB header and actual sidecar state. Never modify user DB/sidecars.
3. Implement immutable reader only when self-contained state is proven safe; otherwise use read-only SQLite with WAL participation.
4. Implement tracked reader leases, exclusive replacement and MasterDB.close().
5. Implement startup SHA baseline and crash reconciliation when promotion and StateStore update were interrupted.
6. Implement staged streaming update, payload magic detection, SQLite validation and atomic promotion.
7. Normalize only Kyouka-owned staged DB copies to DELETE journal mode before promotion.
8. Preserve history, archive paths and acknowledgements. Never move a user legacy DB.

## Exit tests

No-MasterDB first run, WAL header/sidecar cases, user sidecar preservation, lease contention, exclusive timeout, close lifecycle, startup baseline, crash reconciliation, compressed/error payload detection, corruption rejection, same-SHA no-op, legacy-root path migration, archive copy and failed-update rollback. G8 and stop before Phase 2B.
