# Annex — Phase 2A: MasterDB Reader Lease and Updater

## Active DB discovery

1. Explicit config.paths.master_db if non-empty.
2. runtime data/db/master.db if it exists.
3. legacy repository-root master.db if it exists, opened strictly read-only and never moved/modified during discovery.

Expose master_db.active_path. Updates target the configured destination or data/db/master.db.

## Reader leases

Never share SQLite connections across threads. reader() acquires a Condition-protected lease, opens a short-lived mode=ro&immutable=1 connection, yields it, closes it and releases its counter. lease() yields the active path without a connection and prevents swaps until context exit. Both wait while writer_waiting/exclusive_held. exclusive(timeout=30) marks writer_waiting before waiting for active leases to drain; timeout makes no filesystem changes.

## Startup baseline

When attaching to an existing readable master.db, compute SHA-256. If absent from db_versions, seed a baseline row. If db_versions was empty, set acknowledged_at for the initial baseline. Do not modify master.db.

## Updater

- HEAD https://roboninon.win/db/download with browser User-Agent; parse 8-digit version from Content-Disposition when present. ETag/Last-Modified may be absent.
- If version token is missing/incomparable, download and hash before deciding.
- Stream to target_db_path.parent/master.db.downloading.
- Validate SQLite header, configurable minimum size, quick_check=ok and core tables; production default table-count threshold >=50, synthetic tests may lower it.
- Same SHA and active_path==target_db_path: delete staging; return up_to_date before FTS cancel, lock, history or replacement; preserve ack/archive metadata.
- Same SHA with legacy-root active_path and target absent/different: one-time path migration; archive source at most once; promote verified download to target; preserve acknowledgement.
- Changed SHA: cancel/await FTS via injected callback; acquire exclusive; COPY active DB to data/db/history/master_<version-or-utc>_<sha8>.db; record archive_path; atomic replace target with replace_with_retry; upsert by SHA preserving acknowledged_at/archive_path.
- Failed download/validation leaves active DB/history unchanged and removes staging.

## Tests

Concurrent readers, writer preference, exclusive timeout; immutable readers no WAL/SHM; legacy-root fallback; startup baseline; corrupt header/quick_check/table-count rejection; same-drive staging; same-SHA no-op; legacy-root same-SHA path migration; archive copy not move; ack/archive preservation; failed update rollback.
