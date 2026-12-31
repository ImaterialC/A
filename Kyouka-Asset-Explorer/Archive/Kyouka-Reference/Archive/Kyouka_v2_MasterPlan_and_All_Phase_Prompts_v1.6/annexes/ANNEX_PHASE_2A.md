# Annex — Phase 2A: MasterDB Reader Lease, WAL Safety and Updater (v1.6)

## Active DB discovery

Priority:
1. Explicit config.paths.master_db if non-empty.
2. runtime data/db/master.db if present.
3. legacy repository-root master.db if present.

If none exists, active_path=None and DB-dependent UI/search/context reports No master.db. CDN sync, download, extraction and non-DB features remain available. Never create a fake empty MasterDB to hide absence.

## Read-only connection strategy and WAL

Never share SQLite connections across threads.

Before deciding whether immutable reads are safe, inspect:
- DB header bytes 18 and 19 (SQLite read/write format version; 2 indicates WAL mode).
- Actual -wal and -shm sidecar presence and sizes.
- Whether required WAL content can be read through a normal read-only SQLite connection.

Use mode=ro&immutable=1 only when the DB is demonstrably self-contained and no uncheckpointed WAL content is required. Otherwise use mode=ro without immutable so SQLite can participate in the existing WAL state. Never create, checkpoint, delete or rewrite sidecars belonging to the owner's legacy/user DB.

For Kyouka-owned staged downloads only:
- Validate staging first.
- Open the staging copy in writable mode, checkpoint if needed and normalize PRAGMA journal_mode=DELETE.
- Close all connections and verify sidecars are absent before atomic promotion.
This normalization is permitted only for Kyouka's staging copy, never for a user-supplied original.

## Reader leases and close

reader() acquires a Condition-protected read lease, opens a short-lived read-only connection using the selected safe mode, yields it, closes it and releases its counter.

lease() yields the active path and prevents replacement until context exit. exclusive(timeout=30) marks writer_waiting before waiting for active leases to drain. Timeout makes no filesystem changes.

Expose close():
1. Reject new readers.
2. Wait for existing read leases to drain.
3. Close owned handles/resources.
4. Be idempotent.

The updater must not replace a DB while readers or an attach/diff lease are active.

## Startup baseline and crash recovery

If an active DB exists, compute SHA-256. If absent from db_versions, seed a baseline. If db_versions was empty, mark that initial baseline acknowledged. Do not modify the active DB.

Because the DB file and StateStore metadata cannot be atomically committed together, reconcile on every startup:
- Hash the active file.
- Compare with latest db_versions rows and recorded archive metadata.
- If the active file is a verified newly promoted version but metadata was not written before a crash, record the active hash as the current observed baseline and retain prior history rows.
- Never roll back the active DB solely because metadata is missing.
- Emit a recovery diagnostic so the owner can distinguish a crash-reconciled update.

## Updater

- HEAD the configured DB URL with browser User-Agent.
- Parse version from Content-Disposition when available.
- If version token or ETag/Last-Modified is missing/incomparable, download and hash before deciding.
- Stream to a Kyouka-owned staging file beside the destination.
- Detect magic bytes and file type. Distinguish raw SQLite, recognized compressed payload, HTML/error page and corrupt/unknown binary. Decompress only explicitly supported formats; otherwise fail with a precise diagnostic.
- Validate SQLite header, configurable minimum size, quick_check=ok and expected core tables.
- Same SHA and active_path==target: remove staging and return up_to_date before FTS cancel, lock, archive or replacement.
- Same SHA with active legacy path and target absent/different: one-time path migration; archive source at most once; promote verified stage to target; preserve acknowledgement.
- Changed SHA: cancel/await FTS using injected callback; acquire exclusive lease; copy prior DB to history; normalize staged DB to DELETE journal mode; verify stage sidecar-free; atomic replace; upsert db_versions preserving acknowledged_at/archive_path.
- Failed download/validation leaves active DB and history unchanged and cleans only its own staging files.

## Tests

No DB present, legacy root DB present, WAL header and valid WAL case, immutable prohibited when WAL is needed, user sidecars preserved, reader contention, writer preference, exclusive timeout, MasterDB.close, startup baseline, crash reconciliation, corrupt/header/quick_check/table validation, compressed-payload detection, same-SHA no-op, legacy-root same-SHA migration, history copy not move, acknowledgment preservation and failed-update rollback.
