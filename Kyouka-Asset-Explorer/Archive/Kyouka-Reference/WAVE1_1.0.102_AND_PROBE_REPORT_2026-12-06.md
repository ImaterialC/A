# Wave 1 (`1.0.102`) Implementation & Local Discovery Probe Report

**Date:** 2026-12-06  
**Repository:** `D:\Kyouka-Asset-Explorer-Beta` (`origin/main` baseline `b3542aa11c8244a1e6caf7c9c4950dad9e380dfa` / `1.0.101`)  
**Branch:** `feat/wave1-cdb-ux-skel-flatten-1.0.102` (pushed to `origin`; not merged)  
**Commit SHA:** `9f1bda5e715d55b6ca9c1017ce04d31c1d75608e` (includes lead-audit P1 fixup over `997610ef`)

---

## 1. Git Diff & Validation Results

### `git diff origin/main --stat`

```text
 IMPLEMENTATION_STATUS.md                 |   4 +-
 LEDGER.md                                |   2 +-
 README.md                                |   2 +-
 docs/ledger/DELTA_AND_GUI.md             |   4 +-
 docs/ledger/MASTER_DB.md                 |   5 +-
 docs/ledger/UNITY_PIPELINE.md            |   5 +-
 src/__init__.py                          |   2 +-
 src/bundle_content_index.py              |  12 +-
 src/cdb_anchor_map.py                    | 120 +++++-
 src/coneshell_v3.py                      | 113 +++++-
 src/config.py                            |   4 +
 src/dataminer.py                         |   5 +-
 src/derivative_layout.py                 | 366 ++++++++++++++++++
 src/files/bundle_file.py                 | 146 ++++++-
 src/files/movie_file.py                  |  46 ++-
 src/files/sound_file.py                  |  75 +++-
 src/gui.py                               | 428 +++++++++++++++++++--
 src/preset_capabilities.py               |   2 +
 src/preset_store.py                      |   4 +
 src/ui/download_right_panel.py           | 179 +++++++--
 tests/test_cdb_anchor_map.py             | 127 +++++++
 tests/test_coneshell_v3.py               |  57 +++
 tests/test_gui_localization.py           |   2 +
 tests/test_preset_capabilities_and_ui.py | 205 ++++++++++
 tests/test_wave1_skel_and_flatten.py     | 626 +++++++++++++++++++++++++++++++
 25 files changed, 2411 insertions(+), 130 deletions(-)
```

### Validation Commands & Exact Counts

- `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **exit 0**
- `python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon; print('GUI_IMPORT_OK')"` -> **`GUI_IMPORT_OK` (exit 0)**
- Focused suite (`tests.test_wave1_skel_and_flatten`, `tests.test_cdb_anchor_map`, `tests.test_coneshell_v3`, `tests.test_preset_capabilities_and_ui`, `tests.test_gui_localization`) -> **`Ran 84 tests in 31.279s — OK (skipped=2)`**
- `python -m unittest discover -s tests -v` -> **`Ran 630 tests in 96.576s — OK (skipped=5)`** (baseline was `615 tests`, `+15` new tests added; 5 skips are pre-existing environment/symlink/external-sample skips)

### Lead-Audit P1 Fixes Applied (`9f1bda5e`)
1. **Flattened same-name `.skel` & `.wav` silent-skip fix (`src/derivative_layout.py`, `src/files/bundle_file.py`, `src/files/sound_file.py`):**
   - Added `persist_claim: bool = True` to `resolve_and_claim_derivative_path()` so `claim=False` still consults `.kyouka_derivative_layout.json` read-only and returns the disambiguated path (`stem__<hash>.ext`) when `rel_key` is owned by a different `source_identity`.
   - `BundleFile.resolve_target_path(..., claim=...)` now passes `use_layout_registry=True, persist_claim=claim`.
   - `SoundFile.convert()` scopes `_candidate_wave_outputs(..., include_planned=True)` under `flatten or prefix` strictly to planned targets and `claimed_paths_for_source_prefix(layout_root, f"sound|{self.raw_path}|")`, preventing a second `.awb` from silently skipping on another `.awb`'s flattened `.wav`.
2. **Bounded lock timeout (`src/derivative_layout.py`):** Added `DEFAULT_LAYOUT_LOCK_TIMEOUT_SECONDS = 10.0` with a `time.monotonic()` deadline polling loop raising `TimeoutError` on both Windows (`msvcrt.locking`) and POSIX (`fcntl.flock(..., LOCK_EX | LOCK_NB)`).
3. **Windows 8.3 path-safe assertions & regression coverage (`tests/test_wave1_skel_and_flatten.py`):** Switched `Path` checks to `.samefile()` and added regression tests for flattened same-name `.skel` extraction, flattened same-stem `.awb` conversion, and lock contention `TimeoutError`.

---

## 2. Implementation Summary (`#149` Part 1 & `#150` Part 1)

### Issue `#149` Part 1 — CDB GUI UX, Rerun Policy, Composite-PK Lock & English Summary
- **`149-F1` Truthful CDB Completion Reporting:**
  - Extended `DatamineSummary` (`src/dataminer.py`) with `cdb_post_summary: dict[str, Any] | None = None` without faking `summary.converted`.
  - `_start_download()` (`src/gui.py`) executes post-download C1/C2 even when `masterdata_master_0003.cdb` was skipped by Stage A (`0 downloaded, N skipped`) or when another Stage A target (such as `.sig` or `0004.cdb`) failed, and records an explicit `skipped` / `failed` summary if `0003.cdb` itself failed or is missing.
  - `_on_pipeline_finished()` surfaces exact CDB `outcome`, `first_failed_stage`, `reused_identical`, per-category counts, and resolved SQLite/export paths in `stage_var`, `[CDB SUMMARY]` log lines, and main-thread `messagebox` dialogs (never swallowing errors into `[WARN]` while reporting `0 failed`, and zero off-main-thread `messagebox` calls).
- **`149-F2` Deterministic `overwrite=False` Rerun Policy:**
  - Added `resolve_default_cdb_export_dir()` in `src/cdb_anchor_map.py`: implicit default `<output_dir>/cdb_nonstory_export` automatically writes to a clean timestamped `run_YYYYMMDD_HHMMSS` subfolder (with suffix counter `_01`, `_02`, ... if needed within the same second) when occupied by target outputs or leftover `cdb_text_export_provenance.json`.
  - Explicit user-chosen export directories that are occupied when `overwrite=False` fail cleanly at `first_failed_stage="export_write"` with exact resolved path and explanation.
  - `inspect_cdb_v3()` (`src/coneshell_v3.py`) validates decoded SQLite in staging and compares `(size, sha256)` against an existing regular single-link destination when `overwrite=False`: byte-identical destinations reuse cleanly (`reused_identical=True`, `atomic_output_write.status="reused_identical"`), while differing destinations fail cleanly at `atomic_output_write` without clobbering.
- **`149-F3` Visible Default Path Hints & Button Hierarchy:**
  - Added muted `cdb_output_sqlite_hint_label` and `cdb_export_dir_hint_label` + `update_cdb_default_path_hints()` in `src/ui/download_right_panel.py`, refreshing on settings sync, `local_input` changes, and CDB panel activation.
  - Clarified action buttons: `Download / Update Raw CDB` (Stage A) vs `Decode / Export 0003.cdb Now` (local C1/C2).
- **`149-F4` Full Composite-PK `entry_id` / `record_key` & Deterministic Ordering:**
  - Updated `resolve_cdb_anchor_map()` and `_export_categories_from_sqlite()` (`src/cdb_anchor_map.py`) to read all PK columns ordered by SQLite `PRAGMA table_info` `pk` index `1..N`, construct unique deterministic `entry_id` (`<table>:<pk1|pk2|...>:<field>`) and `record_key` from the full PK tuple (preserving `<table>:<pk>:<field>` and `<col>=<pk>` for single-PK tables), and sort strictly by `ORDER BY <full_pk_cols> ASC`.
- **`149-F9` English-Only Completion Summary:**
  - Replaced `"=== RINGKASAN (...) ==="` with `"=== SUMMARY (...) ==="` in `src/gui.py` and guarded both in `tests/test_gui_localization.py`.

### Issue `#150` Part 1 — Spine `.skel` Fix & Opt-In Derivative-Only Flatten / Prefix
- **`150-F1..F5` Spine `.skel` Classifier, Extension, Sniff & Legacy Preset Gate:**
  - Updated `classify_text_asset_name()` in `src/bundle_content_index.py` to use strict suffix checks (`.cysp`, `.skel`, `.skel.bytes`) evaluated before the `storydata` bundle fallback, while keeping `.atlas`/`.atlas.txt` as `TEXT_ONLY`.
  - Bumped `INDEX_FORMAT_VERSION` from `3` to `4` to invalidate stale v3 content-index caches.
  - Updated `BundleFile` (`src/files/bundle_file.py`) and added `sniff_skel_payload_extension()` (`src/derivative_layout.py`): strips trailing `.bytes` from `.skel.bytes`, preserves `m_Script` bytes (`surrogateescape` unchanged), sniffs at most 64 bytes (`-> .skel` for valid Spine binary header / non-JSON binary, `-> .json` for `{` + `"skeleton"`/`"bones"`, `-> .txt` with warning for unknown/ambiguous payloads), applies transitional union gating (`settings.convert_spine or settings.convert_text`) for `.skel`, and updates UI labels to `Spine (.cysp/.skel)` / `Extract Spine (.cysp/.skel)`.
- **`150-F9..F11` Opt-In Derivative-Only `Flatten` & `Prefix` Layout:**
  - Added `flatten_extracted_output: bool = False` and `prefix_extracted_filenames: bool = False` to `RuntimeSettings` (`src/config.py`), `src/preset_store.py` (legacy presets default to `False`), `src/preset_capabilities.py` (cleared for `DELTA`/`CDB`), `src/ui/download_right_panel.py` (Download Options checkboxes + amber warning label + auto-suggest Prefix on Flatten toggle), and `src/gui.py`.
  - Implemented `src/derivative_layout.py` applied strictly to extracted derivatives across `BundleFile`, `SoundFile`, and `MovieFile`: `<sanitized_bundle_stem>__<filename>` prefixing, locked `.kyouka_derivative_layout.json` deterministic collision disambiguation (including case-only collisions across objects/bundles and rerun idempotence), `src/path_safety.py` traversal and Windows reserved device name enforcement, and Windows 260-char path ceiling truncation including temp-file (`MAX_TEMP_OVERHEAD = 56`) and `.raw` fallback overhead.
  - Verified raw CDN files (`.unity3d`, `.awb`, `.usm`, `.cdb`, `.sig`), `Downloader` Skip revalidation, `Delta` `ManifestTarget.local_path`, `AssetInventory` raw bundle identities, and CDB export directories remain 100% canonical and untouched.

---

## 3. Part B — Local Read-Only Discovery Probes (Metadata Only)

### Probe 1 — Phase C3 Candidate Tables (`master.db` vs Decoded `0003.cdb`)

- **Local `master.db`:** `D:\Kyouka-Asset-Explorer-Beta\master.db` (read-only `?mode=ro&immutable=1`)
- **Local decoded `0003.cdb`:** `D:\Kyouka-Reference\kyouka_sprint2_tmp\cdb_gate2\master_0003_decoded.sqlite` (SHA-256 `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d`, identical to `D:\CDN\a\masterdata_master_0003.sqlite`; `2,024` `v1_*` tables)

| Logical Table | Exists in `master.db` | Cols (`int`) | Ordered PK Cols | Text Cols | Rows | Non-Empty Text Counts | `0003.cdb` `v1_*` Twins (Verified) |
| :--- | :---: | :---: | :--- | :--- | ---: | :--- | :---: |
| `item_data` | Yes | 12 (8) | `item_id` | `start_time`, `end_time`, `item_name`, `description` | 1,817 | `start_time`: 1,817; `end_time`: 1,817; `item_name`: 1,817; `description`: 1,817 | **2** (`v1_982b7cac...`, `v1_c0f9a829...`) |
| `equipment_data` | Yes | 31 (12) | `equipment_id` | `equipment_name`, `description` | 1,485 | `equipment_name`: 1,485; `description`: 1,485 | **2** (`v1_57c94f19...`, `v1_643a1093...`) |
| `unique_equipment_data` | Yes | 27 (7) | `equipment_id` | `equipment_name`, `description`, `release_time` | 372 | `equipment_name`: 372; `description`: 372; `release_time`: 40 | **2** (`v1_616bfbec...`, `v1_f57f8d8c...`) |
| `unique_equipment_enhance_data` | Yes | 6 (6) | `enhance_level`, `equip_slot` | *(none)* | 375 | *(no text cols)* | **2** structural (`v1_01865ef2...`, `v1_bdfb6bb0...`) |
| `ex_equipment_data` | Yes | 48 (46) | `ex_equipment_id` | `description`, `name` | 300 | `description`: 300; `name`: 300 | **2** (`v1_3214c862...`, `v1_bf3ef471...`) |
| `ex_equipment_category` | Yes | 5 (2) | `category` | `outline`, `category_base`, `category_name` | 19 | `outline`: 19; `category_base`: 19; `category_name`: 19 | **2** (`v1_0a9fe09e...`, `v1_a43e97ad...`) |
| `room_item` | Yes | 19 (15) | `id` | `shop_end`, `shop_new_disp_end`, `shop_start`, `name` | 464 | `shop_end`: 202; `shop_new_disp_end`: 0; `shop_start`: 464; `name`: 464 | **2** (`v1_14eb8eef...`, `v1_6035f6e0...`) |
| `room_item_detail` | Yes | 13 (12) | `level`, `room_item_id` *(Note: `0003.cdb` PK order is swapped: `room_item_id, level`)* | `item_detail` | 620 | `item_detail`: 620 | **2** (`v1_a2f1cdf8...`, `v1_ccdc6301...`, 5/5 SHA-256 match) |
| `caravan_dish` | Yes | 17 (12) | `dish_id` | `sub_effect_description`, `name`, `description`, `new_line_name`, `effect_description` | 47 | all 5 text cols: 47 | **2** (`v1_7f2f249e...`, `v1_8e8b2434...`) |
| `caravan_dish_effect` | **No** | — | — | — | — | *(present in `master.db` instead: `caravan_dish_turn_effect`)* | — |
| `caravan_treasure_block` | **No** | — | — | — | — | *(present in `master.db` instead: `caravan_treasure`, `caravan_treasure_block_rank`, `caravan_treasure_block_real`)* | — |
| `unit_profile` | Yes | 17 (2) | `unit_id` | `blood_type`, `guild_id`, `voice`, `birth_month`, `self_text`, `birth_day`, `race`, `height`, `favorite`, `age`, `catch_copy`, `weight`, `guild`, `unit_name`, `unit_name_jp` | 362 | `voice`/`race`/`height`/`age`/`catch_copy`/`unit_name`/`unit_name_jp`: 362; `blood_type`/`birth_month`/`birth_day`/`favorite`/`weight`/`guild`: 358; `guild_id`: 287; `self_text`: 182 | **2** (`v1_4888879e...`, `v1_a4c2fd7d...`, `cols=16`, `text_cols=14`, `rows=362`; `master.db` adds 1 col `unit_name_jp`) |
| `emblem_data` | Yes | 8 (5) | `emblem_id` | `end_time`, `start_time`, `emblem_name` | 1,657 | all 3 text cols: 1,657 | **2** (`v1_2efdd112...`, `v1_c64c42ba...`) |
| `tips` | Yes | 4 (3) | `id` | `title` | 191 | `title`: 191 | **2** (`v1_25deb845...`, `v1_40093a2f...`) |
| `quest_data` | Yes | 53 (41) | `quest_id` | `end_time`, `wave_bgm_que_id_1..3`, `wave_bgm_sheet_id_1..3`, `quest_name`, `start_time` | 1,385 | all 9 text cols: 1,385 | **2** (`v1_9899af69...`, `v1_dd42995d...`) |
| `quest_area_data` | Yes | 8 (2) | `area_id` | `area_name`, `que_id`, `sheet_id`, `start_time`, `area_display_name`, `end_time` | 187 | `area_name`/`start_time`/`area_display_name`/`end_time`: 187; `que_id`/`sheet_id`: 183 | **2** (`v1_6d18231d...`, `v1_7f5e867f...`) |
| `daily_mission_data` | Yes | 17 (14) | `daily_mission_id` | `end_time`, `description`, `start_time` | 164 | all 3 text cols: 164 | **2** (`v1_9e970a29...`, `v1_c39edce9...`) |
| `mission_reward_data` | Yes | 10 (8) | `id` | `end_time`, `start_time` | 1,159 | `end_time`: 1,159; `start_time`: 1,159 | **2** (`v1_0853082e...`, `v1_38c627a1...`) |

### Probe 2 — NGUI `UIAtlas` & `Elements.SubtitleData`

1. **`D:\Kyouka-Reference\AtlasCommon.json` & `AtlasCommon.png`:**
   - Top-level keys: `["material", "mSprites", "mPixelSize"]`
   - `len(mSprites)`: `628`
   - `mPixelSize`: `1.0`
   - PNG dimensions `(width, height)`: `(2048, 2048)`
   - Sprite rect bounds across all 628 entries: `min_x=0`, `min_y=215`, `max(x+width)=2046`, `max(y+height)=2048`
   - Orientation verification (3 named icon sprites, comparing Pillow top-down `(x, y, x+w, y+h)` vs bottom-up `(x, H-(y+h), x+w, H-y)` plus 1 px outer margin alpha):

| Sprite Name | Rect `(x, y, w, h)` | Top-Down Non-Zero Alpha | Top-Down 1 px Outer Margin Alpha | Bottom-Up Non-Zero Alpha | Bottom-Up 1 px Outer Margin Alpha |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `common_area_bonus_arrow_icon` | `(1971, 1027, 74, 82)` | `0.845` | **`0.000`** | `0.669` | `0.669` |
| `common_balloon_icon_chara_story` | `(1595, 404, 50, 40)` | `0.582` | **`0.000`** | `0.637` | `0.940` |
| `common_btn_icon_bg_sub` | `(549, 884, 90, 92)` | `0.799` | **`0.000`** | `0.794` | `0.744` |

   - **Conclusion:** NGUI `UIAtlas.mSprites` `(x, y, width, height)` uses **top-down pixel coordinates** (`(x, y, x + width, y + height)` directly in Pillow); top-down crops align cleanly with `0.000` outer-border bleed, whereas bottom-up crops slice adjacent packed sprites (`0.669–0.940` border bleed).

2. **`D:\CDN\a\atlasngui\assetbundle\atlasngui_atlascommon.unity3d` (`UnityPy 1.25.0`, `FALLBACK_UNITY_VERSION = 6000.0.58f2`):**
   - Object counts: `Material: 2`, `GameObject: 2`, `MonoBehaviour: 2`, `MonoScript: 1`, `AssetBundle: 1`, `Transform: 2`, `Texture2D: 1` (`AtlasCommon`, `2048x2048`).
   - Both `MonoBehaviour` objects report `script_name="UIAtlas"`, `script_namespace=""`, `script_assembly="Assembly-CSharp"`, `has_game_specific_typetree=True`, `read_typetree()` succeeds cleanly (`typetree_error=None`) with keys `["m_GameObject", "m_Enabled", "m_Script", "m_Name", "material", "mSprites", "mPixelSize"]`, `len(mSprites)=628`, `mPixelSize=1.0`.

3. **`D:\Kyouka-Reference\sample\movie_210800901.unity3d`:**
   - Object counts: `MonoBehaviour: 1`, `MonoScript: 1`, `AssetBundle: 1`
   - `MonoBehaviour` metadata: `m_Name="movie_210800901"`, `script_name="SubtitleData"`, `script_namespace="Elements"`, `script_assembly="Assembly-CSharp"`, `has_game_specific_typetree=True`
   - TypeTree top-level keys: `["m_GameObject", "m_Enabled", "m_Script", "m_Name", "recordList"]`
   - `len(recordList)`: `31`
   - `recordList` item keys: `["startTime", "endTime", "text"]`

### Probe 3 — Candidate `#152` Presets vs Local `10071800` Manifests

- **Manifest directory:** `D:\Kyouka-Asset-Explorer-Beta\manifests\10071800`

| Candidate Preset | Manifest Name | Exists in `10071800` | Matching Targets | Total Manifest Rows | Total Bytes | Total MiB | Total MB (Decimal) |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: |
| `consttext` | `consttext2_assetmanifest` (`a/consttext_consttext.unity3d`) | Yes | 1 | 1 | 197,638 | 0.19 MiB | 0.20 MB |
| `atlasngui` | `atlasngui2_assetmanifest` | Yes | 580 | 580 | 145,126,233 | 138.40 MiB | 145.13 MB |
| `storydata_movie_` | `storydata2_assetmanifest` (filter `storydata_movie_`) | Yes | 477 | 19,441 | 1,229,895 | 1.17 MiB | 1.23 MB |
| `icon` | `icon2_assetmanifest` | Yes | 20,056 | 20,056 | 319,845,862 | 305.03 MiB | 319.85 MB |
| `card` | `card2_assetmanifest` | **No** *(Note: `all2_assetmanifest` contains 2 `card` entries, `364,003` bytes)* | — | — | — | — | — |
| `unit` | `unit2_assetmanifest` | Yes | 5,466 | 5,466 | 302,421,045 | 288.41 MiB | 302.42 MB |
