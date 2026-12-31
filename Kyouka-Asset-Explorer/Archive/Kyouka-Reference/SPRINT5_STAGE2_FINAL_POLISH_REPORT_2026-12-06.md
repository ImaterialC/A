# Sprint 5 Stage 2 Final Polish Report (`1.0.101`, PR #148)

- **Date:** 2026-12-06
- **Executor:** Antigravity (Gemini 4 Hydrogen)
- **Branch:** `feat/context-aware-gui-stage2-1.0.101`
- **Previous Head:** `1b3d322ed5384721d3f4e4b6d118436e1876ee7f`
- **New Head SHA:** `1163c59520e51b82ea39a801550eaaf5fd5345e1`
- **Version:** `1.0.101` (unchanged; PR #148 not merged)

## Summary of Implemented Changes

1. **P0-1 — Windows CI 8.3 Short-Path Assertion (`tests/test_preset_capabilities_and_ui.py`):**
   - Replaced lexical `self.assertEqual(mock_export.call_args.args[0], cdb_file)` in `test_cdb_local_action_validates_rsa_and_runs_in_background` with `self.assertTrue(Path(mock_export.call_args.args[0]).samefile(cdb_file))`.
   - Also added `self.assertTrue(Path(mock_inspect.call_args.args[0]).samefile(cdb_file))` in `test_cdb_local_action_accepts_complete_outcome_and_forwards_overwrite_opt_in`.
   - Checked other tests comparing `TemporaryDirectory()` paths against `resolve_output_dir()`: `tests/test_gui_settings_and_presets.py` (`L288-289`) already resolves both sides via `output_dir.resolve()`.

2. **P1-1 — Off-Thread CDB Discovery (`src/gui.py` & `tests/test_preset_capabilities_and_ui.py`):**
   - Updated `KyoukaAssetExplorerApp._start_cdb_local_action()` so `_collect_cdb_panel_options()` runs synchronously on the Tk main thread while `self._find_local_cdb_0003(opts.get("local_input_path"))` (including `output_dir.rglob("masterdata_master_0003.cdb")`) runs inside the background `_task`.
   - When `source_cdb is None`, `_task` returns `{"outcome": "not_found"}` and `_done` sets `stage_var` and displays the `"Local 0003.cdb Not Found"` `messagebox.showinfo` dialog cleanly.
   - Extended `test_cdb_local_action_validates_rsa_and_runs_in_background` to verify background dispatch and `"Local 0003.cdb Not Found"` handling when `0003.cdb` is absent.

3. **P2-2 — Bounded 5s Lock Timeout on `_user_alias_transaction_lock` (`src/alias_catalog.py`, `src/gui.py`, `tests/test_alias_catalog.py`, `tests/test_preset_capabilities_and_ui.py`):**
   - Added `DEFAULT_ALIAS_LOCK_TIMEOUT_SECONDS = 5.0` and bounded `time.monotonic()` deadline loops raising `TimeoutError` in `_user_alias_transaction_lock()` on both Windows (`msvcrt.locking`) and POSIX (`fcntl.flock` with `LOCK_NB` handling `EACCES`/`EAGAIN`/`EWOULDBLOCK`), matching `src/preset_store.py`.
   - Wrapped `ensure_user_aliases_template()` in `KyoukaAssetExplorerApp._edit_user_aliases()` (`src/gui.py`) to catch `TimeoutError`, log an error, and display `messagebox.showerror("User Aliases Busy", ...)`.
   - Added `test_user_alias_transaction_lock_raises_timeout_on_contention` in `tests/test_alias_catalog.py` and a `TimeoutError` assertion in `test_options_menu_edit_open_and_reload_aliases` in `tests/test_preset_capabilities_and_ui.py`.

4. **P2-4 — Regression Tests (`tests/test_preset_capabilities_and_ui.py`):**
   - Added `test_cdb_toggle_sync_off_on_off` verifying `cdb_decode_sqlite_var`, `cdb_export_nonstory_var`, and `cdb_skip_signature_var` toggle dependent widgets between `disabled` and `normal`/`readonly` via `sync_cdb_option_states()`.
   - Extended `test_real_tk_panels_switch_and_footer_constructs_cleanly_when_display_available` to invoke `panel.cdb_decode_sqlite_check`, `panel.cdb_export_nonstory_check`, and `panel.cdb_skip_signature_check` through an `off -> on -> off` cycle in real Tk.
   - Added `test_e2e_alias_reload_updates_fresh_metadata_catalog_search` verifying that writing a new custom alias to `user_aliases.json` and calling `_reload_aliases()` clears the cached `AliasCatalog` so a fresh `MetadataCatalog(db).search(...)` resolves the newly added alias immediately without restarting.

## Git Diff Stat (`1163c59520e51b82ea39a801550eaaf5fd5345e1`)

```text
 src/alias_catalog.py                     |  38 ++++++-
 src/gui.py                               |  35 ++++--
 tests/test_alias_catalog.py              |  83 ++++++++++++++
 tests/test_preset_capabilities_and_ui.py | 186 ++++++++++++++++++++++++++++++-
 4 files changed, 326 insertions(+), 16 deletions(-)
```

## Validation Results

1. `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **exit code 0**
2. `python -m unittest tests.test_preset_capabilities_and_ui tests.test_preset_store tests.test_alias_catalog -v` -> **Ran 50 tests in 2.972s — OK**
3. `python -m unittest discover -s tests -v` -> **Ran 615 tests in 175.109s — OK (skipped=5)**
