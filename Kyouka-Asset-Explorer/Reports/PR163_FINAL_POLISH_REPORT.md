# PR #163 Final Polish Report — Wave 5B (`1.0.111`)

- **Branch:** `feat/wave5b-progress-telemetry-1.0.111`
- **New HEAD SHA:** `a99faa242a626cce1ef55d5a13b88d9f81203fb8`
- **Commit:** `fix(ui,telemetry): apply Wave 5B PR #163 tempering polish (1.0.111)` (pushed to `origin/feat/wave5b-progress-telemetry-1.0.111`)
- **Version:** Kept strictly at `1.0.111` (`src/__init__.py`, `README.md`, `LEDGER.md`, `.github/workflows/` untouched; `origin/main` not merged)
- **`git status --short`:** Clean (empty)

## Changed Files (10 files, +1710 / -296)

| File | Summary of Polish Changes |
|---|---|
| `src/downloader.py` | Target-scoped `InFlightTransfer.target_id`; pre-`try` `mkdir`/`_create_part_path` ordering to prevent mailbox leaks; backoff-sleep `finish_transfer()` clearing phantom inflight slots while preserving MD5/`os.replace()` coverage; genuinely cycle-free `weakref.finalize` + unbound `close` on `RobustDownloader.get(stream=True)`. |
| `src/abc/abstract_manifest_file.py` | Optional `target_id: str = ""` forwarded to `dl.download()` only when non-empty. |
| `src/db_updater.py` | Added `_tracked_https_open()` context manager for Robo Ninon / Custom HTTPS requests without double-counting Official CDB `RobustDownloader`. |
| `src/delta_update.py` | Populated `raw_path=self.cdn_path` in `ManifestTarget.to_metadata_match()` for exact unmatched-target telemetry parity. |
| `src/progress_telemetry.py` | Single `PurePosixPath` normalizer in `canonical_telemetry_target_id()`; pipeline guard in `set_single_bar()`; distinct `failed: bool` + `mark_failed()`; strict target-scoped `InFlightTransfer` attribution; byte-weighted Bar 2 (`DL`) vs per-target work-unit Bar 1 (`Total`); truthful settled cancel/fail fractions bypassing in-flight watermarks. |
| `src/dataminer.py` | Stub-safe `_download_accepts_target_id()` forwarding; unmatched Delta target `dl_settled(status="failed")` settlement; fallback `proc_settled` when `AssetInventory` fails to open under `enable_convert=False`; unified `_build_retry_target()` & `_discover_local_conversion_files()` across plan/execution; paired retry `proc_settled` settlement under `enable_convert=False` + `SKIP_ANY`; direct `ExternalProcessCancelledError` classification as `outcome="cancelled"`. |
| `src/ui/progress_telemetry.py` | Compact explicit `tk.Canvas` widths (`120px` total, `80px` sub-bars), `uniform="subbar"` columns, minimum-width `ttk.Label` details (`-28`, `-19`), `winfo_width() <= 1` unmapped guard, inner-clamped narrow slices, `ProgressBarFacade.reset()` + observer sync, `ProgressTelemetryFooter.reset_for_run()`, `can_resume` `<Map>` tray guard, terminal `apply_snapshot()` guards, explicit `btn_cancel` tooltip, and clarified `conv_bar` tooltip. |
| `src/gui.py` | Wired `can_resume` + single-bar facade observer; selective `_ui_queue` purge preserving `"log"` events while dropping stale `"stage"`/`"progress"`; `run_token`-gated `on_stage`/`on_progress`; lockstep `"done"`/`"error"` handling with `mark_failed()`; `stage2_needed=True` in `_download_delta_selection()`; `updater.set_telemetry()` in `_start_delta_update()`; `pipeline_mode=True` in `_show_metadata_unity_cross_reference()`. |
| `docs/ledger/DELTA_AND_GUI.md` | Updated Wave 5B telemetry/signal contracts and clarified legacy download-anchor fallback. |
| `tests/test_progress_telemetry.py` | Expanded to 32 tests covering work-unit `Total` vs byte-weighted `DL`, cancel/fail watermark clearing, target-scoped attribution, cycle-free GC without `gc.collect()`, `DatabaseUpdater` HTTPS tracking, Delta/retry parity, 60ms single-bar lockstep & cross-run hygiene, `can_resume`, and real-Tk `980x680` + `150%` DPI geometry (with `tk scaling` restoration). |

## Validation Results (Exact Revision `a99faa2`)

1. **Compile & Import Checks:**
   - `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` → **PASS (exit 0)**
   - `python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon"` → **PASS (`Import OK`)**
2. **Focused Suite (9 modules incl. `test_cdb_acquisition` & `test_progress_telemetry`):**
   - **171 / 171 PASS (0 failures, 0 errors)** (`tests/test_progress_telemetry.py`: **32 / 32 PASS**, including real-Tk `980x680` + `150%` DPI test).
3. **Full Suite (`python -m unittest discover -s tests -v`):**
   - **784 tests run: 783 PASS (5 skipped), 1 pre-existing external-sample failure** (`test_story_sample_acceptance.py:592` — local workstation file `Kyouka-Reference/sample/0000011.unity3d` SHA-256 mismatch outside this repository; skipped on CI where external samples are absent).
