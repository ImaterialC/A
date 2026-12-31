# Wave 4C (`1.0.109`) Delivery Report — Issue #146 Stage 3 (`Explorer` Tab: Virtual CDN Folder Tree)

- **Date:** 2026-12-08
- **Repository:** `D:\Kyouka-Asset-Explorer-Beta`
- **Branch:** `feat/wave4c-explorer-tab-1.0.109` (pushed to `origin`; ready for Draft PR closing `#146`)
- **Base (`origin/main` `1.0.108`):** `e04718723e5e523139c13a03b44270d994d63d0f`
- **New HEAD SHA:** `8325a6492a1ef1bc3c0932fe2b960102bb31c6b1`
- **Commit:** `feat(explorer,ui): Wave 4C virtual CDN folder tree Explorer tab (1.0.109)`
- **Version:** `1.0.109` (synchronized across `src/__init__.py`, `README.md`, and `LEDGER.md`)
- **Working Tree (`git status --short`):** Clean (empty)

---

## 1. Changed Files (`11 files changed, +3339 / -6`)

```text
 IMPLEMENTATION_STATUS.md        |    4 +-
 LEDGER.md                       |    2 +-
 README.md                       |    2 +-
 docs/ledger/DELTA_AND_GUI.md    |    7 +-
 src/__init__.py                 |    2 +-
 src/cdn_explorer_tree.py        | 1335 +++++++++++++++++++++++++++++++++++++++
 src/gui.py                      |  221 +++++++
 src/ui/__init__.py              |   16 +
 src/ui/explorer_tab.py          |  796 +++++++++++++++++++++++
 tests/test_cdn_explorer_tree.py |  480 ++++++++++++++
 tests/test_explorer_tab.py      |  480 ++++++++++++++
```

---

## 2. Implemented Architecture & Binding Refinements

### 1. Pure Headless Tree Model (`src/cdn_explorer_tree.py` — zero `tkinter` / `UnityPy` imports)
- **Three-Root Deterministic Virtual Folder Tree:** Organizes loaded CDN manifest entries across `AssetBundles (a/)`, `Sound (v/, b/, s/)`, and `Movie (m/)` with specificity-ordered prefix grouping (`masterdata_cdb`, `storydata_movie_` before `storydata`, `still`, `bg`, `icon`, `atlasngui`, `unit`, `spine`, `room`, `hatsune`, `shiori`, `consttext`, `prefab`, `mypage`, plus catch-all prefix subgrouping under `other`; `voice`/`bgm`/`se`/`other_sound`; `movie`/`other_movie`).
- **Refinement #1 (Exact `local_rel_path` & Hash Separation):** `ExplorerTarget` stores `raw_path` separately from `local_rel_path` (matching `AssetBundle` `a/<cat>/assetbundle/...`, `SoundFile` `v/awb/...`, and `MovieFile` `m/usm/...` expected by `Dataminer.download_cdn_assets()`), and keeps field-2 `content_md5` (`""` for Sound/Movie) strictly separate from field-3 `pool_token`.
- **Refinement #2 (Boundary-Safe Unit-ID & Alias Filtering):** `CdnExplorerTree.filter_tree(query, alias_catalog=...)` matches `AliasResolution.resolved_unit_ids` using `(?<!\d)(?:...)(?!\d)` so 6-digit unit IDs never false-match 7-digit story IDs or longer numeric tokens; integrates `cdn_prefixes`, `search_glossary()`, literal search, and respects `blocked_reason`, `ambiguous`, `warnings`, and `summary_note` to compose an English `alias_banner_text` rendered outside the `Treeview` (`G-06`).
- **Tri-State Selection & `G-07` CDB Isolation:** Leaf-set single source of truth (`unchecked` / `partial` / `checked`) scopes folder toggles strictly to `visible_leaf_ids` under active filters while tracking `hidden_selected_count`. `build_explorer_handoff_plan()` strictly partitions `standard_targets` from `cdb_targets` (`is_cdb_or_sig == True`) with explicit warnings, and `explorer_target_to_metadata_match()` raises `ValueError` on `.cdb`/`.sig`.

### 2. Decoupled Modular UI Panel (`src/ui/explorer_tab.py`, re-exported in `src/ui/__init__.py`)
- Zero `src/gui.py` imports, pure `grid()` geometry across all siblings, zero tuple `pady` on `tk.Label`, strictly English labels/tooltips/banners, dedicated `alias_banner_label` strictly outside `ttk.Treeview` (`G-06`), and `150ms` debounced search cancelled cleanly on `<Destroy>`.
- **Refinement #3 (Lazy Pagination & Sentinel Safety):** Inserts only roots + prefix groups with `__placeholder__:` children initially; expands in bounded `250`-item pages with `__more__:<parent_id>:<offset>` sentinels; activating `__placeholder__:*` is a safe no-op; activating `__more__:*` loads the next `250` items without duplicates; label refreshes on `Raw CDN Path` toggle or selection updates skip all sentinel `iid`s; `Expand Groups` expands only roots and subgroup containers without expanding leaf files.

### 3. Minimal `src/gui.py` Wiring & `1.0.109` Docs Sync
- Added `Explorer` tab right after `Download` (no hardcoded tab-index regressions in existing tests) with tab tooltip in `_notebook_tooltip_text()`.
- Background manifest loading runs via `_run_in_background()` with a live `RobustDownloader` closed in `finally`, per-manifest cancellation checks, and monotonic `_explorer_load_token` staleness rejection (zero Tk calls from worker threads).
- **Refinements #4 & #5 (Download Handoff & Anti-Blanket Guard):**
  - `"single_standard"` -> `_apply_exact_download_target()` (clears Delta/CDB preset lock).
  - `"multi_standard"` -> prompts confirmation above `EXPLORER_LARGE_BATCH_CONFIRM_THRESHOLD = 500`, clears active Delta/CDB preset lock (`_clear_preset_selection()` + `_sync_download_capability_ui()`), and queues via `_queue_metadata_targets()` (preserving `"Download Metadata (N)"` button text and never auto-downloading).
  - `"cdb_only"` -> switches cleanly to `PresetCapabilityKind.CDB` with an explicit `.cdb`/`.sig` isolation notice (`G-07`); mixed selections isolate `.cdb`/`.sig` with a warning.
- Invalidates Explorer's cached `AliasCatalog` in `_reload_aliases()`, `_save_settings_from_tab()`, `_reset_settings_to_default()`, and `_start_master_db_update()`.
- Synchronized version `1.0.109` in `src/__init__.py`, `README.md`, `LEDGER.md`, and updated `IMPLEMENTATION_STATUS.md` and `docs/ledger/DELTA_AND_GUI.md`.

---

## 3. Validation Results

1. **Compile Check:**
   `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **Passed (`exit 0`)**.
2. **Focused Wave 4C Suite:**
   `python -m unittest tests.test_cdn_explorer_tree tests.test_explorer_tab tests.test_gui_settings_and_presets tests.test_gui_localization tests.test_alias_catalog -v`
   -> **Ran 88 tests in 2.231s — OK (`88 passed, 0 failed, 0 skipped`)** (including 50,000-entry scale check, round-trip `AssetBundle`/`SoundFile`/`MovieFile`/`CdbFile` -> `MetadataAssetMatch`, boundary-safe unit-ID matching, sentinel safety, and AST hygiene guards).
3. **Full Test Suite:**
   `python -m unittest discover -s tests -v`
   -> **Ran 727 tests in 132.720s — `721 passed, 5 skipped, 1 failure`**:
   - Sole failure is the known pre-existing local-only external fixture SHA-256 mismatch in `test_story_sample_acceptance.RealStorySampleAcceptanceTests.test_nine_additional_story_prefix_samples_parse_without_modification (sample='0000011.unity3d')` (`D:\Kyouka-Reference\sample\0000011.unity3d`).
