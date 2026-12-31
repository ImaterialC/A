# Sprint 5 — Stage 2 Draft Report (`1.0.101`)

- **Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta`
- **Branch:** `feat/context-aware-gui-stage2-1.0.101` (branched from `origin/main` at `fee9081453953834f7e9d6e5ccb66bcf110c7220` / `1.0.100`, **not merged**)
- **Pushed Commit SHA:** `80ea2de0d0fadde153363664583dad7fbfcc8047`
- **Target Version:** `1.0.101`

---

## `git diff --stat` (`fee9081453953834f7e9d6e5ccb66bcf110c7220..80ea2de0d0fadde153363664583dad7fbfcc8047`)

```text
 IMPLEMENTATION_STATUS.md                 |    6 +-
 LEDGER.md                                |    2 +-
 README.md                                |    2 +-
 docs/ledger/DELTA_AND_GUI.md             |   18 +-
 src/__init__.py                          |    2 +-
 src/alias_catalog.py                     |   24 +
 src/gui.py                               | 1460 +++++++++++++++++++-----------
 src/preset_capabilities.py               |  260 ++++++
 src/preset_store.py                      |  185 +++-
 src/ui/__init__.py                       |   23 +
 src/ui/download_right_panel.py           |  925 +++++++++++++++++++
 src/ui/metadata_footer.py                |  154 ++++
 tests/test_preset_capabilities_and_ui.py |  716 +++++++++++++++
 tests/test_preset_store.py               |  143 +++
 14 files changed, 3345 insertions(+), 575 deletions(-)
```

---

## Checklist (`G-01..G-12` + Top `Options` Menu)

- [x] **G-01 — Hardened Preset Store (`src/preset_store.py`):** Extended `_normalize_preset` and save/load contracts for `preset_kind="cdb"` + 9 typed CDB fields (`cdb_decode_sqlite`, `cdb_export_nonstory`, `cdb_export_categories`, `cdb_export_format`, `cdb_skip_signature`, `cdb_cert_path`, `cdb_tally_path`, `cdb_output_sqlite_path`, `cdb_export_dir`) while preserving legacy `cdn_path_filter="*"` defaults and `1.0.98` backward compatibility. Corrupt `user_presets.json` degrades read-only to `[]` in `load_user_presets()`, while `save_user_preset()` / `delete_user_preset()` write a `.corrupt.<timestamp>.bak` backup and raise `PresetStoreError` (`ValueError`) without overwriting the corrupt file.
- [x] **G-02 — Pure Headless Capability Resolver (`src/preset_capabilities.py`):** Added `PresetCapabilityKind` (`DELTA`, `CDB`, `ASSET_BUNDLE`, `SOUND`, `MOVIE`, `CUSTOM`), frozen `CapabilityProfile`, and `resolve_preset_capability()` unifying `preset_type`, `preset_kind`, `target_family`, and `cdn_path_filter`/`cdn` without label or regex heuristics. Added Treeview tag highlighting (`special_delta`, `special_cdb`, `saved_recipe`, `common_preset`) in `src/gui.py`.
- [x] **G-03 — Non-Leakage & Stacked Capability Panels (`src/ui/download_right_panel.py`, `src/gui.py`):** Stacked `delta`, `cdb`, and `standard` panels in one grid cell switched strictly via `grid()` / `grid_remove()` (no `pack`/`grid` mixing). `sanitize_filters_for_capability` and `sanitize_settings_for_capability` prevent hidden Unity filters/conversion flags from leaking into `DELTA`, `CDB`, `SOUND`, or `MOVIE` runs.
- [x] **G-04 — Tk/ttk Discipline, Focus & Scroll Safety:** Zero tuple `pady` on `tk.Label` constructors/configures (verified via AST test), guarded `after_idle` and canvas scrollregion callbacks against destroyed widgets (`winfo_exists()` + `tk.TclError`), and moved focus safely if active focus sits on a newly unmapped widget.
- [x] **G-05 — Metadata Export Collapse (`src/ui/metadata_footer.py`):** Collapsed the 5 export buttons into one keyboard-navigable `ttk.Menubutton` (`Export... ▾`) backed by a `tk.Menu` (`takefocus=1`), syncing DB-dependent entries (`0..3`) with Master DB availability while keeping `Export Indexed Unity Text` (`4`) enabled and all 5 individual export methods directly callable.
- [x] **G-06 — Dedicated Metadata Alias Banner (`src/gui.py`):** Added `metadata_alias_banner_label` (`ttk.Label`) outside `metadata_tree` to display/hide `alias_resolution.summary_note`, cleared selection before tree rebuild, and preserved strict `iid=str(index)` alignment with `_metadata_results`.
- [x] **G-07 — Strict Read-Only CDB & Exact-Target Boundary:** `0004.cdb` and `.sig` remain raw/unsupported; zero UnityPy or CDB writer/signer/repacker integration; `.cdb` and `.sig` remain rejected by `build_exact_target_filters` and `_apply_exact_download_target`.
- [x] **G-08 — Weighted Grid Metadata Footer (`src/ui/metadata_footer.py`):** Placed `Export... ▾`, `Find Supporting CDN Assets...`, and `Cross-check DB ↔ Unity Text` in a weighted 3-column `grid` footer row so controls do not clip at `980×680`.
- [x] **G-09 / G-10 — Lean `src/gui.py` & Decoupled `src/ui/`:** Extracted pure capability logic to `src/preset_capabilities.py` and UI builders to `src/ui/download_right_panel.py` and `src/ui/metadata_footer.py`. AST test confirms `src/ui/` never imports `src/gui.py`.
- [x] **G-11 — Bounded Lock Timeout (`src/preset_store.py`):** Added `DEFAULT_LOCK_TIMEOUT_SECONDS = 5.0` to `_preset_transaction_lock` on Windows (`msvcrt.locking`) and POSIX (`fcntl.flock` `LOCK_NB`) raising `TimeoutError` cleanly on lock contention.
- [x] **G-12 — Dedicated Delta & CDB Panels (`src/ui/download_right_panel.py`, `src/gui.py`):** Removed cramped bottom-left Delta bar and moved Delta controls into the dedicated `delta` panel; built the dedicated `cdb` panel with locked Stage A filters plus Phase C1/C2 decode/export, RSA cert/tally or explicit `Skip RSA signature verification`, and background-threaded `Inspect / Export Local 0003.cdb`.
- [x] **Top `Options` Menu (Self-Editable Aliases):** Added `Options` cascade next to `Help` with `Edit User Aliases (user_aliases.json)...` (`ensure_user_aliases_template` in `src/alias_catalog.py` creating `schema_version: 1` template when missing and never overwriting corrupt JSON), `Open Alias Folder...`, and `Reload Aliases` (`MetadataCatalog.clear_japanese_text_cache()` + `AliasCatalog()` reload + status/banner refresh).
- [x] **Version & Docs (`1.0.100` -> `1.0.101`):** Updated `src/__init__.py`, `README.md`, `LEDGER.md`, `IMPLEMENTATION_STATUS.md`, and `docs/ledger/DELTA_AND_GUI.md`. Stage 3 (`Explorer` virtual CDN folder tree) intentionally omitted.

---

## Validation Results

1. **Bytecode compile check:**
   `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` — **exit code 0**.
2. **GUI import check:**
   `python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon; print('GUI_IMPORT_OK')"` — **`GUI_IMPORT_OK` (exit code 0)**.
3. **Full test suite:**
   `python -m unittest discover -s tests -v` — **Ran 608 tests in 92.141s — `OK (skipped=5)`** (5 skipped external-fixture/optional tests when local external assets are not staged; all 22 tests in `tests/test_preset_store.py` and `tests/test_preset_capabilities_and_ui.py` passed, including real-Tk panel/footer/menubar verification).
