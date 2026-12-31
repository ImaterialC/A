# Annex — Phase 1B: StateStore, Full CDN Catalog, Configuration and Selection (v1.7)

Phase 1B owns all StateStore DDL, writer lifecycle, configuration schemas, manifest registry, Catalog Tree, selection semantics and immutable JobSpec construction. Later phases use its generic API; they do not add tables or independent write connections.

## StateStore DDL

Create data/state.sqlite and set user_version=1. Assert SQLite >=3.34 and FTS5 trigram availability.

Canonical tables:
- cdn_snapshots(id, truth_version, fetched_at, acknowledged_at, manifest_set_hash, note)
- cdn_manifests(snapshot_id, pool, manifest_name, status, fetched_at, row_count, content_sha256, error_code, detail), PK(snapshot_id,pool,manifest_name)
- cdn_entries(snapshot_id, pool, manifest_name, logical_path, md5_hash, url_hash, size, tree_group, tree_subfolder, asset_class), PK(snapshot_id,pool,logical_path)
- local_inventory(pool,logical_path,md5_hash,url_hash,stage,cache_path,output_path,updated_at,error_code,detail), PK(pool,logical_path,md5_hash,stage)
- db_versions(id,db_version,sha256 UNIQUE,etag,last_modified,size_bytes,fetched_at,acknowledged_at,archive_path)
- fts_meta(key PRIMARY KEY,value)
- fts_db_text(table_name UNINDEXED,pk_value UNINDEXED,column_name UNINDEXED,content, tokenize='trigram')
- fts_extracted_text(logical_path UNINDEXED,md5_hash UNINDEXED,source_kind UNINDEXED,output_path UNINDEXED,content, tokenize='trigram')

Only content columns are FTS indexed. Do not add unused entity_type/entity_id.

Required indexes:
- idx_cdn_entries_snap_manifest(snapshot_id,manifest_name)
- idx_cdn_entries_snap_class(snapshot_id,asset_class)
- idx_cdn_entries_snap_group(snapshot_id,tree_group)
- idx_cdn_entries_pool_path(pool,logical_path)
- idx_cdn_entries_snap_path(snapshot_id,logical_path)
- idx_local_inv_lookup(pool,logical_path,stage)
- idx_local_inv_output_path(output_path)

Later phases may not alter DDL or user_version. Any schema change after Phase 1B requires an owner-approved migration.

## Generic StateStore API

Expose:
- store.read() -> context manager yielding a tracked, thread-owned read-only connection or narrow read facade.
- store.write(callback) -> result T. Callback receives the sole writer connection and runs entirely on the dedicated writer thread inside one transaction.
- store.execute_write(sql, parameters=()) -> result metadata.
- store.executemany_write(sql, rows) -> result metadata.
- store.close() -> idempotent close.

Callback connection lifetime ends when the callback returns. Never return a connection, cursor or lazy iterator. Callback failure rolls back and propagates. Writes are FIFO. No module except StateStore owns/closes the writer connection.

Close order:
1. Mark closing and reject new writes.
2. Wait for application workers to quiesce.
3. Close tracked readers under reader registry lock.
4. Enqueue drain/checkpoint/close sentinel after accepted writes.
5. Writer thread drains writes, checkpoints WAL and closes its own connection.
6. Owner thread joins writer.

## Manifest discovery and parsing

The live base/index manifest is authoritative for which submanifests are available. Do not hardcode a fixed list of 49 names. The 49 submanifest files in the NewDataMiner repository are historical cached examples, not a live allowlist.

Use separate parser adapters for:
- base/index manifest, whose row shape must match Phase 0 evidence;
- AssetBundles submanifest rows;
- Movie manifest rows;
- Sound manifest rows.

For the verified submanifest shape, preserve these values separately:
- logical_path;
- md5_hash candidate from the 32-hex field;
- url_hash candidate from the 16-hex field;
- group;
- size.

Use csv.reader, validate exact column count/minimum shape and trailing empty columns, validate hash lengths and hex, and reject malformed size. Never shift indexes based on an optional trailing field.

Do not implement production checksum verification until Phase 0 passes one real download from each pool. The accepted Phase 0 report specifies which checksum field/algorithm applies to each pool. If a pool is BLOCKED, its downloader capability remains disabled.

For every discovered submanifest, write a cdn_manifests status row: fetched/ready, empty, unavailable or error. Unknown manifest names remain in the catalog and are grouped under Other / Unclassified; do not silently omit them.

A snapshot is committed only when every manifest marked required for the selected sync has been fetched and parsed successfully under the accepted Phase 0 policy. If a required manifest fails, abort the new snapshot transaction and keep the previous active snapshot unchanged; record the failed attempt separately in diagnostics without presenting a partial snapshot as current. A manifest explicitly marked optional by the accepted Phase 0 policy may be recorded as unavailable without blocking the snapshot, but this status must remain visible in cdn_manifests and the sync report. Identical manifest_set_hash creates no duplicate snapshot. Conflicting duplicate path identities produce diagnostics and deterministic resolution rules.

## Catalog Tree and Smart Views

- Manifest Tree top-level groups derive from active manifest names and explicit group configuration.
- Path prefix rules create deterministic subfolders.
- Raw CDN Path view derives segments from logical paths.
- MasterDB never re-parents tree nodes or changes Catalog Tree identity.
- DB-derived Main Story, Bond, Event and Side Story groupings are Smart Views, shown separately with provenance and confidence.
- Unrecognized manifest groups remain visible under Other / Unclassified.
- tree_group, tree_subfolder and asset_class remain separate dimensions.

## Canonical configuration

Phase 1B creates settings.default.json, tree_rules.json and presets.json. Deep-merge user settings and preserve unknown nested keys.

Settings include paths, CDN endpoints/user agents/timeouts/retries, version_probe_step=100 (rechecked by Phase 0), download workers, bulk_confirm_mb=500, DB updater URL, pipeline workers/Unity fallback/default_stop_at, delta thresholds, external tool paths and UI page size.

Estimate multipliers default to download=1.15, extract=4.0, convert=5.0. If cache/workspace share a drive, sum required bytes for that volume before comparing with free space.

Default stop stages:
- story=convert; subtitle=convert
- text=extract; texture=extract
- movie=download; audio=download; other=download

Convert toggle defaults enabled. Disabled caps eligible convert jobs at extract. Movie/Sound still require explicit opt-in.

Canonical presets:
- delta-text: source=delta, classes story/subtitle/text, stop_at=convert.
- delta-textures: source=delta, tree_groups=[textures_ui], stop_at=extract.
- delta-handoff: source=delta, class story, stop_at=download, handoff=true.
- build-local-story-subtitle-text-index: source=catalog, classes story + verified subtitle class, opt-in=true, stop_at=convert, enabled only after Phase 0 size report and owner approval.

## Selection and JobSpec

SelectionSpec is frozen:
- snapshot_id: int
- pools, manifest_names, path_prefixes, tree_groups, asset_classes: tuple[str,...]
- glob: str | None
- include/exclude: frozenset[(pool,logical_path)]

Values within one field are OR; distinct supplied fields are AND. Explicit include unions with base results; excludes subtract last and always win. Movie/Sound opt-in is checked after selection and cannot be bypassed by glob/include/preset.

Path-prefix selection uses indexed binary half-open ranges. Stable keyset order is (pool,logical_path).

JobSpec is frozen and primitives only: pool, logical_path, md5_hash, url_hash, size, asset_class, stop_at, keep_raw, handoff and explicit media-opt-in state.

core/selection.py alone owns iter_entries, pagination and build_jobs. Delta delegates final JobSpec creation to it.

## Resource paths, lock and Interface Ledger

get_resource_path resolves bundled resources from sys._MEIPASS when frozen; get_runtime_root resolves mutable data beside the executable or project root.

Create a single-instance lock at data/.kyouka.lock. Build docs/build/INTERFACE_LEDGER.md with public signatures and ownership, maximum 120 lines; append a concise API delta at each G8.

Architecture-boundary tests scan every src/kyouka/**/*.py dynamically.

## Tests

Writer concurrency/rollback/close, DDL and index plan, FTS metadata UNINDEXED, manifest parser tests for every adapter, five-field/two-hash semantics, checksum acceptance only from Phase 0 proof, manifest registry statuses, unknown manifests retained, no duplicate snapshots, tree vs Smart Views, immutable filters, media opt-in, Convert toggle, keyset pagination, single-instance lock and architecture/CUT tests.
