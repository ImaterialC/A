# Sprint 5 Stage 2 Lead-Audit Bug Fix Report (2026-12-05)

- **Branch:** `feat/context-aware-gui-stage2-1.0.101` (not merged; version kept at `1.0.101`)
- **Previous Head SHA:** `80ea2de0d0fadde153363664583dad7fbfcc8047`
- **New Head SHA:** `1b3d322ed5384721d3f4e4b6d118436e1876ee7f`
- **Remote Push:** `origin/feat/context-aware-gui-stage2-1.0.101` (`80ea2de..1b3d322`)

## Summary of Fixes

### 1. P0 — Stuck Preset Capability State (`src/gui.py`)
- Added `_clear_preset_selection(mark_manual_edit=...)` to safely unselect any active `preset_tree` item(s) and set `btn_delete_preset` to `disabled`.
- Updated `_apply_exact_download_target()`, `_send_manifest_to_download_tab()`, and `_apply_all_target_fallback()` to clear `_active_capability_override = None`, clear stale `preset_tree` selection, disable `btn_delete_preset`, and re-sync capability UI so `_active_capability_profile()` resolves from the target's actual `cdn_path_filter`.
- Wrapped `_send_manifest_to_download_tab()` filter updates with `_applying_preset = True` / `finally` to avoid redundant manual-edit triggers during handoff.
- Updated `_on_manual_filter_edit()` to clear `_active_capability_override = None` and stale `preset_tree` selection before syncing capability UI (`_sync_download_capability_ui()`), so changing `CDN Path` across `a/` -> `v/` -> `m/` -> `*` updates the capability profile, visible conversion checkboxes, and `_effective_filters()` immediately.
- Ensured `_on_preset_selected()`, `_apply_selected_quick_preset()`, and `_apply_saved_preset()` clear `_active_capability_override = None` when restoring a preset's capability.

### 2. P0 — CDB `complete` Outcome Check (`src/gui.py`)
- Replaced `{"passed", "partial"}` with `{"complete", "partial"}` in `_execute_cdb_c1_c2()`, `_start_cdb_local_action()` (`_done`), and the post-download CDB hook in `_start_download()`, matching `src/coneshell_v3.py` and `src/cdb_anchor_map.py`.
- Updated `_start_cdb_local_action()` `_done` dialog messages to distinguish `complete` (RSA + AES-GCM + SQLite verified) from `partial` (RSA skipped or incomplete source identity).

### 3. P0 — Narrow `CDB_MANIFEST_FILTER` (`src/preset_capabilities.py`, `src/ui/download_right_panel.py`)
- Verified `PRESETS[0]` in `src/cli.py` and `resolve_preset_targets(target_family="cdb")` in `src/preset_resolver.py` (which resolves `^(?:masterdata_assetmanifest)$`).
- Narrowed `CDB_MANIFEST_FILTER` in `src/preset_capabilities.py` from `"assetmanifest"` to `r"^(?:masterdata_assetmanifest)$"`, which is also rendered in `src/ui/download_right_panel.py`.

### 4. P1 — Explicit Overwrite Opt-In for CDB Panel & `quick_mode_var` Fallback (`src/ui/download_right_panel.py`, `src/preset_store.py`, `src/gui.py`)
- Added `cdb_overwrite_var` (default `False`, label `Allow overwriting existing SQLite / export files`) and `cdb_overwrite_check` in `src/ui/download_right_panel.py`.
- Persisted `cdb_overwrite: bool` in `src/preset_store.py` (default `False` for legacy presets).
- Exposed `self.cdb_overwrite_var` in `src/gui.py`, wired it through `_apply_cdb_panel_fields()`, `_save_current_preset()`, and `_collect_cdb_panel_options()`, and passed `overwrite=bool(opts.get("overwrite", False))` into `export_cdb_nonstory_texts()` and `inspect_cdb_v3()` in `_execute_cdb_c1_c2()` (keeping `overwrite=True` only for the ephemeral `TemporaryDirectory` fallback when `--cdb-output` is omitted).
- Updated `_save_current_preset()` to read `self.quick_mode_var.get()` first and fall back to `self.quick_mode_combo.get()`.

## Regression Tests Added / Updated
- `tests/test_preset_capabilities_and_ui.py`:
  - `test_exact_target_and_manifest_handoff_clear_delta_selection_and_restore_capability`
  - `test_manual_cdn_path_edit_transitions_from_sound_preset_to_asset_bundle`
  - `test_cdb_local_action_accepts_complete_outcome_and_forwards_overwrite_opt_in`
  - `test_cdb_manifest_filter_matches_only_masterdata_assetmanifest`
- `tests/test_preset_store.py`:
  - Updated CDB recipe round-trip test to use `CDB_MANIFEST_FILTER` and verify `cdb_overwrite` persistence (`False` default on legacy presets, `True` round-trip when saved).

## Validation Results

```text
python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py
-> exit code 0

python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon; print('GUI_IMPORT_OK')"
-> GUI_IMPORT_OK (exit code 0)

python -m unittest discover -s tests -v
-> Ran 612 tests in 93.411s
-> OK (skipped=5)
```

*(Note: all 5 skipped tests are platform-conditional FIFO/symlink/POSIX-stub tests on Windows; 607 active tests passed.)*

## `git diff --stat` (`80ea2de0..1b3d322e`)

```text
 src/gui.py                               | 122 +++++++++++++-----
 src/preset_capabilities.py               |   2 +-
 src/preset_store.py                      |   1 +
 src/ui/download_right_panel.py           |  22 +++-
 tests/test_preset_capabilities_and_ui.py | 215 ++++++++++++++++++++++++++++++-
 tests/test_preset_store.py               |   6 +-
 6 files changed, 332 insertions(+), 36 deletions(-)
```
