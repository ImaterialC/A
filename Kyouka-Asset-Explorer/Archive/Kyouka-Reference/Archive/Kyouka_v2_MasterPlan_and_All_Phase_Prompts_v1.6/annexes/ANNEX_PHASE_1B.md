# Annex — Phase 1B: StateStore, CDN Catalog, Configuration and Selection (v1.6)

Phase 1B owns all StateStore DDL, writer lifecycle, configuration schemas, tree/selection semantics and immutable job construction. Later phases use its generic API; they do not add tables or open independent write connections.

## StateStore DDL

Create data/state.sqlite and set user_version=1. Assert SQLite >=3.34 and FTS5 trigram availability.

Canonical tables:
- cdn_snapshots(id, truth_version, fetched_at, acknowledged_at, manifest_set_hash, note)
- cdn_entries(snapshot_id, pool, manifest_name, logical_path, md5_hash, url_hash, size, tree_group, tree_subfolder, asset_class), PK(snapshot_id,pool,logical_path)
- local_inventory(pool,logical_path,md5_hash,url_hash,stage,cache_path,output_path,updated_at,error_code,detail), PK(pool,logical_path,md5_hash,stage)
- db_versions(id,db_version,sha256 UNIQUE,etag,last_modified,size_bytes,fetched_at,acknowledged_at,archive_path)
- fts_meta(key PRIMARY KEY,value)
- fts_db_text(table_name UNINDEXED,pk_value UNINDEXED,column_name UNINDEXED,content, tokenize='trigram')
- fts_extracted_text(logical_path UNINDEXED,md5_hash UNINDEXED,source_kind UNINDEXED,output_path UNINDEXED,content, tokenize='trigram')

Only content columns are FTS indexed. Do not add unused entity_type/entity_id columns.

Required indexes:
- idx_cdn_entries_snap_manifest(snapshot_id,manifest_name)
- idx_cdn_entries_snap_class(snapshot_id,asset_class)
- idx_cdn_entries_snap_group(snapshot_id,tree_group)
- idx_cdn_entries_pool_path(pool,logical_path)
- idx_cdn_entries_snap_path(snapshot_id,logical_path)
- idx_local_inv_lookup(pool,logical_path,stage)
- idx_local_inv_output_path(output_path)

DDL changes after Phase 1B require an owner-approved new schema migration; later phases may not silently alter user_version or table shapes.

## Generic StateStore API contract

Expose:
- store.read() -> context manager yielding a tracked thread-owned read-only sqlite3.Connection or narrow read facade.
- store.write(callback) -> result T. The callback receives the sole writer connection and is executed entirely on the dedicated writer thread inside one transaction.
- store.execute_write(sql, parameters=()) -> result metadata.
- store.executemany_write(sql, rows) -> result metadata.
- store.close() -> idempotent close.

Callback connection lifetime ends when the callback returns. Never return the connection, cursor, lazy iterator or any object that depends on the connection. A callback exception rolls back and propagates to the caller. Writes are ordered by queue insertion. No module except StateStore may own or close the writer connection.

Close order:
1. Set closing flag and reject new writes.
2. Wait for application workers to quiesce.
3. Close tracked read connections under the reader registry lock.
4. Enqueue a drain/checkpoint/close sentinel behind accepted writes.
5. Writer thread drains FIFO writes, checkpoints WAL, closes its own connection on that thread and exits.
6. Owner thread joins the writer.

Do not close the writer connection from the owner thread.

## Canonical configuration ownership

Phase 1B creates:
- config/settings.default.json
- config/tree_rules.json
- config/presets.json
- config/glossary.json reader in context/glossary.py

Phase 1B owns and validates all three canonical JSON schemas. Settings are deep-merged with user settings while preserving unknown nested keys.

Settings minimum:
- paths: data_dir, cache_dir, db_dir, master_db, workspace_dir, handoff_dir, bepinex_redirect_dir
- cdn: version_url, akamai_base_url, user agents, timeout/retries, cooldown, version_probe_step=100, version_probe_max, truth_version_override=null, download_workers, bulk_confirm_mb=500
- db: download_url and delta_row_cap_per_table
- pipeline: max_workers, use_process_pool, keep_raw_originals, unity_fallback_version, default_stop_at per asset class, disk estimate multipliers
- delta: mass-change thresholds
- tools: usm_toolkit_path, ffmpeg_path, vgmstream_path
- ui: page_size=500 and include_db_only_default=false

Disk estimate defaults are explicit configurable multipliers: download=1.15, extract=4.0, convert=5.0. They are estimates, not guaranteed physical maxima. The preflight reports source bytes, per-stage reserved bytes and free space for each distinct target volume. If cache/workspace share a volume, add their requirements before comparing with free space.

Default stop stages:
- story=convert; subtitle=convert
- text=extract; texture=extract
- movie=convert; audio=convert; other=download
Movie/Sound are still never selected unless the user explicitly opts in. Once opted in, Convert enabled allows their configured adapter to run; Convert disabled caps them at extract.

Convert toggle default is enabled. A disabled Convert toggle caps any otherwise-convert job at extract; it never skips download or extraction. Final effective stop_at is frozen into JobSpec by AppServices before queue submission.

Canonical presets.json schema:
- schema_version integer
- presets array of objects {id,label,source,filters,stop_at,handoff,description}
- source is one of catalog or delta
- filters contains only SelectionSpec fields and uses arrays for multi-select values
- stop_at is download, extract or convert
- Movie/Sound opt-in is never embedded as an implicit preset bypass

Required presets:
- delta-text: source=delta, classes story/subtitle/text, stop_at=convert
- delta-textures: source=delta, tree_groups=[textures_ui], stop_at=extract
- delta-handoff: source=delta, class story, stop_at=download, handoff=true
Presets do not invent classes or override explicit media opt-in.

## CDN parsing and version discovery

Endpoints:
- AssetBundles index: /dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/manifest_assetmanifest
- AssetBundles submanifest: /dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/{safe_basename}
- Movie: /dl/Resources/{TruthVersion}/Jpn/Movie/PC/High/manifest/movie2manifest
- Sound: /dl/Resources/{TruthVersion}/Jpn/Sound/manifest/soundmanifest

Normalize col0 by trimming, stripping leading slash, removing one optional leading manifest/ and requiring a safe basename. Reject traversal, URL schemes and embedded path components. Skip empty rows and self-reference.

CSV fields: logical path, 32-hex MD5, 16-hex URL hash, group and size. Validate both hashes and numeric size. MD5 is integrity/cache key; url_hash is URL key. Accept optional trailing empty columns without shifting field meanings.

Discovery:
- Estertion candidate is verified against exact base AssetBundles manifest.
- If verified, probe forward by configured step (default 100) for a bounded number of attempts to account for stale endpoint version.
- A 403 is considered a missing candidate only when preflight has confirmed the expected S3 AccessDenied signature and neighboring manifest behavior. Other 403s are access errors.
- Never synthesize a version. If endpoint and bounded fallback fail, use explicit truth_version_override or return blocked.

Snapshot all pools atomically. First successful snapshot is acknowledged. Identical manifest_set_hash creates no duplicate snapshot. Deduplicate (pool,logical_path) deterministically, preferring configured specific manifests to all2; conflicting MD5s produce diagnostics.

## Tree group and asset class

Tree group, tree subfolder and asset_class are separate dimensions. Longest verified path prefix wins; config priority breaks ties; manifest group is fallback. Unknown paths map to other.

Store tree_group on each catalog row so tree summaries and selection use an index, not Python scans. Generate Smart Views from currently enabled resolver rules; hardcoded rule names may exist only as snapshot tests.

No classification should infer a Unity object type from folder membership. Preserve v1.5 verified classes and pending/other assignments.

## Immutable selection and job contract

SelectionSpec is frozen:
- snapshot_id: int
- pools, manifest_names, path_prefixes, tree_groups, asset_classes: tuple[str,...]
- glob: str | None
- include/exclude: frozenset[(pool,logical_path)]

Within one field, values are OR; across supplied fields, filters are AND. Explicit includes union with base matches; excludes subtract last and always win. Movie/Sound opt-in check occurs after selection and cannot be bypassed by glob/include/preset.

Path-prefix selection uses an indexed binary half-open range; do not rely on default LIKE collation. Stable keyset order is (pool,logical_path).

JobSpec is frozen and contains primitives only: pool, logical_path, md5_hash, url_hash, size, asset_class, final stop_at, keep_raw, handoff and explicit media opt-in state. No SQLite Row, Path, Qt object, Session, Future or mutable config object.

core/selection.py alone owns iter_entries(store,spec), pagination and build_jobs(entries,...). Delta delegates final JobSpec creation to it.

## Resource paths, locking and tests

- get_resource_path resolves bundled read-only resources from sys._MEIPASS when frozen and repo root otherwise.
- get_runtime_root resolves mutable user data from executable directory when frozen and repo root otherwise.
- Absolute configured paths are honored; relative paths resolve under runtime root.
- Create a single-instance lock at data/.kyouka.lock before opening StateStore or starting jobs. Lock must be released on clean exit and safely handled after process death.
- Create docs/build/INTERFACE_LEDGER.md with public signatures and ownership. Maximum 120 lines. Append a concise API delta at each phase G8.
- test_architecture_boundaries.py must scan every src/kyouka/**/*.py dynamically; do not maintain a static file list.
- Register pytest marker slow.

Tests include writer ordering/rollback/close, no shared connection, read connection ownership, schema/indexes, FTS metadata unindexed, observation semantics, version discovery and +100 forward probe, 403 semantics, manifest normalization, two-hash parsing, snapshot atomicity, dedupe, tree/class separation, immutable filter composition, media opt-in, Convert semantics, keyset pagination, index query plans and single-instance lock.
