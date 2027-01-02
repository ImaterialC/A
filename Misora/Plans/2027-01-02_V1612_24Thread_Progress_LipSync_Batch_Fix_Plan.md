# Misora v1.6.12 — 24-Thread Multi-CPU Parsing, Static CLI Progress, Full LipSync Partial-JP Detection & Batch Repair Plan

- **Date:** 2027-01-02
- **Target Repo:** `ImaterialC/Misora-Editor` (`main @ e3fd2cee` -> `v1.6.12`)
- **Status:** `AWAITING OWNER APPROVAL` — zero source code modified in `D:\Misora-Editor`.

---

## 1. Root-Cause Verification (Directly Proven on Live Code & Owner's 24-Thread Machine)

| # | User-Reported Issue | Verified Root Cause in Live Code |
|---|---|---|
| **1** | **CLI loading animation drops downward onto new lines instead of staying static on 1 line** | Three compounding bugs: (a) `core/story_progress.py:42-48,151-158` clamps using `len(text)` instead of visual terminal column width (`█`/`░`/`⠋`/`·`/`…` can render 2 columns wide on Windows ConHost/CJK locales), and `pad = _last_len - len(line)` can exceed resized width -> terminal auto-wraps so `\r` only returns to the wrapped line; (b) control chars (`\r`/`\n`) in `detail`/`label` are not stripped; (c) `core/bundle_io.py:44` looks up `UnityPy.config.UnityVersionFallbackWarning` (wrong attribute — warning still prints to `stderr` mid-progress bar, breaking the line downward!). |
| **2** | **`Collecting ADV (6,664)` takes 15+ min (`ETA 15:07`) & parsers don't use 24 threads** | (a) `core/story_parallel.py:21,49` hard-caps `DEFAULT_CPU_CAP = 16` and subtracts `cpus - 2`, while `story_workflow.py:858,944`, `story_config.py:1031`, `story_dispatch.py:940,1088,1097`, `search_engine.py:52`, and `xuat_index.py:659` hard-cap at **`8`**; (b) `story_workflow.py:941` (`Validating job`) runs pure-Python CPU-bound `replay()` on a **GIL-bound `ThreadPoolExecutor`** (~1 core!) AND has an **$O(N^2)$** `arc_overview` loop at line 885 (`6,664 × 6,664 ≈ 44M` iterations!); (c) `installed_bundles.py:538` (`Audit.parallel`) runs UnityPy parsing in `ThreadPoolExecutor` instead of `ProcessPoolExecutor` even though `story_parallel.py` already has `parallel_process_map`! |
| **3** | **38 + 1 of 44 partial-JP LipSync bundles not detected as `UNTRANSLATED_JP`** | Live read-only scan of all `222` installed LipSync files proved **44** contain JP rows: **38/38** in `Legacy_Global\lipsync_love_Partial\` have `local.layout == jp.layout` (100% structurally identical to JP CDN!), yet `classify_provenance()` marked them `GLOBAL_DERIVATIVE` and `repair_plan.py:223` forced `global_reference.baseline()` -> threw `"Set MISORA_GLOBAL_LIPSYNCOTHERS..."` -> dumped all 38 into `Review`! Plus `lipsync_love_1033` failed `preview_merge()` only due to a timing-metadata diff on row 11 even though `Base L` in-place JP-row editing preserves all timings safely. |
| **4** | **Forced 1-by-1 picking for duplicates & review repairs** | `core/repair_duplicates.py:81-97` only offered batch resolution for `Auto/Misora vs Legacy_Global`. The owner's real duplicate pairs were `Legacy_Global\lipsync_love` vs `Legacy_Global\lipsync_love_Partial`, so all 48 pairs fell into `AMBIGUOUS` (1-by-1 only!). `_review_unresolved_cli` also lacked batch actions. |
| **5** | **Commit loops infinitely & file doesn't become `.bak`** | (a) `_installed_action()` for `protected=True` files only offered `Compare with JP` / `Keep installed` (writing nothing) then looped back to the same `Review Unresolved Issues` list; (b) `RULES` bumped from `"global-repair-3.1"` to `"global-repair-3.2"` broke verification of existing `3.1` journals (`movie_210200501.json` -> `"Inputs changed. Recheck integrity."` loop); (c) `.bak` files are saved in `D:\Misora-Editor\backups\` (outside `RedirectedResources` so `PrincessRedirector` never loads them), not renamed in-place — but the CLI didn't print the exact `.bak` path clearly. |
| **6** | **Option 7 missing interactive Browse / Search / Regional / Audio views** | v1.6.11 removed interactive **Find/Search by path or ID**, **Compare regional differences**, and **Audio diagnostics** from the Option 7 hub menu. |

---

## 2. Proposed Changes (6 Concrete Pillars)

### Pillar 1 — Static 1-Line CLI Progress Bar & Warning Suppression
- **`core/story_progress.py`**:
  - Add `_enable_windows_vt()` (enables `ENABLE_VIRTUAL_TERMINAL_PROCESSING` on Windows `stderr` TTY when supported) so each redraw emits `\r\x1b[2K` + single-line payload (never leaving trailing wrap artifacts even if the terminal shrinks!).
  - Add `_sanitize_inline(text)` stripping `\r`, `\n`, `\t`.
  - Add `_display_width(text)` + `_clamp_display_width(text, max_cols)` using `unicodedata.east_asian_width()` (counting `W`/`F` as 2 columns, plus treating `A` ambiguously wide chars as 2 columns on legacy non-WT Windows ConHost or using safe single-width ASCII `[####----]` when CJK codepage is active) and clamping strictly to `max(20, terminal_width - 2)` so a single progress draw can **NEVER** wrap onto a second line!
  - Apply the same strict single-line clamp + `\x1b[2K` clear to both `ProgressBar` and `Spinner`.
- **`core/bundle_io.py`**:
  - Fix `UnityVersionFallbackWarning` suppression: filter `warnings.filterwarnings("ignore", message=r".*No valid Unity version found.*")` AND check `UnityPy.exceptions` / `UnityPy.files.BundleFile` / `UnityPy.files.SerializedFile` so UnityPy NEVER prints mid-progress warnings to `stderr` (in main process AND spawned worker processes!).

### Pillar 2 — True 24-Thread Multi-CPU Parallelism Across ALL Parsing & Validation Paths
- **`core/story_parallel.py`**:
  - Raise `DEFAULT_CPU_CAP = 24` and change `default_cpu_workers(0)` to return `min(cap, cpus)` (full **24 workers** on a 24-thread CPU!).
  - Add top-level picklable **`init_validate_worker`** + **`validate_episode_worker`** for `story_workflow.prepare()` (`Validating job`):
    - Loads glossary once per worker process.
    - Receives precomputed `arc_overview` list ($O(N)$ instead of $O(N^2)$!).
    - Compares raw packet bytes directly (skipping redundant `json.dumps(json.loads(...))`).
    - Runs across **24 real CPU processes** via `parallel_process_map` -> `Validating job (6,664)` drops from **~15 minutes** to **~5–15 seconds**!
  - Add top-level picklable **`parse_integrity_bundle_worker`** (suppressing `UnityVersionFallbackWarning` inside child workers) that opens installed `.unity3d` + CDN `.unity3d` in **24 real CPU processes** and returns picklable `(view, original, raw_size, sha, error, invalid_container, cdn_warning)` for `bundle_integrity.check_integrity_with_views()` and `translation_inspector.inspect_translations()` (with automatic fallback to `ThreadPoolExecutor` when monkey-patched in unit tests or `< 8` items!).
- **Remove ALL `min(8, cpu_workers)` caps & raise Search/XUAT caps to 24:**
  - `core/story_workflow.py`: lines `858` (`Finalizing packets`) & `941` (`Validating job` -> `parallel_process_map` with 24 workers + precomputed `arc_index`).
  - `core/story_config.py:1031`, `core/story_dispatch.py:940,1088,1097`: use full `cpu_workers` (24).
  - `core/search_engine.py:52`: `MAX_SEARCH_WORKERS = 24`.
  - `core/xuat_index.py:659`: `MAX_XUAT_WORKERS = 24`.
  - `core/installed_bundles.py:406-409`: `Audit.workers` defaults to `default_cpu_workers()` (24).

### Pillar 3 — Detect ALL 44/44 Partial-JP LipSync Bundles (`Base L` In-Place JP Translation)
- **`core/repair_plan.py`**:
  - When `provenance == PROVENANCE_GLOBAL_DERIVATIVE` (e.g., `Legacy_Global\lipsync_love_Partial\`) AND `d.jp is not None` AND `d.local.layout == d.jp.layout` AND `global_reference.baseline()` is unavailable (`MISORA_GLOBAL_*` unset):
    - Do **NOT** fail into `Review`! Route through safe **`Base L`** (`d.expected = local`, `_select_parts(d)`) so only untouched JP CDN rows are queued while 100% of existing English lines stay untouched.
  - For **`LIPSYNC`** files where `len(d.local.slots) == len(d.jp.slots)` and every JP slot's `(key, text)` matches `d.jp` verbatim (like `lipsyncothers_lipsync_love_1033.unity3d` where only 1 row's LipSync timing metadata differs from JP CDN):
    - Allow safe **`Base L`** in-place JP-row translation (editing ONLY the `lines` text field on the installed bundle without touching any animation timings!).
  - Result: **44 / 44 (`100%`)** partial-JP LipSync bundles move out of `Review` into **Tier 2 · `Queue Untranslated JP`** (1-click batch!).
- **`core/repair_state.py`**:
  - Accept `r["rules"] in {"global-repair-3.1", RULES}` in `verify()` and `exclusions()` (upgrading `r["rules"] = RULES` on save) so existing `3.1` journals (`movie_210200501.json`) never loop with `"Inputs changed. Recheck integrity."`.
  - Allow `Base L` verification on `GLOBAL_DERIVATIVE` / `LIPSYNC` files without requiring `MISORA_GLOBAL_*`.

### Pillar 4 — Dynamic Folder-Pair Batch Duplicate Resolution & Batch Review Actions
- **`core/repair_duplicates.py`**:
  - Add `PATTERN_FOLDER_PAIR = "FOLDER_PAIR"` + `folder_pair: tuple[str, str] = ()` on `DuplicateGroup`: ANY 2-copy readable duplicate pair across two distinct parent folders (e.g., `Legacy_Global/lipsync_love` vs `Legacy_Global/lipsync_love_Partial`, `Auto/Misora` vs `Legacy_Global`, etc.) gets grouped by `(folder_A, folder_B)`!
  - Only truly broken/3+-copy/same-folder conflicts stay in `PATTERN_AMBIGUOUS`.
- **`core/story_launcher.py` & `ui/dialogs/bundle_audit_common.py`**:
  - `_resolve_duplicates_cli()` & Desktop `_resolve_duplicates()` dynamically group by `folder_pair` and offer **1-click Batch** (*Keep all in Folder A & archive Folder B to `.bak`* / *Keep all in Folder B & archive Folder A to `.bak`* / *Inspect pair-by-pair*) for **EVERY** folder pair!
  - Print the exact backup path (`Backup saved: D:\Misora-Editor\backups\...`) for every archived/backed-up file.

### Pillar 5 — Eliminate Commit Loops & Restore Missing Option 7 Features
- **`core/story_launcher.py`**:
  - `_installed_action()`:
    - Return `(next_action, mutated: bool)` so `_review_unresolved_cli()` NEVER loops/rescans when the user selects `Keep installed` or cancels!
    - For `protected=True` files with defects (`CONTENT_WARNING`, `MISSING_CONTENT`, `REVIEW`): offer explicit **`Backup & Quarantine for Re-translation`** (writing verified `.bak` to `backups/` and printing its exact path!) instead of trapping the user in `Compare with JP / Keep installed`.
  - `_review_unresolved_cli()`: add batch options per review group (`Sync All Missing CDN`, `Quarantine All in Group (.bak)`, or `Inspect 1-by-1`).
  - `_integrity_hub_cli()`: restore **`Browse / Search Any File (ID, Path, Regional, Audio)`** directly in the hub menu (paginated search across all scanned files, including `REGIONAL_DIFFERENCE` compare & `AUDIO_UNVERIFIED` diagnostics on demand!).

### Pillar 6 — Version & Verification (`v1.6.12`)
- Bump `__init__.py` to `"1.6.12"`, update focused tests (`tests/test_integrity_global_repair_redesign.py` + `tests/test_story_cli_resilience_and_ui.py`), and verify empirically on:
  1. **Live TTY Progress Bar test:** confirm `ProgressBar` & `Spinner` output 0 embedded `\n`, stay strictly `<= cols - 2` display columns, and 0 `UnityVersionFallbackWarning` lines leak to `stderr`.
  2. **24-Thread Benchmark on Owner's Real Data (Read-Only, `%TEMP%`):**
     - Measure `check_integrity_with_views` on 2,965+ files with 24 processes vs previous `71.44s` single-GIL thread time.
     - Verify `44/44` partial-JP LipSync bundles are detected in `UNTRANSLATED_JP` (`0` stuck on `Set MISORA_GLOBAL_LIPSYNCOTHERS`).
     - Benchmark `prepare()` (`Validating job`) on a multi-thousand-episode run (or real `20261231-6ea385b499` read-only) confirming 24-process speedup from 15 min -> seconds!
  3. **Automated Tier 1 & Tier 2 suites** + `generate_symbol_index.py --check`.
