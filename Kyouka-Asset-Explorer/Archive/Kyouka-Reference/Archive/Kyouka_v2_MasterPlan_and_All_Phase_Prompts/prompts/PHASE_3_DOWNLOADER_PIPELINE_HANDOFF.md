# CODEX EXECUTION PROMPT — PHASE 3: DOWNLOADER, DECOUPLED PIPELINE & MISORA HANDOFF

**Master Spec:** `01_MASTER_PLAN_KAE_UNIFY_004.md`  
**Verified Baseline:** `02_PHASE0_VERIFIED_BASELINE.md`  
**Shared Contracts:** `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` (ALL rules G1–G8 & DDL apply)  
**Target Workspace:** `D:\Kyouka-Asset-Explorer` (`py -3.12`, Windows 64-bit)

---

## Phase 3 Boundary (Strict — G1)
- Prerequisite: Phase 1 + Phase 2 tests green.
- Execute **Phase 3 ONLY**: hardened concurrent streaming downloader with MD5 cache & Dry-Run preflight, decoupled Stop-Stage pipeline (`download` / `extract` / `convert`) with `ProcessPoolExecutor` crash isolation, Unity 6 extraction (`story_codec` decode, defensive `subtitle_ops`, lossless Texture2D/Sprite PNG + `.meta.json`), offline reprocessing, and locked `D1` Misora RAW `.unity3d` handoff.
- Do **NOT** implement Delta Engine (Phase 4), PySide6 GUI (Phase 5), or P2 external Movie/Audio subprocess wrappers (Phase 6).
- **CUT / Handoff Rules (`C1`, `C2`, `D1`):**
  - Misora handoff unit = **RAW `.unity3d` bundle ONLY**.
  - Zero renaming or BepInEx `RedirectedResources` redirection (`auto_redirect`, `preserve_original`, `match_existing`, `custom_pattern` are forbidden).
  - Never overwrite raw originals in cache when a bundle is `MODIFIED`.

---

## Verified Phase 0b Download & Unity 6 Rules (Authoritative)
- **URL template (all 3 pools):** `https://prd-priconne-redive.akamaized.net/dl/pool/{pool}/{url_hash[:2]}/{url_hash}` (`url_hash` = `col2`, 16-hex).
- **Integrity check (all 3 pools):** `hashlib.md5(bytes).hexdigest().lower() == entry.md5_hash.lower()` (`md5_hash` = `col1`, 32-hex) AND `len(bytes) == entry.size`.
- **Content-Addressed Raw Cache:** `data/cache/{pool}/{md5_hash}` (32-hex MD5 key guarantees cross-version deduplication AND preserves older raw bundles when a path is `MODIFIED`).
- **Unity 6 Config:** `UnityPy==1.25.x`, `UnityPy.config.FALLBACK_UNITY_VERSION = "6000.0.58f2"`.

---

## Phase 3 Tasks

### Step 1 — Hardened Streaming Downloader & Dry-Run Preflight (`src/kyouka/cdn/downloader.py`) (Commit 1)
Port and harden `NewDataMiner/downloader.py`:
1. **`calculate_dry_run(entries, cache_dir, workspace_dir)` -> `DryRunReport`:**
   - Checks `data/cache/{pool}/{md5_hash}` (verifying existing file size matches `entry.size`) to split selected entries into `already_cached` vs `needs_download`.
   - Computes `selected_count`, `already_cached_count`, `new_download_count`, `total_bytes`, `already_cached_bytes`, `new_download_bytes`, `free_disk_bytes` (via `shutil.disk_usage()`), and `insufficient_disk_warning` (True if `new_download_bytes * 1.15 > free_disk_bytes`).
2. **`AssetDownloader` (`requests.Session()` + `ThreadPoolExecutor(max_workers=4)`):**
   - Uses explicit `UnityPlayer` User-Agent, configurable timeout, and exponential backoff retries (e.g., 3 retries on transient 5xx/timeout; do NOT retry 404).
   - **Streaming + HTTP `Range` Resume:** Writes chunks to `data/cache/{pool}/{md5_hash}.part`. If `.part` exists with `0 < part_size < entry.size`, sends `Range: bytes={part_size}-`; if server replies `206 Partial Content`, appends; if server replies `200 OK`, restarts from byte 0.
   - **Mandatory Verification:** After stream finishes, verifies exact byte length (`== entry.size`) AND full-file MD5 (`== entry.md5_hash`). On mismatch, deletes `.part` and raises `ChecksumMismatchError` (never promotes corrupt bytes to cache).
   - **Atomic Commit & Cancel Cleanup (A4):** On pass, promotes via `os.replace(part_path, cache_path)`. On `cancel_event.is_set()` or unhandled error, deletes incomplete `.part` files cleanly (or leaves resumable `.part` only on explicit pause, configurable) and never corrupts `cache_path`.
   - Records `stage="downloaded"` in `state.sqlite` `local_inventory` via single-writer queue.

### Step 2 — Unity 6 Extraction & Defensive Subtitle/Story Ops (`src/kyouka/pipeline/`) (Commit 2)
1. `src/kyouka/pipeline/subtitle_ops.py`:
   - Defensive handler for Unity `MonoBehaviour` objects with `recordList` (`startTime`, `endTime`, `text`), outputting structured UTF-8 `.json`. (Phase 0b observed 0 live subtitle rows; keep lightweight and tested with synthetic fixtures.)
2. `src/kyouka/pipeline/unity_ops.py`:
   - Uses `UnityPy` with `FALLBACK_UNITY_VERSION = "6000.0.58f2"` and suppresses deprecation warnings cleanly.
   - **`extract_bundle_raw(bundle_path, out_dir)` (`extract` stage — NO format conversion):**
     - `TextAsset` -> writes raw `.bytes` payload untouched (`m_Script.encode("utf-8", "surrogateescape")` or raw bytes) + `.meta.json` (`path_id`, `m_Name`, `container`).
     - `MonoBehaviour` with `recordList` -> writes raw typetree dump `.raw.json`.
     - `Texture2D` / `Sprite` -> exports lossless `.png` via `Pillow` + `.meta.json` sidecar (`path_id`, `m_Name`, `container`, `width`, `height`, `texture_format`). *(Texture PNG export IS the extract output — no redundant convert stage.)*
     - Safely guards against empty/null `m_Name` and sanitizes extracted filenames against path traversal.
   - **`convert_extracted_asset(raw_path, asset_class, out_dir)` (`convert` stage — Datamine Readable):**
     - `story` (`.bytes`) -> decodes via `kyouka.pipeline.story_codec` (`parse_story` -> `decode_arg` -> `story_to_text`) into readable UTF-8 `.txt` (for datamine reading & Phase 5 Layer 3 FTS5 indexing; NO repack UI).
     - `subtitle` (`.raw.json`) -> formats clean `.subtitle.json` via `subtitle_ops`.
     - `text` -> normalizes UTF-8 `.txt` where valid.
     - `texture` -> no-op (already `.png` at `extract` stage).

### Step 3 — Stop-Stage Orchestrator, Process Isolation & Offline Reprocessing (`src/kyouka/pipeline/runner.py`) (Commit 3)
1. **Simple Dict Dispatch (S4.3):** Map `AssetClass` to stage capabilities (`download`, `extract`, `convert`) without ABC/plugin ceremony.
2. **Stop-Stage Execution (`run_job(entries, stop_at_by_class, keep_raw_originals=True, ...)`):**
   - Stage 1 (`download`): Fetch missing items to MD5 cache; optionally mirror raw copy to `workspace/raw/<logical_path>` when materialized raw output is requested.
   - Stage 2 (`extract`): If `stop_at in ("extract", "convert")`, extract from `data/cache/<pool>/<md5_hash>` into `workspace/extracted/<logical_path_stem>/`.
   - Stage 3 (`convert`): If `stop_at == "convert"` and the class has a convert step, convert from `workspace/extracted/...` into `workspace/converted/<logical_path_stem>/`.
   - If `keep_raw_originals=False` and extraction/conversion succeeded, allow optional pruning of materialized `workspace/raw/` copy while documenting cache retention clearly (default `True` keeps raw cache intact).
3. **Crash-Isolated Worker Pool:**
   - Top-level picklable worker function executed via `concurrent.futures.ProcessPoolExecutor` (`mp_context=multiprocessing.get_context("spawn")`) when `config.pipeline.use_process_pool` is `True`, with seamless fallback to in-process execution when `False`.
   - Catches `BrokenProcessPool` / per-bundle exceptions cleanly, marks ONLY that item `FAILED` with English error details, and continues remaining items without crashing the caller.
4. **Offline Reprocessing (`reprocess_local(entries, target_stage)`):**
   - Runs `extract` or `convert` strictly from existing `data/cache/<pool>/<md5_hash>` or `workspace/extracted/` files with **zero network calls**. Fails clearly with an English error if the required upstream local file is missing.
5. Updates `state.sqlite` `local_inventory` (`downloaded` / `extracted` / `converted`) strictly through the single-writer queue.

### Step 4 — Locked `D1` Misora-Editor Handoff (`src/kyouka/pipeline/handoff.py`) (Commit 4)
Implement locked contract `D1` (`C1`, `C2`, `O1`):
1. `export_for_misora(entries, cache_dir, handoff_dir, overwrite=False)` -> `HandoffResult`:
   - Accepts ONLY `.unity3d` bundles (`AssetBundles` pool). Rejects non-`.unity3d` or extracted `.txt`/`.png` files cleanly.
   - Copies exact unmodified bytes from `data/cache/AssetBundles/{md5_hash}` to `{handoff_dir}/{Path(entry.logical_path).name}` (e.g., `workspace/handoff/storydata_4010078.unity3d`) using atomic `.tmp` + `os.replace()`.
   - Verifies copied file MD5 == `entry.md5_hash`.
   - **Zero renaming, zero prefixing, zero BepInEx redirection.**
   - If destination filename already exists with a different MD5 and `overwrite=False`, reports a clear conflict status instead of silently clobbering.

---

## Step 5 — Mandatory Synthetic Tests (`tests/test_phase3_*.py`) (Commit 5)
1. `tests/test_phase3_downloader.py`: Local `http.server` mock testing:
   - `col2` URL routing + `col1` MD5 + exact size pass.
   - HTTP `Range` (`206 Partial Content`) resume from existing `.part` file, plus graceful restart on `200 OK`.
   - Corrupted MD5 rejected (`.part` deleted, cache untouched).
   - Retry backoff on transient `503`.
   - Cache hit skips HTTP completely; `MODIFIED` hash downloads to new MD5 key without overwriting old MD5 cache file.
   - Cancellation cleans up `.part`.
   - Dry-Run preflight math & low-disk warning.
2. `tests/test_phase3_pipeline_stages.py`:
   - Verifies `download` vs `extract` (raw `.bytes` + texture PNG + `.meta.json`) vs `convert` (decoded readable story `.txt` + defensive subtitle `.json`) independently using synthetic bundles/payloads.
   - Verifies offline reprocessing makes ZERO HTTP calls.
   - Verifies both `use_process_pool=True` (`spawn`) and `use_process_pool=False`, including isolated failure handling for a malformed bundle.
3. `tests/test_phase3_handoff_d1.py`:
   - Verifies RAW `.unity3d` bytes copied unmodified with exact CDN filename (`storydata_4010078.unity3d`), MD5 parity, zero redirection prefixes, rejection of non-`.unity3d` files, and non-destructive conflict reporting when `overwrite=False`.
4. Confirm `tests/test_story_codec_characterization.py` remains green.

---

## Exit Gate & Report (G8)
Run and report exact outputs of:
1. `py -3.12 -m compileall -q src tests` (exit 0).
2. `py -3.12 -m unittest discover -s tests -v` (100% PASS across Phases 1–3).
3. `git status` confirming zero runtime cache/workspace/game assets tracked.

STOP after delivering the English Phase 3 Exit Report.
