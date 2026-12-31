# Bulk Release Bundle Download (`PriconneTL_<tag>.zip`) & Containerized Core Assets Plan

- **Date:** 2026-12-31 (WIB)
- **Target Repo:** `ImaterialC/Eris` (`main@b462276c418e3cd3d3fd7de0138ba19c55492634`, post-PR #34)
- **Upstream Release Source:** `ImaterialC/PriconneRe-TL` (`releases/latest` → 32-bit Original `PriconneTL_<tag>.zip`, e.g., `20261227`, `569,048,384` bytes)
- **Non-Negotiable Owner Policy:** **NO Lean / stripped mode.** Eris always delivers 100% full content (all `2,367` Android story bundles + all story timelines + full texture/UI localization). Optimize download speed, reliability, and on-device file count strictly without cutting features or assets.

---

## 1. Grounded Diagnosis (Where the ~8,500+ Loose Files Actually Come From)

Inspection of `main@b462276c` (`PackInstaller.kt`, `StorageAccessManager.kt`, `TextureSync.kt`, `ProviderMirror.kt`, `stories.py`, `story_assets.cpp`) shows why fresh setup and texture sync feel heavy on Android FUSE/SAF:

| Category | Current On-Device Layout | File Count | Bottleneck Today |
|---|---|---:|---|
| **Text dictionaries** | `master.json`, `const_text.json`, `ui_paths.json`, `story.json`, `text_settings.json`, `ui_regex.json`, `unit_aliases.json` | 7 | Already consolidated — **NOT** the bottleneck. |
| **Story timelines (JSON)** | `stories/<xx>/<xxxx>/storytimeline_<id>.json` | ~2,367 | Extracted, hashed by `StorageAccessManager.verifyCore()`, and mirrored via SAF `ProviderMirror` one file at a time. |
| **Android story bundles** | `story_bundles/android/storydata_<id>.unity3d` | 2,367 | Extracted/hashed individually by `verifyCore()`, AND `IndexStoryAssets()` opens & SHA-256-hashes all 2,367 files at game startup. |
| **Redirect bundles** | `bundles/lipsyncothers_*.unity3d`, `storydata_movie_*.unity3d` | ~300+ | Loose files inside `core.zip` & FUSE/SAF. |
| **Cached textures** | `textures/Cache/<sha256>.png` | ~3,500+ | `TextureSync.sync()` currently downloads them **serially (1 thread, 1 HTTPS request at a time)** via `HttpURLConnection` to `raw.githubusercontent.com`. |

This plan attacks all bottlenecks in **three concrete, risk-isolated phases**:
- **Phase 1 (Patcher — Zero Runtime Risk):** Direct `PriconneTL_<tag>.zip` bulk seeding + `> 1,000` files pop-up + 5-worker parallel HTTP/2 delta sync.
- **Phase 2A (Compiler + Runtime — Low Risk, Pure C++ I/O):** Single indexed `stories/timelines.pack` container cutting ~2,367 loose JSON files to **1 file**.
- **Phase 2B (Feasibility Gate → Follow-Up):** Probe Unity 6000 Android `AssetBundle.LoadFromFile_Internal(path, 0, offset)` with non-zero 4 KB-aligned offsets on MuMu `#0` before consolidating the ~2,667 loose `.unity3d` bundles (`story_bundles/android/` + `bundles/`) into 2 pack containers.

---

## 2. Phase 1 — Bulk Texture Download via `PriconneTL_<tag>.zip` + Parallel Delta (`patcher-core`, `patcher/app`)

### 2.1 Zero-API-Quota Upstream Release Resolution (`PriconneReleaseArchive.kt`)

Resolve the upstream `PriconneRe-TL` release archive **without calling `api.github.com`** (avoiding 60 req/hr CGNAT HTTP 403):

1. Derive `<owner>/<repo>` strictly from the verified `upstream_repo` in `textures-index.scoped.json` (or legacy `textures-index.json`), validating `^[A-Za-z0-9_-]+/[A-Za-z0-9._-]+$`.
2. Send a lightweight `HEAD` (fallback `GET` with `Range: bytes=0-0` if a proxy rejects `HEAD`) with `followRedirects = false` to:
   `https://github.com/<owner>/<repo>/releases/latest`
3. Parse `Location` header for `/releases/tag/<tag>` where `<tag>` matches `^[A-Za-z0-9._-]+$`.
4. Build the **32-bit Original** asset URL:
   `https://github.com/<owner>/<repo>/releases/download/<tag>/PriconneTL_<tag>.zip`
   - **Hard exclusion:** NEVER fetch `PriconneTL_<tag>_compressed.zip` (8-bit `pngquant` alters PNG bytes, so SHA-256 will never match `textures-index.scoped.json`).
5. Follow redirects strictly on allowlisted HTTPS hosts (`github.com`, `objects.githubusercontent.com`, `release-assets.githubusercontent.com`, stripping any `Authorization` header across origins) with a `HEAD` request to retrieve `Content-Length` (reject if `<= 0` or `> 2 GiB`).
6. If the upstream repo has no `PriconneTL_<tag>.zip` (HTTP 404 or non-PriconneRe-TL language pack), return `Unavailable` cleanly so the UI falls back to **Parallel Per-File** without erroring.

### 2.2 Content-Addressed Extraction & Security Model (`TextureSync.kt`)

Treat `PriconneTL_<tag>.zip` strictly as an **untrusted speed-up cache**. Security and integrity come 100% from the checksum-pinned `(size_bytes, sha256)` rows in `textures-index.scoped.json`:

1. **Pre-scan missing assets (`inspectMissing`):**
   - Parse verified `textures-index.scoped.json` (or legacy `textures-index.json`), deduplicated by `sha256`.
   - Check `textures/Cache/<sha256>.png` (size + SHA-256 validity; corrupt or truncated cache files count as missing).
   - Output `MissingSummary(totalAssets, missingAssets, missingBytes)`.
2. **Pre-flight disk-space check (before downloading ~569 MB):**
   - On Android, `context.cacheDir` (`/data`) and `/sdcard/Android/media` share the same userdata partition.
   - Compute `requiredPeakBytes = archiveSizeBytes + missingBytes + 150 MiB` (for `ANDROID_MEDIA` / shared partition) or check both `cacheDir.usableSpace >= archiveSizeBytes + 150 MiB` and destination space.
   - If insufficient space, disable the Release Bundle button in the pop-up with an exact message (e.g., `"Needs ~850 MB free for ZIP bundle; 610 MB available. Use Parallel Per-File instead."`) rather than crashing mid-download with `ENOSPC`.
   - Add startup cleanup in `ErisAppViewModel.init` (mirroring `AppSelfUpdater.cleanupStaleUpdates`) to delete orphaned `cacheDir/texture_sync/priconne-release-*.zip*` from any previously killed process.
3. **Stage 1/3 — Streaming Download (`PriconneTL_<tag>.zip`):**
   - Stream to `<cacheDir>/texture_sync/priconne-release-<tag>.zip.part` with `OkHttpClient`, enforcing `bytesRead <= maxArchiveBytes` and `Content-Length` match if provided, then rename to `.zip`.
   - Report byte-level progress (`DualProgressCard`, conflated via `MutableStateFlow`).
4. **Stage 2/3 — Random-Access `ZipFile` Scan + `(size_bytes, sha256)` Seeding:**
   - **CRITICAL ZIP-PATH DETAIL:** `PriconneRe-TL/.github/workflows/release.yml` packs from `./src`, so ZIP entry names start with `BepInEx/Translation/en/...` (WITHOUT leading `src/`), whereas `textures-index.scoped.json` records `src/BepInEx/Translation/en/...`. **NEVER filter on `entry.name.startsWith("src/")`!**
   - Open with `java.util.zip.ZipFile` (NOT `ZipInputStream`) so Central Directory `entry.size` is always exact (`>= 0`).
   - Build `neededBySize: MutableMap<Long, MutableMap<String, Asset>>` from `missingAssets`.
   - Iterate `zip.entries()` once:
     - Skip directories (`entry.isDirectory`), skip if `entry.size !in neededBySize` (**O(1) skip with ZERO decompression** for all DLLs, `.txt`, `.unity3d`, `.json`, and non-matching PNGs!).
     - Normalize slashes & lowercase path; require extension `.png`/`.jpg`/`.jpeg` and reject `/foramd/` segments (never use `entry.name` to construct any output filesystem path — output is strictly `<sha256>.png`).
     - Stream-copy entry into a single reusable temp file in `cacheDir/texture_sync/` while computing SHA-256 and enforcing `bytesRead == entry.size` (ZIP-bomb protection).
     - Look up `digest` in `neededBySize[entry.size]`. On hit:
       - Atomically publish to `textures/Cache/<sha256>.png` (direct `renameTo` on `ANDROID_MEDIA`, or `ProviderMirror.publishTexture` on SAF).
       - Remove `sha256` from `remaining` and from `neededBySize[entry.size]` (removing empty buckets so duplicate copies inside the ZIP are never hashed twice).
       - Stop scanning early as soon as `remaining.isEmpty()`.
   - Delete `priconne-release-<tag>.zip` and temp files unconditionally in `finally`.
5. **Stage 3/3 — Bounded Parallel HTTP/2 Delta Sync (`remaining`):**
   - Runs for any files still in `remaining` after ZIP extraction (typically 0–50 post-release files), AND directly whenever `missingCount <= 1_000`, `Sync UI Atlases`, or user picks **Per-File (Parallel)**.
   - **Architecture & DEX constraint:** Keep `patcher/game-bridge/.../TextureDownload.java` zero-dependency (`HttpURLConnection`) for the tiny game DEX. Implement the parallel downloader inside `patcher-core` (`TextureSync.kt`) using `OkHttpClient` (HTTP/2 multiplexing + connection pool to `raw.githubusercontent.com`), reusing `TextureDownload.url()` and `TextureDownload.valid()` for identical URL/SHA validation!
   - **Concurrency & SAF thread-safety:**
     - Bounded pool of **5 workers** (`Dispatchers.IO.limitedParallelism(5)` or `Semaphore(5)`) download + SHA-256 verify into per-worker temp files in `cacheDir`.
     - **Serialize SAF publishing:** `ProviderMirror.publishTexture()` mutates `directories` and talks to `ContentResolver` — guard `publish` with a `Mutex` (or single writer) while downloads stay fully parallel! Direct `ANDROID_MEDIA` atomic renames per unique `<sha256>.png` are naturally conflict-free.
   - **Resilience:** Up to 2 retries with exponential backoff (500 ms → 1,500 ms) on transient I/O / HTTP 5xx / 429; fail fast on HTTP 404 or SHA mismatch; circuit-breaker after 15 consecutive network failures so offline/broken connections stop cleanly and report how many files succeeded vs remain (resumable on next tap because already-published files stay in `textures/Cache/`).

### 2.3 UX, Settings Toggle & `> 1,000` Files Confirmation Pop-Up (`patcher/app`)

- **Preference (`AppPreferences.kt`):**
  - `useReleaseBundleForBulkTextures: Boolean` — **default `true` (Auto-ON for first install)**.
- **Settings UI (`HomeScreen.kt` → `Texture downloads` card):**
  - Toggle: `"Use PriconneRe-TL release bundle for bulk downloads (> 1,000 files)"` (default ON), with short subtitle explaining that updates with `<= 1,000` files automatically download only changed files in parallel.
- **`BulkTextureDownloadDialog.kt` (triggered whenever `missingCount > 1_000`):**
  - Triggered after fast `inspectMissing()` pre-scan when tapping **`Download all textures offline`** (and `missingCount > 1_000`).
  - Displays:
    - Exact count & size: e.g. **`3,580 missing textures (264 MB)`**.
    - Release bundle status: e.g. **`PriconneTL_20261227.zip (569 MB)`** + free-space verdict (or `"Release bundle unavailable for this repository"`).
    - Inline checkbox bound to `useReleaseBundleForBulkTextures` (`"Use release bundle automatically for > 1,000 files"`).
  - Actions:
    1. **`Download Release Bundle + Delta`** (primary when bundle available & space sufficient; highlighted as fastest/most stable).
    2. **`Download Per-File (Parallel)`** (always available; shows `"Uses less temporary space, resumable per file"`).
    3. **`Cancel`**.
  - When `missingCount <= 1_000`: skip pop-up and run **Parallel Per-File** directly.
  - When `missingCount == 0`: show `"All textures are already cached offline."` immediately.

---

## 3. Phase 2A — Single Indexed Story Timeline Container (`stories/timelines.pack`)

Eliminates ~2,367 loose `stories/<xx>/<xxxx>/storytimeline_<id>.json` files from `core.zip`, `pack-checksums.core.json`, `StorageAccessManager.verifyCore()`, and SAF `ProviderMirror` — **while preserving 100% of Full Stories**.

### 3.1 Binary Container Specification (`stories/timelines.pack`)

Deterministic, zero-dependency, little-endian format (`ERISST01`):

```text
Offset  Size    Field
0       8       magic        = "ERISST01" (ASCII)
8       4       version      = 1 (uint32 LE)
12      4       count        = number of stories (uint32 LE, <= 100000)
16      4       flags        = 0 (uint32 LE, reserved)
20      4       reserved     = 0 (uint32 LE)
24      16*N    entries[N]   sorted strictly ascending by story_id:
                  +0  int32  story_id  (> 0, strictly increasing)
                  +4  uint32 length    (1 .. 16 MiB)
                  +8  uint64 offset    (>= 24 + 16*N, offset + length <= file_size)
24+16*N ...     payload      concatenated compact UTF-8 JSON bytes of each story timeline
```

- Every payload record keeps the **exact existing timeline JSON schema** (`story_id`, optional `title`, `text_block_list` with `name`, `text`, `trans_name`, `trans_text`, `choice_data_list`).
- Deterministic output: sorted by `story_id`, compact JSON (`ensure_ascii=False, separators=(",", ":")`), zero timestamps.

### 3.2 Runtime Reader (`runtime/src/data/translation_store.{h,cpp}`)

- In `TranslationStore::IndexStoriesDirectory(storiesDir)`:
  1. Check `stories/timelines.pack` first.
  2. Validate file size (`>= 24` and `<= 256 MiB`), header magic `"ERISST01"`, `version == 1`, `flags == 0`, `count <= 100000`, `24 + count * 16 <= fileSize`.
  3. Read the directory table in one sequential read (~38 KB for 2,400 stories), verifying strictly increasing positive `story_id` and `offset >= dataStart && length > 0 && length <= 16 MiB && offset <= fileSize - length` for every entry.
  4. Store `storyPackPath_` + `std::vector<StoryPackEntry> storyPackEntries_` and log `"[Store] Indexed %zu stories from stories/timelines.pack (lazy)."`.
  5. If `stories/timelines.pack` is absent, fall back to existing `stories/index.json` + loose JSON scan cleanly. If `stories/timelines.pack` is present but corrupt, log a clear warning and fall back to loose JSON if present (never crash).
- In `TranslationStore::HasStoryTimeline(storyId)` & `LoadStoryTimeline(storyId)`:
  - O(log N) `std::lower_bound` on `storyPackEntries_`.
  - Open `storyPackPath_` (`std::ios::binary`), `seekg(entry.offset)`, read exact `entry.length` bytes, pass directly into `ParseStoryTimelineJson(...)`.
  - `IndexedStoryCount()` returns `storyPackEntries_.size()` when pack mode is active.

### 3.3 Compiler, Validator & Zero-Breakage Rollout (`compiler/`, `pack-ci.yml`)

- **Compiler (`builders/stories.py`, `config.py`, `cli.py`, `packager.py`):**
  - Add `--story-timelines-format` (`loose` | `pack`, default `loose` in this PR until runtime `0.2.0` is verified on MuMu `#0`, OR `pack` once `min_runtime_version` is bumped).
  - In `pack` mode:
    - Write `stories/timelines.pack` (single file!) and omit the ~2,367 loose `stories/<xx>/<xxxx>/storytimeline_<id>.json` files.
    - Keep `stories/index.json` as `{}` or omit it cleanly ONLY when `capabilities.story_timelines_pack == true` and `validator.py` + `pack-ci.yml` + `PackInstaller` recognize it.
    - Emit `capabilities.story_timelines_pack = true`, `capabilities.story_timelines_sha256`, and `counts.stories = count`.
- **Validator (`validator.py`):**
  - Validate `stories/timelines.pack` magic, version, sorted IDs, byte bounds, JSON syntax, `trans_name`/`trans_text` contract, backreference guard, and `counts.stories == count`.
  - Keep existing loose `stories/index.json` validation working for `loose` packs.
- **Safe Rollout Order (Preventing Old-Client Story Loss):**
  1. **PR 1 (this implementation):** Ship Phase 1 (Bulk `PriconneTL_<tag>.zip` + Parallel Delta) + Phase 2A reader (`liberis.so` supports `stories/timelines.pack`) + Phase 2A compiler writer (`--story-timelines-format=pack` tested in CI & MuMu `#0`), keeping `pack-ci.yml` default at `loose` until verified live.
  2. **Switchover (1-line CI flip after MuMu `#0` green):** Bump `runtime/CMakeLists.txt` version (`0.1.0` → `0.2.0`) and `priconne-retl-en.json` `min_runtime_version: "0.2.0"` + `--story-timelines-format=pack` in `pack-ci.yml` so older Eris clients cleanly see `"Update Eris first"` instead of silently losing story timelines!

---

## 4. Phase 2B — Feasibility Gate for Unity3D Bundle Containers (`story_bundles/android/` + `bundles/`)

Even after Phase 2A cuts ~2,367 loose JSON files, `core.zip` still carries **2,367 loose `story_bundles/android/storydata_<id>.unity3d`** + **~300 loose `bundles/*.unity3d`**.

- **Technical opportunity:** `bundle_hook.cpp` hooks `AssetBundle.LoadFromFile_Internal(path, crc, offset)` and `LoadFromFileAsync_Internal(path, crc, offset)` — both natively take a `uint64_t offset`.
- **Mandatory gate before designing/implementing Phase 2B:** Do **NOT** combine `.unity3d` files in Phase 2A. Run a small isolated MuMu `#0` verification probe first (loading 1 real Android target-13 `storydata_*.unity3d` embedded at a 4,096-byte aligned non-zero `offset` inside a concatenated file via `LoadFromFile_Internal(path, 0, offset)` and `LoadFromFileAsync_Internal`).
  - **If Unity 6000.0.75f1 Android passes:** Follow up with `story_bundles/android/stories.abpack` + `bundles/redirect.abpack` (4 KB aligned offsets, 1 sequential SHA-256 verification on startup instead of 2,367 `open()/read()` syscalls) → shrinks total `core.zip` file count from **~5,050 files → ~20 files**.
  - **If Unity 6000 Android fails or ignores `offset`:** Keep loose `.unity3d` files and stop cleanly at Phase 2A.

---

## 5. Verification Plan

1. **JVM Unit Tests (`./gradlew :patcher-core:test :app:testDebugUnitTest`):**
   - `PriconneReleaseArchiveTest`: parses `/releases/latest` redirect to `PriconneTL_<tag>.zip`, rejects `_compressed.zip`, rejects untrusted hosts/invalid tags, handles 404 gracefully.
   - `TextureSyncTest`:
     - Seeds `textures/Cache/<sha256>.png` from a synthetic `PriconneTL_<tag>.zip` containing `BepInEx/Translation/en/...` (no `src/` prefix!), moved paths, `ForAMD/` decoy, wrong-SHA decoy of same size, and non-PNG clutter.
     - Verifies zero-decompression skip on mismatched sizes, duplicate-SHA single-write, temp ZIP cleanup on both success and failure.
     - Verifies 5-worker parallel delta download, transient retry, circuit-breaker on repeated failures, cancellation, and serialized SAF `publish` calls (asserting zero concurrent `publish` overlap).
     - Verifies `> 1,000` threshold triggers `BulkTextureDownloadDialog`, `<= 1,000` runs parallel delta directly, and insufficient free space disables bundle option cleanly.
2. **Python & C++ Tests (`pytest compiler/tests -v` & CTest `test_translation_store`):**
   - `stories/timelines.pack` round-trip (`build_stories(..., format="pack")` → `validate_pack` → `TranslationStore::IndexStoriesDirectory` → `LoadStoryTimeline` → `GetActiveStoryBlock`).
   - Corrupt magic, truncated directory, unsorted/duplicate `story_id`, out-of-bounds `offset + length`, oversized record (`> 16 MiB`), and clean fallback to loose `stories/index.json`.
3. **Live MuMu `#0` Verification:**
   - Clear `textures/Cache/`, tap `Download all textures offline`: confirm `BulkTextureDownloadDialog` pops up with `> 1,000` count & `Use release bundle` ON by default, downloads `PriconneTL_<tag>.zip`, seeds >95% of textures rapidly, deletes temp ZIP, tops up remaining delta in parallel, and passes cold gameplay check.
   - Install a test `timelines.pack` build on MuMu `#0`: confirm `[Store] Indexed ... stories from stories/timelines.pack (lazy)`, open a story timeline + verify `verifyCore()` speed improvement.
