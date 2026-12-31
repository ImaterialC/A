# Bulk Release Bundle Download (`PriconneTL_<tag>.zip`) & Indexed Story Container Plan

- **Date:** 2026-12-31 (WIB)
- **Target Repo:** `ImaterialC/Eris` (`main@b462276c418e3cd3d3fd7de0138ba19c55492634`)
- **Upstream Release Source:** `ImaterialC/PriconneRe-TL` (`releases/latest` → `PriconneTL_<tag>.zip`, 32-bit Original)
- **Owner Policy:** **NO Lean / stripped mode.** Eris always delivers full content (Full Stories + full texture/UI localization). Optimize delivery speed and on-device file count without cutting content.

---

## 1. Vision & Goals

1. **Eliminate slow 3,500+ sequential 1-by-1 HTTP downloads on fresh installs:** When a user needs to download a large batch of textures (`> 1,000` missing files), pull the single official 32-bit release archive `PriconneTL_<tag>.zip` from `ImaterialC/PriconneRe-TL` (zero extra `Pack CI` burden, zero GitHub API quota), seed `textures/Cache/<sha256>.png` by verified SHA-256, then top up only the small post-release delta concurrently.
2. **Give clear user choice at the `> 1,000` threshold:** Auto-enable release bundle mode on first install (`default = true`), expose it as an explicit toggle, and show a confirmation pop-up whenever `missingCount > 1,000` so the user knows the exact file count, size, and can pick **Release Bundle ZIP + Delta** or **Parallel Per-File**.
3. **Eliminate the ~2,367+ loose `stories/*.json` files on Android storage without removing Full Stories:** Consolidate individual `stories/<xx>/<xxxx>/storytimeline_<id>.json` files into a single O(1) indexed container (`stories/timelines.pack` or equivalent compact indexed blob) while keeping all `2,367` `story_bundles/android/` intact and keeping legacy loose `stories/*.json` fallback readable.

---

## 2. Part A — Bulk Texture Download via `PriconneTL_<tag>.zip` + Parallel Delta (`patcher-core` + `patcher/app`)

### 2.1 Zero-API-Quota Release Resolution (`PriconneReleaseArchive.kt`)

- Resolve the latest release tag of `upstream_repo` (default `ImaterialC/PriconneRe-TL`) **without `api.github.com`** (avoiding 60 req/hr CGNAT HTTP 403):
  1. Perform a `HEAD`/`GET` (no-follow or capture final redirect URL) to `https://github.com/<owner>/<repo>/releases/latest`.
  2. Extract `<tag>` from the redirected `/releases/tag/<tag>` URL (validate strict `[A-Za-z0-9._-]+`).
  3. Construct the 32-bit Original archive URL:
     `https://github.com/<owner>/<repo>/releases/download/<tag>/PriconneTL_<tag>.zip`
     - **CRITICAL:** Never use `PriconneTL_<tag>_compressed.zip` (8-bit `pngquant` re-encodes PNGs, so SHA-256 will not match `textures-index.scoped.json`).
  4. Issue a lightweight `HEAD` request to obtain `Content-Length` (for pre-flight disk-space check & pop-up size display). If unavailable or HTTP 404 (e.g. third-party language pack repo without `PriconneTL_<tag>.zip`), gracefully disable the bundle option and fall back to parallel per-file downloads.

### 2.2 Streaming Download, Content-Verified Extraction & Delta Top-Up (`TextureSync.kt`)

1. **Compute missing set first:** Inspect `textures-index.scoped.json` (or legacy `textures-index.json`) against existing `textures/Cache/<sha256>.png` entries to obtain the exact `missing: List<Asset>` list and `missingBytes`.
2. **Pre-flight free-space guard (for Bundle mode):** Check `cacheDir.usableSpace` (and destination storage usable space) against `archiveSize + safetyMargin` (e.g., `archiveSize + 150 MB`). If space is insufficient, warn the user clearly in the pop-up and recommend **Parallel Per-File**.
3. **Download & seed from `PriconneTL_<tag>.zip`:**
   - Stream download `PriconneTL_<tag>.zip` to `<cacheDir>/texture_sync/priconne-release-<tag>.zip.part` → atomic rename, with byte-level `DualProgressCard` progress (`Stage 1/3: Downloading PriconneTL_<tag>.zip`).
   - Build lookup maps from `missing`:
     - Primary map by expected `(sizeBytes)` → candidate `Set<Asset>` (fast pre-filter so we never hash non-matching sizes or non-image files!).
     - Scan ZIP entries matching `.png`/`.jpg`/`.jpeg` under `BepInEx/Translation/` (ignoring `ForAMD/`, DLLs, Text, Windows `RedirectedResources/`, etc.).
     - For any image entry whose uncompressed `entry.size` matches a needed asset size, stream-compute SHA-256 into a temp file; if `(size, sha256)` matches a needed `Asset` in `missing`, atomically publish to `textures/Cache/<sha256>.png` (supporting both direct `ANDROID_MEDIA` and SAF `ProviderMirror.publishTexture`) and remove from `remaining`.
     - **Why match by `(size, sha256)` instead of path:** Even if a texture was moved/renamed between the release tag (`20261227`) and the latest commit (`89d714ca`), content-addressed SHA-256 matching still recovers it 100% deterministically and safely!
   - Delete `priconne-release-<tag>.zip` immediately in `finally` to reclaim storage.
4. **Parallel Delta Top-Up (`remaining`):**
   - For any assets still in `remaining` (e.g., textures added/edited after tag `20261227`) OR whenever `missing.size <= 1_000` OR user chose Per-File mode:
   - Replace the current single-threaded serial loop in `TextureSync.sync()` with a bounded **4–6 worker parallel downloader** using a shared HTTP/2 `OkHttpClient` (keep-alive connection pooling to `raw.githubusercontent.com`), writing each verified file atomically and throttling progress callbacks cleanly.
   - Keep `Sync UI Atlases` fast & lightweight (always small count → parallel per-file).

### 2.3 Settings Toggle & `> 1,000 Files` Confirmation Pop-Up (`AppPreferences.kt`, `HomeScreen.kt`, `ErisAppViewModel.kt`)

- **Persistent preference (`AppPreferences.kt`):**
  - `useReleaseBundleForBulkTextures: Boolean` — **default `true` (Auto-ON for first install)**.
  - Exposed in **`Home → Texture downloads`** as a toggle:
    `"Use PriconneRe-TL release bundle for bulk downloads (> 1,000 files)"`.
- **Confirmation pop-up when `missingCount > 1_000`:**
  - Triggered whenever a user initiates `Download all textures offline` (or bulk sync) and `missingCount > 1_000`.
  - Shows:
    - Exact missing count & total size (e.g., `3,580 texture files missing · ~260 MB`),
    - Detected upstream release archive (`PriconneTL_<tag>.zip`, actual `Content-Length` if available),
    - An in-dialog checkbox/toggle reflecting `useReleaseBundleForBulkTextures` (so the user can toggle the default right there).
  - Actions:
    1. **Download Release Bundle + Delta *(Recommended)*** — downloads `PriconneTL_<tag>.zip`, extracts matching SHA-256 textures, deletes the ZIP, then fetches any remaining delta files in parallel.
    2. **Download Per-File (Parallel)** — skips the release ZIP and downloads missing files directly with 4–6 parallel HTTP/2 workers (lower peak temp storage, resumable per file).
    3. **Cancel** — aborts without changing files.
  - When `missingCount <= 1_000`: skip the pop-up and run parallel per-file delta directly.

---

## 3. Part B — Single Indexed Story Timeline Container (Zero Content Reduction)

To reduce the ~2,367+ loose `stories/<xx>/<xxxx>/storytimeline_<id>.json` files inside `core.zip` and Android storage **without introducing any Lean mode or removing any story content**:

### 3.1 Compiler (`compiler/eris_compiler/builders/stories.py`, `packager.py`, `validator.py`)

- Emit a single deterministic binary/indexed container file **`stories/timelines.pack`** alongside `stories/index.json` (or self-contained header + offset table + compact UTF-8 JSON records):
  - Proposed minimal, zero-dependency format (`ERISST01`, little-endian):
    - Header: 8-byte magic `"ERISST01"`, `uint32 version = 1`, `uint32 count`.
    - Index table (`count` sorted entries by `int32 story_id`): `(int32 story_id, uint32 offset, uint32 length)` — enables O(log N) binary search with zero full-file parse.
    - Payload section: concatenated compact UTF-8 JSON bytes of each `storytimeline_<id>.json` (exact same JSON schema: `story_id`, `title`, `text_block_list` with `name`, `text`, `trans_name`, `trans_text`, `choice_data_list`).
  - Keep `stories/index.json` (mapping `story_id -> "timelines.pack"` or kept minimal/compatible, or keep `validator.py` + `PackInstaller` verifying `timelines.pack` SHA-256 cleanly) and keep **all 2,367 `story_bundles/android/*.unity3d`** untouched.
  - Verify compatibility with older `liberis.so` readers before dropping loose `stories/<xx>/<xxxx>/*.json`: either roll out C++ reader support first (one release ahead) or verify `min_runtime_version` so older runtimes never lose story timelines.

### 3.2 Runtime (`runtime/src/data/translation_store.{h,cpp}`)

- In `TranslationStore::IndexStoriesDirectory()` & `LoadStoryTimeline(int32_t storyId)`:
  - If `stories/timelines.pack` exists, validate magic/bounds and load only the lightweight `(story_id, offset, length)` index table (~28 KB for 2,400 stories).
  - On `LoadStoryTimeline(id)`, `seekg` + read only `length` bytes for that single story and pass directly into existing `ParseStoryTimelineJson(...)` — O(1) I/O, zero directory walk, 2,367 fewer files on FUSE/SAF!
  - Retain existing loose `stories/index.json` + `storytimeline_<id>.json` fallback for older packs.

---

## 4. Target Files

- **Part A (Bulk Release Bundle + Parallel Sync — immediate win, zero runtime change):**
  - `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/pack/PriconneReleaseArchive.kt` *(new)*
  - `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/pack/TextureSync.kt`
  - `patcher/game-bridge/src/main/java/dev/imaterial/cornelia/eris/bridge/TextureDownload.java` *(optional shared OkHttp/keep-alive reuse if kept separate from game DEX)*
  - `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/data/AppPreferences.kt`
  - `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/storage/StorageAccessManager.kt`
  - `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/ErisAppViewModel.kt`
  - `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/screens/HomeScreen.kt`
  - `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/components/BulkTextureDownloadDialog.kt` *(new)*
- **Part B (Single Indexed Story Container — cuts ~2,367 loose JSON files while preserving 100% Full Stories):**
  - `compiler/eris_compiler/builders/stories.py`, `compiler/eris_compiler/validator.py`, `compiler/eris_compiler/packager.py`
  - `runtime/src/data/translation_store.{h,cpp}`
  - `compiler/tests/test_story_and_textures.py`, `runtime/tests/test_translation_store.cpp`

---

## 5. Verification Criteria

1. **Unit Tests:**
   - `:patcher-core:test :app:testDebugUnitTest`: release tag redirect parsing, rejecting `_compressed.zip`, content-SHA-256 matching across moved/renamed ZIP paths, `> 1,000` vs `<= 1,000` threshold routing, parallel worker error/cancellation handling, and free-space guard.
   - `pytest compiler/tests -v` & CTest `test_translation_store`: `stories/timelines.pack` round-trip, bounds/corrupt header rejection, and loose JSON fallback.
2. **Real Device Check (MuMu `#0`):**
   - Clear `textures/Cache/`, tap `Download all textures offline`: confirm pop-up triggers (`> 1,000` files) with `Use release bundle` ON by default, downloads `PriconneTL_<tag>.zip`, seeds >95% of textures from the single ZIP, deletes the temp ZIP, and finishes remaining delta rapidly in parallel.
   - Confirm zero Lean mode options exist and Full Stories + all textures remain 100% intact.
