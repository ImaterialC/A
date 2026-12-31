# Annex — Phase 1B: StateStore, CDN Catalog and Selection

## Canonical SQLite schema

core/state_store.py is the sole DDL owner for data/state.sqlite. It initializes all tables/indexes once and sets user_version=1. Assert SQLite >=3.34.0 with FTS5 trigram available.

Tables:
- cdn_snapshots(id, truth_version, fetched_at, acknowledged_at, manifest_set_hash, note)
- cdn_entries(snapshot_id, pool, manifest_name, logical_path, md5_hash, url_hash, size, asset_class), PK(snapshot_id,pool,logical_path)
- local_inventory(pool,logical_path,md5_hash,url_hash,stage,cache_path,output_path,updated_at), PK(pool,logical_path,md5_hash,stage)
- db_versions(id,db_version,sha256 UNIQUE,etag,last_modified,size_bytes,fetched_at,acknowledged_at,archive_path)
- fts_meta(key PRIMARY KEY,value)
- fts_db_text FTS5(table_name,pk_value,column_name,entity_type,entity_id,content), tokenize trigram
- fts_extracted_text FTS5(logical_path,md5_hash,source_kind,output_path,content), tokenize trigram

Required indexes:
- idx_cdn_entries_snap_manifest(snapshot_id,manifest_name)
- idx_cdn_entries_snap_class(snapshot_id,asset_class)
- idx_cdn_entries_pool_path(pool,logical_path)
- idx_cdn_entries_snap_path(snapshot_id,logical_path) — required for path-prefix selection when pool is not constrained
- idx_local_inv_lookup(pool,logical_path,stage)
- idx_local_inv_output_path(output_path) — required for reindex_workspace

## StateStore connection and exact close sequence

All writes go through one dedicated writer queue. Each reader thread has its own read-only connection. Set check_same_thread=False only to permit owner-thread closure after all workers stop; never share one connection concurrently.

close() is idempotent and has exactly this order:
1. Set _closing=True; reject new write requests with StoreClosedError. Already queued work remains ordered.
2. Ensure app workers are quiescent; close every tracked reader under the reader-registry lock.
3. Enqueue CHECKPOINT_AND_CLOSE sentinel. Writer thread drains previous writes, runs PRAGMA wal_checkpoint(TRUNCATE), closes its own writer connection on that same thread, then exits.
4. Owner thread joins writer.
Never stop/join writer before checkpoint. Never close writer connection from owner thread.

## Observation semantics

get_entry_observation_bounds(pool,path) returns First Seen and Last Content Change by snapshot ID:
- First Seen = earliest committed snapshot containing the path.
- Last Content Change = latest snapshot where the path was re-added after absence or its md5_hash differs from the immediately preceding committed snapshot.
- url_hash-only or size-only changes do not update Last Content Change.
- Join snapshot IDs to truth_version. Never lexical MIN/MAX a TruthVersion string.
get_local_inventory_stages includes downloaded, extracted, converted and unavailable records.

## Path/config rules

get_resource_path resolves bundled read-only resources from sys._MEIPASS when frozen, otherwise repo root. get_runtime_root resolves mutable state from executable directory when frozen, otherwise repo root. For config.paths values: absolute values are honored as-is; relative values resolve under get_runtime_root(). Both config/settings.json and optional config/user_labels.json live under runtime root; user_labels is never a bundled resource, is not tracked/bundled and missing means no overrides. Settings deep merge preserves unknown nested keys.

Canonical settings.default.json minimum:
- paths: data_dir=data, cache_dir=data/cache, db_dir=data/db, master_db="", workspace_dir=workspace, handoff_dir=workspace/handoff, bepinex_redirect_dir=""
- cdn: version_url, akamai_base_url, browser_user_agent, unity_user_agent, estertion_cooldown_seconds=60, version_probe_step=10, version_probe_max=20, truth_version_override=null (optional 8-digit string), download_workers=4, request_timeout_seconds=30, max_retries=3
- pipeline: max_workers=4, use_process_pool=true, keep_raw_originals=true, unity_fallback_version=6000.0.58f2, default_stop_at by asset class
- db.delta_row_cap_per_table=10000
- delta.mass_change_percent_threshold=20.0, mass_change_count_threshold=5000
- tools paths default empty
- ui.page_size=500, include_db_only_default=false

## Verified CDN endpoints and parsing

- AssetBundles index: /dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/manifest_assetmanifest
- AssetBundles submanifest: /dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/{safe_basename}
- Movie: /dl/Resources/{TruthVersion}/Jpn/Movie/PC/High/manifest/movie2manifest
- Sound: /dl/Resources/{TruthVersion}/Jpn/Sound/manifest/soundmanifest

Index col0 normalization: trim; strip leading slash; remove one optional leading manifest/; require safe basename ending _assetmanifest. Reject traversal, URL schemes and embedded path components. Skip empty rows and self-reference. Persist normalized basename. Test prefixed and bare forms produce identical URLs.

Rows use col1 lowercase 32-hex MD5 and col2 lowercase 16-hex URL hash. Validate both and size before staging. Deduplicate (pool,logical_path), preferring specific category manifests over all2 catch-all; warn if overlapping MD5 differs. Commit all pools atomically. First snapshot is silently acknowledged. Identical manifest_set_hash creates no duplicate snapshot.

Version discovery: cache/cooldown, browser-UA GET, verify exact base AssetBundles manifest; on endpoint failure use bounded HEAD fallback. If no cached verified TruthVersion, use explicit truth_version_override or return a blocked result. Never synthesize version IDs.

## Tree groups and asset classes (separate dimensions)

Longest prefix wins; config order breaks ties; tree manifest group is fallback. Store group and asset_class separately.

Recommended tree rules and class defaults:
- a/storydata_spine_still_: group=story, subfolder=Story Stills (Spine), asset_class=texture
- a/storydata_still_: group=story, subfolder=Story Stills, asset_class=texture
- a/storydata_: group=story, subfolder=ADV Stories, asset_class=story only for numeric-id .unity3d basename
- a/icon_icon_item_: group=textures_ui, subfolder=Item Icons, asset_class=texture
- a/icon_icon_equipment_: group=textures_ui, subfolder=Equipment Icons, asset_class=texture
- a/bg_: group=textures_ui, subfolder=Backgrounds, asset_class=texture
- a/unit_chara_name_: group=textures_ui, subfolder=Unit Name Art, asset_class=other pending Unity type evidence
- a/event_shiori_teaser_: group=events, subfolder=Shiori Teasers, asset_class=other pending Unity type evidence
- remove unverified a/icon_unit_ alias. Unknown prefix => other.
- Movie pool always movie; Sound pool always audio.

Tree groups: storydata2 as Story Scripts; icon2/bg2/unit2 and still2 only when present in live index as Textures & UI; event2 as Events & Side Stories; Movie and Sound opt-in. Group membership never automatically changes class. Do not infer Main/Bond/Side from a category name.

## Immutable selection/job contract

SelectionSpec is frozen; all collection fields are immutable:
- snapshot_id: int (required)
- pools, manifest_names, path_prefixes, tree_groups, asset_classes: tuple[str,...]
- glob: str | None (case-sensitive fnmatchcase, incrementally)
- include/exclude: frozenset[(pool,logical_path)]

Supplied base filters intersect. Explicit includes union with base matches. Excludes subtract last and always win. Movie/Sound opt-in applies after filters and cannot be bypassed by include/glob. Stable keyset order is (pool,logical_path). Path prefixes use indexed binary half-open range; don't rely on default LIKE collation.

JobSpec is frozen and contains primitives only: pool, logical_path, md5_hash, url_hash, size, asset_class, stop_at, keep_raw, handoff. No SQLite Row, Path, Qt object, Session, Future or mutable config object.

core/selection.py alone owns iter_entries(store,spec) and build_jobs(entries,...). CLI, Delta and GUI reuse it.

## Tests/exit evidence

Test DDL/index plan, StateStore concurrency/close, observation sequence, version discovery/override, exact 3-pool endpoints, 2-hash parser, optional manifest/ normalization, dedupe, atomic/no-op snapshots, tree/class separation and immutable filter composition. Mark 300k-row scale test slow; assert index plan and report runtime without brittle 100ms requirement. G8 reports row count and approximate MB per snapshot; retention is not implemented in this phase.


## Canonical JSON examples (write these as real config files)

`config/settings.default.json`:
```json
{
  "paths": {
    "data_dir": "data",
    "cache_dir": "data/cache",
    "db_dir": "data/db",
    "master_db": "",
    "workspace_dir": "workspace",
    "handoff_dir": "workspace/handoff",
    "bepinex_redirect_dir": ""
  },
  "cdn": {
    "version_url": "https://redive.estertion.win/last_version_jp.json",
    "akamai_base_url": "https://prd-priconne-redive.akamaized.net",
    "browser_user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "unity_user_agent": "UnityPlayer/6000.0.58f2 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
    "estertion_cooldown_seconds": 60,
    "version_probe_step": 10,
    "version_probe_max": 20,
    "truth_version_override": null,
    "download_workers": 4,
    "request_timeout_seconds": 30,
    "max_retries": 3
  },
  "db": {
    "download_url": "https://roboninon.win/db/download",
    "delta_row_cap_per_table": 10000
  },
  "pipeline": {
    "max_workers": 4,
    "use_process_pool": true,
    "keep_raw_originals": true,
    "unity_fallback_version": "6000.0.58f2",
    "default_stop_at": {
      "story": "convert",
      "subtitle": "convert",
      "text": "extract",
      "texture": "extract",
      "movie": "download",
      "audio": "download",
      "other": "download"
    }
  },
  "delta": {
    "mass_change_percent_threshold": 20.0,
    "mass_change_count_threshold": 5000
  },
  "tools": {
    "usm_toolkit_path": "",
    "ffmpeg_path": "",
    "vgmstream_path": ""
  },
  "ui": {
    "page_size": 500,
    "include_db_only_default": false
  }
}
```

`config/tree_rules.json`:
```json
{
  "schema_version": 1,
  "manifest_groups": [
    {"id":"story","label":"Story Scripts","manifests":["storydata2_assetmanifest"],"priority":10},
    {"id":"textures_ui","label":"Textures & UI","manifests":["icon2_assetmanifest","bg2_assetmanifest","unit2_assetmanifest","still2_assetmanifest"],"priority":20},
    {"id":"events","label":"Events & Side Stories","manifests":["event2_assetmanifest"],"priority":30},
    {"id":"movies","label":"Movies [Opt-In]","manifests":["movie2manifest"],"priority":90,"opt_in":true},
    {"id":"sound","label":"Sound [Opt-In]","manifests":["soundmanifest"],"priority":95,"opt_in":true}
  ],
  "prefix_rules": [
    {"prefix":"a/storydata_spine_still_","group":"story","subfolder":"Story Stills (Spine)","asset_class":"texture"},
    {"prefix":"a/storydata_still_","group":"story","subfolder":"Story Stills","asset_class":"texture"},
    {"prefix":"a/storydata_","group":"story","subfolder":"ADV Stories","asset_class":"story","path_regex":"^a/storydata_[0-9]+\\.unity3d$"},
    {"prefix":"a/icon_icon_item_","group":"textures_ui","subfolder":"Item Icons","asset_class":"texture"},
    {"prefix":"a/icon_icon_equipment_","group":"textures_ui","subfolder":"Equipment Icons","asset_class":"texture"},
    {"prefix":"a/bg_","group":"textures_ui","subfolder":"Backgrounds","asset_class":"texture"},
    {"prefix":"a/unit_chara_name_","group":"textures_ui","subfolder":"Unit Name Art","asset_class":"other"},
    {"prefix":"a/event_shiori_teaser_","group":"events","subfolder":"Shiori Teasers","asset_class":"other"}
  ],
  "fallback_group": "other",
  "fallback_asset_class": "other"
}
```

This intentionally does not add an unverified `a/icon_unit_` alias or assign `unit_chara_name_ / event_shiori_teaser_` to texture. Group membership and asset class remain independent. Apply pool override first: Movie→movie, Sound→audio.


## Canonical preset behavior

- delta-text: source=delta, classes story/subtitle/text, stop_at=convert.
- delta-textures: source=delta, tree_groups=["textures_ui"], stop_at=extract. It selects the Textures & UI group even when an entry's asset_class is other; it does not relabel the item as texture.
- delta-handoff: source=delta, class story, stop_at=download, handoff=true.
- Movie/Sound are never included by these presets without explicit opt-in and T5 acknowledgement.


## Required observation test sequence

Create snapshots showing: initial asset; same MD5; URL-only change; size-only change; MD5 change; path absence; re-add. First Seen remains initial; Last Content Change moves only on MD5 change or re-add. Compare snapshot IDs, then join TruthVersion values; never sort version strings lexically.


## Filesystem helper API owned by Phase 1B

Implement and test these in core/fsutil.py:
- replace_with_retry(src: Path,dst: Path,retries=10,base_delay=0.05) — same-volume atomic replace with bounded retry for transient Windows sharing/permission errors.
- sanitize_windows_filename(name,max_len=120) — remove Windows-illegal/control chars; guard CON/PRN/AUX/NUL/COM1-9/LPT1-9.
- nearest_existing_ancestor(path) — walk up to existing parent for disk-space queries.
- free_disk_bytes(path) — use shutil.disk_usage on nearest existing ancestor.

Phase 3A may add only narrowly scoped filesystem helpers if a proven need was not included here; it must not fork/duplicate these functions.
