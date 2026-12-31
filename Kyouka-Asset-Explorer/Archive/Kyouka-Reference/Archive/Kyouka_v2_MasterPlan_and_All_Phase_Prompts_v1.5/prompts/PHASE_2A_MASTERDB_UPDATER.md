# CODEX PROMPT — PHASE 2A: MasterDB Reader Lease and Updater

**Prerequisite:** Phase 1B G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_2A.md, this prompt and Phase 1B G8 only.

**Allowed files:** src/kyouka/db/master_db.py, updater.py; tests/test_phase2a_*.py. Do not edit StateStore DDL, FTS, resolver, CDN, pipeline, Delta, services or UI.

## Tasks

1. Implement active_path discovery, immutable reader() and path-only lease().
2. Implement Condition-protected reader counter/writer preference and exclusive timeout.
3. Seed db_versions baseline from active DB SHA without modifying master.db.
4. Implement HEAD/version probe, staged streaming download, SQLite validation and atomic replacement.
5. Handle absent ETag/Last-Modified by comparing downloaded SHA.
6. Distinguish same-SHA no-op (already at target) from legacy-root same-SHA path migration.
7. Copy prior DB to history; never move legacy-root DB. Preserve acknowledged_at/archive_path.
8. Expose pre-swap callback for FTS cancellation in Phase 2B/AppServices; do not import FTS here.

## Exit tests

Reader contention/exclusive timeout, no sidecars, legacy fallback read-only, startup baseline, corrupt SQLite rejection, same-drive staging, same-SHA no-op, legacy-root path migration, archive copy not move, ack/archive preservation, failed update leaves active DB intact. G8 and stop before Phase 2B.
