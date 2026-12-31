# CODEX PROMPT — PHASE 3: DOWNLOADER, PIPELINE & MISORA HANDOFF (`v1.4`)

**Facts You May Rely On:**
- AssetBundles rows use col1 as 32-hex MD5 and col2 as 16-hex CDN URL hash; Movie and Sound use the same 2-hash contract.
- AssetBundles, Movie, and Sound are separate manifest pools. CDN downloads use Accept-Encoding: identity and Unity 6 fallback 6000.0.58f2.
- Raw bundle cache is data/cache/<pool>/<md5_hash>; workspace contains extracted and converted stage directories only.

**Allowed Files to Create/Modify:** src/kyouka/cdn/downloader.py, src/kyouka/pipeline/_unity_env.py, unity_ops.py, subtitle_ops.py, runner.py, handoff.py, tests/test_phase3_*.py. Do not edit DB, Delta, UI, or CLI modules.

**Context:** Load only the v1.4 shared contracts, this prompt, and the previous G8 Public Interface Summary. Do not load the full master plan or Phase 0 baseline.
**Workspace:** `D:\Kyouka-Asset-Explorer` | **Runtime:** `py -3.12` (64-bit Windows)
**Prerequisite:** Phase 2 Exit Report PASS.
**Scope:** Hardened streaming downloader (`A3`), hash-addressed raw cache, dual-directory preflight, centralized `_unity_env.py`, Unity 6 `unity_ops.py` (`surrogateescape` binary contract), `subtitle_ops.py`, crash-isolated `PipelineRunner` with `BrokenProcessPool` single-item replay, offline reprocessing, and `D1` Misora RAW `.unity3d` handoff.
**Hard Stop:** Do NOT implement Phase 4+ (`delta/`, `db_delta.py`, `PySide6` GUI, or P2 external media tools).

---

## 1. Implementation Requirements

### 1.1 `src/kyouka/cdn/downloader.py` (`A3` — Verified 2-Hash Streaming Downloader)
1. **Verified 2-Hash Contract (`T4`):**
   - Download URL: `{akamai_base_url}/dl/pool/{pool}/{url_hash[:2]}/{url_hash}` (`url_hash = col2` 16-hex).
   - Integrity checksum & cache filename: `md5_hash = col1` (32-hex) stored at `data/cache/{pool}/{md5_hash}`.
   - Always send `Accept-Encoding: identity` and `unity_user_agent` on pool downloads.
2. **Thread Safety & Deduplication:**
   - Maintain per-thread `threading.local()` `requests.Session` instances (never share one `Session` across `ThreadPoolExecutor` workers).
   - Maintain an in-flight `(pool, md5_hash)` lock/Future map so concurrent requests for the same asset wait on the single active transfer instead of downloading twice.
3. **Cache-Hit & Resume Hardening:**
   - **Cache Hit:** Before network I/O, if `data/cache/{pool}/{md5_hash}` exists, verify **BOTH** `file_size == entry.size` AND `MD5(file) == entry.md5_hash`. A same-size corrupted file is treated as a cache miss and re-downloaded.
   - **HTTP `Range` Resume:** Stream to `<cache_path>.part`. If `.part` exists and is smaller than `entry.size`, send `Range: bytes=<offset>-` (handle `206 Partial Content` append vs `200 OK` restart).
   - **Retry & Terminal Statuses:** Treat HTTP `403`, `404`, and `410` as non-retryable terminal failures. On transient network/5xx errors, retry with exponential backoff up to `max_retries`.
   - **Resumed MD5 Mismatch Recovery:** If a resumed `.part` completes with the right size but fails MD5 verification, delete `.part` and retry **once** from byte `0` before marking failed.
   - **Atomic Commit (`A3`):** On exact size + MD5 match, promote `.part` -> `cache_path` via `core/fsutil.py:replace_with_retry()` and record `stage="downloaded"` in `StateStore.local_inventory`.
4. **Pause vs. Cancel Semantics (`A3`):**
   - `pause()`: stops active transfer cleanly and **preserves** `.part` for later Range resume.
   - `cancel()`: stops active transfer cleanly and **deletes** `.part` and any temp files.
5. **Dual-Directory Dry-Run Preflight:**
   - Given selected entries and `stop_at` stage, compute total files, total bytes, verified cached bytes, new download bytes, and required free space on **BOTH** `cache_dir` and `workspace_dir` (via `nearest_existing_ancestor()` + `free_disk_bytes()`), applying expansion multipliers (`download=1.15x`, `extract=4.0x`, `convert=5.0x`). Flag clear warnings if either drive lacks sufficient headroom.

### 1.2 `src/kyouka/pipeline/_unity_env.py`, `unity_ops.py` & `subtitle_ops.py`
1. **`_unity_env.py`:**
   - Single helper `configure_unitypy()` importing `UnityPy` and setting `UnityPy.config.FALLBACK_UNITY_VERSION = "6000.0.58f2"`. Every `UnityPy` caller invokes `configure_unitypy()` first.
2. **Unity 6 (`UnityPy 1.25.0`) Binary Read Contract (`B4` — MANDATORY):**
   - For `TextAsset`, extract script field (`m_Script`, fallback `script`/`text`) and ALWAYS convert string payloads via `val.encode("utf-8", "surrogateescape") if isinstance(val, str) else bytes(val)` — NEVER plain `.encode("utf-8")` (binary ADV scripts contain non-UTF-8 obfuscated bytes stored as lone surrogates in UnityPy 1.25).
   - Read object names via `getattr(data, "m_Name", "") or ""` (not deprecated `.name`).
   - Access container path defensively via `getattr(obj, "container", None) or (getattr(data, "container", None) if hasattr(data, "container") else None)`.
3. **Deterministic Output Namespacing & Windows-Safe Filenames:**
   - Workspace layout: `workspace/{extracted,converted}/{pool}/{logical_path_without_ext}/{md5_hash[:8]}/` (prevents `MODIFIED` versions from colliding or overwriting prior outputs).
   - Extracted object filenames: `<sanitize_windows_filename(m_Name)>__<path_id>.<ext>` (guarding Windows reserved device names `CON`/`PRN`/`AUX`/`NUL`/`COM1..9`/`LPT1..9` and clamping total output path length `<= 240` characters by hashing/truncating stem safely).
4. **`unity_ops.py`:**
   - `extract_bundle(cache_path: str, out_dir: str, asset_class: str)` (plain picklable primitive args/return dict for `ProcessPoolExecutor`):
     - `story` / `text`: extract raw `TextAsset` payload (`.bytes` / `.txt`) + `.meta.json`.
     - `subtitle`: extract raw `MonoBehaviour` dump via `subtitle_ops.py`.
     - `texture`: extract `Texture2D` / `Sprite` directly to lossless `.png` via `Pillow` + `.meta.json` (`m_Name`, `path_id`, format, width, height).
   - `convert_extracted(...)`:
     - `story`: decode raw `TextAsset` bytes using pure `kyouka.pipeline.story_codec` (`parse_story` -> `decode_arg` -> `story_to_text`) into readable UTF-8 `.txt` datamine artifact.
     - `subtitle`: format `MonoBehaviour` `recordList` into structured `.subtitle.json` (`startTime`, `endTime`, `text`).
     - `texture`: no-op passthrough (PNG already produced in `extract` stage).
5. **`subtitle_ops.py`:**
   - Defensive parser for `MonoBehaviour` `recordList` (returns clean empty/error status if absent; thoroughly covered by synthetic fixtures since Phase 0b observed 0 live subtitle rows).

### 1.3 `src/kyouka/pipeline/runner.py` (`class PipelineRunner` + Crash Isolation)
1. **Explicit Class Name:** Expose `class PipelineRunner` orchestrating `stop_at = "download" | "extract" | "convert"` + `keep_raw_originals` (default `True`), supporting both online runs (`download -> extract -> convert`) and **offline reprocessing** (`reprocess_local()` starting directly from `data/cache/{pool}/{md5_hash}` without touching the network).
2. **`ProcessPoolExecutor` Isolation & `BrokenProcessPool` Attribution:**
   - Cap worker processes at `min(config.pipeline.max_workers, 4)` (Windows `spawn` compatible; also support `use_process_pool=False` single-process fallback setting).
   - Pass ONLY plain picklable primitives (`str`, `int`, `dict`) into worker functions; the parent process performs ALL `StateStore` (`local_inventory`) writes.
   - **Crash Attribution Protocol:** If a native decoder crashes and raises `concurrent.futures.process.BrokenProcessPool`, shut down the broken pool and replay all unfinished items from that batch **one-by-one** in throwaway 1-worker `ProcessPoolExecutor(max_workers=1)` instances so ONLY the truly crashing bundle is recorded as `FAILED` while healthy siblings complete cleanly.

### 1.4 `src/kyouka/pipeline/handoff.py` (`D1` — Misora-Editor RAW Handoff)
- Export unmodified RAW `.unity3d` bundles ONLY (`C1`, `C2`, `D1`).
- Stage copy to `handoff_dir / f".{cdn_basename}.{uuid4().hex}.tmp"` (same directory as destination) -> verify size/MD5 -> promote via `core/fsutil.py:replace_with_retry()` to `handoff_dir / Path(logical_path).name`.
- Reject non-`.unity3d` inputs clearly; implement ZERO renaming or BepInEx redirection rules.

---

## 2. Mandatory Automated Tests (`tests/test_phase3_*.py`)

1. `test_phase3_downloader.py`: Local HTTP test server verifying 2-hash URL (`col2`) + MD5 (`col1`) check, `Accept-Encoding: identity`, in-flight `(pool, md5_hash)` deduplication (only 1 HTTP request for 2 concurrent callers), same-size corrupted cache file triggering re-download, HTTP `Range` resume, resumed MD5 mismatch auto-retrying once from byte `0`, non-retryable `403`/`404`/`410`, `pause()` preserving `.part` vs `cancel()` deleting `.part`, and dual-directory disk preflight math.
2. `test_phase3_pipeline.py`:
   - End-to-end stop-stage transitions (`download`, `extract`, `convert`) and offline reprocessing with zero network calls.
   - Unity 6 `TextAsset.m_Script` `surrogateescape` binary extraction test (mocked `TextAsset` whose `m_Script` contains lone surrogates `\udc80..\udcff` round-trips byte-exact to `story_codec`).
   - Output namespacing (`md5_hash[:8]`) preventing overwrite when a `MODIFIED` bundle arrives.
   - Windows-safe filename sanitizer (`CON`, `NUL`, illegal chars, `<= 240` char clamp).
   - Synthetic `subtitle_ops.py` `recordList` test.
   - **`BrokenProcessPool` Crash Attribution Test:** Submit a batch of 3 jobs where 1 job executes a module-level worker function calling `os._exit(1)` and 2 jobs succeed; assert ONLY the crashing job is marked `FAILED` and both healthy siblings succeed.
3. `test_phase3_handoff.py`: Verifies `D1` exact CDN basename preserved, byte-identical raw `.unity3d`, same-dir `.tmp` staging, zero rename/redirection, and rejection of non-`.unity3d` inputs.

---

## 3. Phase 3 Exit Gates & Report (`G8`)

- Run `py -3.12 -m pytest -v` (all Phase 1–3 tests green, including `os._exit(1)` `BrokenProcessPool` replay test).
- Confirm `03_` §4 dependency boundaries (`pipeline/` may import `core/` and `cdn/`, never `db/`, `delta/`, or `ui/`).
- Output standardized `G8` Exit Report (including Section 6 Public Interface Summary) and STOP before Phase 4.



## v1.4 Pipeline Contracts (Override Any Conflicting Earlier Text)

- Remove workspace/raw from the directory layout. data/cache/<pool>/<md5_hash> is the only raw storage.
- local_inventory.output_path stores the stage output DIRECTORY relative to workspace_dir with POSIX separators, never an absolute path or a single file path. Phase 5A reindex resolves pool/logical_path/full md5 by joining output_path to inventory; never infer full MD5 from md5[:8].
- All local_inventory inserts use ON CONFLICT(pool,logical_path,md5_hash,stage) DO UPDATE for url_hash, cache_path, output_path and updated_at.
- Export both Sprite and Texture2D objects with explicit object-type filename suffixes and meta.json entries. They are not interchangeable and must not be silently deduplicated. A bundle with no object of the requested class returns status=empty.
- For an existing .part whose size >= expected size, verify size and MD5; on mismatch delete and restart from byte zero. ENOSPC is terminal with a clear error.
- Record terminal 403/404/410 as unavailable (stage='unavailable' with reason in result/log), not as a decoder failure. Retry only through explicit retry/force or when asset hash changes.
- If keep_raw_originals=False, prune the cache only after requested processing succeeds and no handoff is pending. Handoff always reads verified raw cache before pruning; if a later handoff needs a pruned file, re-download and verify it first. stop_at=download means raw cache is the requested output and must remain.
- BrokenProcessPool replay tracks completed_keys as futures finish. After a broken pool, replay every item not in completed_keys one-by-one; do not replay successful siblings.
- Lazy-import UnityPy inside worker functions after configure_unitypy(); importing CLI/help or the parent process must not eagerly load UnityPy.
- Do not add timeouts using private ProcessPoolExecutor APIs or pretend a hung native decoder can be safely interrupted. Document the limitation instead of introducing fragile cancellation code.
- Test output directory round-trip, inventory idempotence, pruning/handoff ordering, both Sprite and Texture2D, empty extraction, full-size corrupt .part, terminal HTTP status, and crash replay.

- Manual retry of a terminal 403/404/410 removes that item's unavailable inventory sentinel before enqueue. A changed hash is a new inventory identity. If raw cache was pruned, offline reprocess reports missing raw data; it does not fabricate success.