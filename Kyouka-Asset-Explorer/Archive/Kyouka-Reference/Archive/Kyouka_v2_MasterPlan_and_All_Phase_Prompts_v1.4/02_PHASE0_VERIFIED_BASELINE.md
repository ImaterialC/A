# Phase 0 & Phase 0b Verified Empirical Ground Truth (`v1.3`)

**Status:** COMPLETE & PASSED (All Phase 0 + Phase 0b gates closed)
**Rule:** Everything below was empirically verified against live JP endpoints, real `master.db`, `priconne-asset-extractor`, and local Windows 64-bit Python `3.12.10`. Phase 1–6 code MUST adhere to these verified contracts without re-probing or guessing.

---

## 1. Local Environment & Runtime Baseline (`T7`)

| Property | Verified Value |
| :--- | :--- |
| OS / Architecture | Windows 64-bit |
| Python Interpreter | `Python 3.12.10` (64-bit); supported range `>=3.11, <3.15` (Python 3.15 blocked by `lz4`) |
| SQLite Version | `3.49.1` (`>= 3.34` required for FTS5 `trigram`) |
| Installed Packages (Phase 0) | `UnityPy 1.25.0`, `requests 2.34.2`, `Pillow 13.0.0`, `lz4 4.4.5` |
| Pending Package Install | `PySide6` (not installed in Phase 0; explicit install gate in Phase 5B) |
| SQLite FTS5 `trigram` JP Test | **PASS** — matched both `ペコリーヌ` and `キョウカ` |
| Windows `ProcessPoolExecutor` (`spawn`) | **PASS** — returned `[49]` cleanly with `freeze_support()` |

---

## 2. Live JP CDN Manifest Endpoints & 2-Hash Contract (`T2`, `T4`)

- **Version Endpoint (`T2`, `A2`):**
  - Endpoint: `https://redive.estertion.win/last_version_jp.json`
  - Verified behavior: Single `requests.get()` with standard browser `User-Agent` returned `HTTP 200 OK` (`TruthVersion: 10071800`). Bare `Python-urllib` UA returned `HTTP 403 Forbidden` (blocked by Cloudflare/WAF).
- **Verified 3-Pool Manifest Endpoints (`https://prd-priconne-redive.akamaized.net`):**
  - **`AssetBundles` (2-stage fetch):**
    1. Index manifest: `dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/manifest_assetmanifest`
    2. Each sub-manifest (from `col0` of index rows): `dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/{submanifest_name}`
  - **`Movie` (1-stage fetch):**
    - `dl/Resources/{TruthVersion}/Jpn/Movie/PC/High/manifest/movie2manifest`
  - **`Sound` (1-stage fetch):**
    - `dl/Resources/{TruthVersion}/Jpn/Sound/manifest/soundmanifest`
  - All 3 pools returned `HTTP 200 OK` at `TruthVersion = 10071800`.
- **Story & Icon Path Templates (`T2`, Phase 0b):**
  - Live `storydata2_assetmanifest` uses **`a/storydata_<id>.unity3d`** exclusively. Legacy `a/storydata_storydata_<id>.unity3d` is ABSENT from live manifests and MUST NOT be used.
  - Live `icon2_assetmanifest` uses **`a/icon_icon_item_<item_id>.unity3d`** and **`a/icon_icon_equipment_<equipment_id>.unity3d`** (double `icon_icon_` prefix).
- **Uniform 2-Hash Rule Across ALL 3 Pools (`T4`):**
  - CSV row format: `logical_path, col1(32-hex), col2(16-hex), group, size[, ...]`
  - **`url_hash = col2.lower()` (16-hex):** CDN download URL key:
    `https://prd-priconne-redive.akamaized.net/dl/pool/{Pool}/{url_hash[:2]}/{url_hash}`
  - **`md5_hash = col1.lower()` (32-hex):** Exact MD5 integrity checksum of downloaded bytes AND hash-cache key (`data/cache/{Pool}/{md5_hash}`).
  - **`size = int(col4)`:** Exact byte length of downloaded file.
  - Verified live proofs:
    - `AssetBundles`: `a/storydata_4010078.unity3d` -> `.../c9/c9b0c114d8c8fe00` -> `1,222` bytes, `MD5 == a813ceb5413e22903cb82d2d26db6217 == col1` (both `UnityPlayer` and `BestHTTP` UAs returned `200 OK`); icon sample -> `2,153` bytes, `MD5 == col1`.
    - `Sound` & `Movie`: Confirmed identical rule (`col2` URL key, `col1` MD5 checksum, `col4` exact byte size).

---

## 3. Master DB (`roboninon.win`) Protocol (`T3`)

| Field | Verified Live Value |
| :--- | :--- |
| Endpoint | `https://roboninon.win/db/download` |
| HTTP `HEAD` & Ranged `GET (0-63)` | `200 OK`, zero redirects |
| `Content-Disposition` | `attachment; filename="PriconneMasterDatabase_10071800.db"` (8-digit version token) |
| `Content-Length` | `52740096` bytes (~50.3 MB) |
| `ETag` / `Last-Modified` / `Content-Encoding` | Absent (none returned) |
| Magic Bytes (`0..15`) | `SQLite format 3\x00` (raw uncompressed SQLite database) |
| Immutable Read Check (`T6`) | `file:<path>?mode=ro&immutable=1` creates ZERO `-wal` / `-shm` sidecar files |

---

## 4. Unity 6 (`UnityPy 1.25.0`) Smoke Tests & Text-Subset Measurement (`T4`, `T5`)

- **Unity 6 Compatibility (`T4`, confirmed against `priconne-asset-extractor` commit `5542d883`):**
  - `UnityPy 1.25.0` with `FALLBACK_UNITY_VERSION = "6000.0.58f2"` extracted live `a/storydata_4010078.unity3d` `TextAsset` and passed byte-exact round-trip (`build_story_bytes(text_to_recs(text), orig_recs) == raw`, 4 records).
  - **Unity 6 `UnityPy 1.25.0` API specifics:**
    - `TextAsset.m_Script` is returned as a Python `str` holding arbitrary binary bytes via `surrogateescape` -> ALWAYS convert via `val.encode("utf-8", "surrogateescape") if isinstance(val, str) else bytes(val)` (never plain `.encode("utf-8")`).
    - Object names use `data.m_Name` (not deprecated `.name`).
    - `container` may be absent on some objects -> check `getattr(obj, "container", None)` / `hasattr(data, "container")` safely.
  - Live `Texture2D` / `Sprite` extraction exported valid `256x256` lossless PNG via `Pillow`.
  - `movie_subtitle`: `0` rows matched in checked live manifests (`all2_assetmanifest`, `event2_assetmanifest`, `storydata2_assetmanifest`). `subtitle_ops.py` ships defensively with synthetic unit tests.
- **Text-Subset Size (`T5`):**
  - Live `storydata2_assetmanifest` contains **19,441 files totaling 2.23 GB**.
  - **Decision:** Bulk "Download All Story to Build Local Index" preset is **PARKED**. Layer 3 FTS5 indexes locally downloaded/extracted story & subtitle files only, and CLI `fetch` enforces T5 bulk-size safety guards (`> 500 MB` requires `--allow-bulk --yes`).

---

## 5. A1 Resolver Rule Table Contract (`T6` — Dynamic Source of Truth)

- **Single Source of Truth:** `docs/audit/resolver-rule-table.md` (resolved at runtime via `core/config.py:get_resource_path("docs/audit/resolver-rule-table.md")`).
- **Parser Scope:** Parse **ONLY the first Markdown table** matching the 7-column header `Rule ID | Tables & Columns | Exact Join SQL | CDN Pattern | Status | Provenance | Live Manifest Hit`. Ignore any downstream evidence/notes tables. Do NOT hardcode rule counts.
- **Deterministic Rule Kinds:**
  - `kind = "cdn_mapping"`: `Status == "VERIFIED"` and `CDN Pattern != "N/A"` (verified concrete CDN path patterns: `UNIT-01`, `UNIT-02`, `STORY-01`, `STORY-02`, `STORY-03`, `EVENT-02`, `VISUAL-01`, `ITEM-01`).
  - `kind = "context_only"`: `Status == "VERIFIED"` and `CDN Pattern == "N/A"` (currently `DATE-01`). Enriches Context Drawer metadata and NEVER emits CDN download candidates.
  - `enabled = False`: Any rule with `Status == "DISABLED"` (currently `STORY-04`, `EVENT-01`, `SKILL-01`, `DIALOGUE-01`). Never executes SQL or emits CDN candidates until empirically verified.

---

## 6. Safety Archive, Hygiene & Misora Handoff (`T1`, `T8`, `T9`)

- **Prior-Art Audit (`T1`):** Recorded in `docs/audit/overlap-matrix.md`. Confirmed `NewDataMiner` defects to harden: missing HTTP Range resume & MD5 check (`downloader.py`), non-atomic `unlink()+rename()` & missing `immutable=1` (`db_updater.py`), loose substring `CONFIRMED_MAPPING` (`resource_cross_ref.py`).
- **Verified Archive (`T8`):**
  - Annotated git tag (local): `legacy-v1-archive` -> `daf8ac17358c4e64d82e699be1a115a04a8c7ac7` (recommended: `git push origin legacy-v1-archive` before cleanup).
  - External ZIP: `D:\Kyouka-Asset-Explorer_ARCHIVE_2026-11-30.zip` (`36,652,206` bytes, `zipfile.testzip() is None`).
  - Sidecars: `master.db-wal` is `0` bytes; `master.db-shm` (32 KB) contains SHM header/index bytes only (no DB pages) -> safe for `git rm --cached` with no git history rewrite.
  - Owner cleanup approval: **APPROVED** (tracked legacy paths only; preserve untracked user files and local `master.db`).
- **Misora-Editor Cross-Check (`T9`, `V1`, `O1`, `O2`):**
  - `D:\Misora-Editor\core\bundle_io.py` loads raw `.unity3d` bundles from any direct file path; `xuat_index.py` validates `Translation\en\Text` roots and imposes zero `.unity3d` filename restrictions.
  - `O1 = D1` locked: RAW `.unity3d` ONLY -> configurable `workspace/handoff/` -> exact CDN filename preserved -> zero renaming/redirection.
  - `O2` locked: `master.db` downstream patching remains `PARKED` as a workflow gap; `reinject-db` stays CUT.


## v1.4 Clarifications (Evidence Limits)

- The older ImaterialC/PriconneAssetExtractor repository contains a committed manifest/manifest_assetmanifest fixture whose first column includes values such as manifest/storydata2_assetmanifest. Kyouka must normalize this optional prefix and accept both prefixed and bare forms. This is compatibility evidence, not proof that every current CDN revision uses the prefixed form.
- KAE PR #1, which removes duplicate Phase 0b resolver evidence, was OPEN and not merged on 2026-11-30. Merge it before Phase 1A; the parser still reads only the first seven-column table.
- GitHub did not expose a remote legacy-v1-archive tag at audit time. The owner must verify the local tag and ZIP path on the Windows machine; do not assume their existence from this document.
- The Phase 0 package list is not a complete transitive dependency lock. Capture py -3.12 -m pip freeze and py -3.12 -m pip show UnityPy from the real Phase 6 build environment. Do not invent package versions or add speculative native decoders.