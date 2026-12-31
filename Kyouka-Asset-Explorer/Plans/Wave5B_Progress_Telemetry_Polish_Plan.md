# Wave 5B Progress Telemetry & Connection Signal — Verification Audit & Polish Plan

**Repository:** `D:\Kyouka-Asset-Explorer-Beta`  
**Active Branch:** `feat/wave5b-progress-telemetry-1.0.111`  
**Exact Verified HEAD:** `3514dbb9668a6150979d2c2218ef92fcdff3a047` (Draft PR #163, Version `1.0.111`, Refs #161)  
**Target Version:** Keep strictly at `1.0.111` (`src/__init__.py`, `README.md`, `LEDGER.md` unchanged; one polish commit on PR #163)  
**Audit Date:** 2026-12-09

---

## 0. Live Git & CI Baseline Check

- **Branch HEAD:** `3514dbb9668a6150979d2c2218ef92fcdff3a047` (`feat(ui,telemetry): Wave 5B Little Lyrical 3-bar progress telemetry & connection signal (1.0.111)`).
- **Working tree:** Clean (no files modified during this audit).
- **`origin/main` status (checked via `git fetch origin`):**
  - `origin/main` is currently 1 commit ahead of the branch base (`00cb2cc`): commit `1dda510135cf3444894962fa1ccb009a72b63335` (`Create ci.yml`), which **added** `.github/workflows/ci.yml` (`pip install -e ".[dev]"`, `scripts/check_repo_hygiene.py`, `ruff`, `pytest`).
  - **Action note:** `.github/workflows/ci.yml` has **NOT** been removed from `origin/main` yet (`git ls-tree --name-only origin/main -- .github/workflows/` lists `backup-to-gdrive.yml`, `ci.yml`, `quality.yml`). **Do NOT run `git merge origin/main` yet** unless/until `.github/workflows/ci.yml` is removed or fixed on `main`; keep PR #163 running cleanly against `.github/workflows/quality.yml` and only merge `origin/main` once `main` resolves `ci.yml`.

---

## 1. Verification Table

| # | Area / Review Item | Verdict | Severity | Exact File(s), Line(s) & Symbol(s) | Verified Codebase Evidence |
|---|---|---|---|---|---|
| 1.1 | **Work-Unit `Total` vs Byte-Weighted `DL` Contract** (GPT P1 #1) | **Confirmed** | P1 | `src/progress_telemetry.py:399-404` (`PipelineTelemetryState.snapshot`) | `raw_total = ((dl_fraction * n_dl) + proc_resolved) / float(total_denom)` multiplies byte-weighted `dl_fraction` by `n_dl`. On unequal batch `[100 B, 900 B]` with `n_proc=2`, settling only the `100 B` target yields `dl_fraction=0.10` and `total_fraction=0.05` (5% instead of 25%), whereas settling only the `900 B` target yields `total_fraction=0.45` (45% instead of 25%) and an in-flight `900 B` file at 99% pushes `Total` to ~44.6% with 0 files settled. Bar 2 (`DL`) must stay byte-weighted while Bar 1 (`Total`) must use strict per-target work units `(dl_work_units + proc_resolved) / (n_dl + n_proc)`. |
| 1.2 | **Cancel/Fail Watermark Leak & Distinct `failed: bool`** (Neon P1-4, GPT P1 #1) | **Confirmed** | P1 | `src/progress_telemetry.py:98-141, 257-261, 339, 388-405` (`TelemetrySnapshot`, `PipelineTelemetryState.snapshot`, `mark_cancelled`); `src/gui.py:8766-8778` (`_handle_ui_event("error")`) | When a run streams 95% of 1 target in-flight (`_max_dl_fraction = 0.95`, `_max_total_fraction = 0.95`) and is cancelled or errors with 0 settled targets, `snapshot()` excludes in-flight bytes at L339 (`raw_dl_fraction = 0.0`) **but L389–L390 & L403–L404 still clamp to `_max_dl_fraction` / `_max_total_fraction`**, returning `0.95`! Also `TelemetrySnapshot` lacks `failed: bool` and `PipelineTelemetryState` lacks `mark_failed()`, so `_handle_ui_event("error")` calls `tel_state.mark_cancelled()` at `src/gui.py:8771`, conflating errors with user cancellation. |
| 2.1 | **Single-Bar 60ms Overwrite by `_drain_queue()`** (GPT P1 #2, Neon P1-1) | **Confirmed** | P1 | `src/gui.py:8547, 8650-8671, 8837-8843` (`_run_in_background`, `_handle_ui_event("progress")`, `_drain_queue`); `src/ui/progress_telemetry.py:350-397, 517-557` (`ProgressBarFacade`, `ProgressTelemetryFooter.apply_snapshot`) | `_run_in_background()` initializes `telemetry_state.set_single_bar(mode="indeterminate")` (L8547). When a single-bar task emits `"progress"` (`tot > 0`, L8650–L8671) or configures `self.progress_bar.configure(mode="determinate", ...)`, it updates `ProgressBarFacade` without calling `tel_state.set_single_bar(mode="determinate", value=done, maximum=tot)`. Within 60ms, `_drain_queue()` (L8843) calls `footer.apply_snapshot(tel_state.snapshot(t_snap))` which still has `mode="indeterminate"`, resetting `footer._indeterminate = True` and overwriting the determinate bar with the indeterminate sweep. |
| 2.2 | **Cross-Run Stale State (Run 1 → Run 2)** (GPT P1 #2, Neon P1-2) | **Confirmed** | P1 | `src/ui/progress_telemetry.py:344-348, 470-485, 517-560` (`ProgressBarFacade`, `set_indeterminate`, `apply_snapshot`); `src/gui.py:8531-8575, 8740-8828` (`_run_in_background`, `_handle_ui_event`, `_drain_queue`) | Three compounding leaks verified: (a) `ProgressBarFacade._state["value"]` retains `100.0` from Run 1; when Run 2 (indeterminate single-bar) finishes/cancels/errors, `progress_bar.stop()` calls `set_indeterminate(False)` → `total_bar.set_fraction(1.0)` (100% bar even on error/cancel!), while `apply_snapshot` ignores `mode="indeterminate"` and leaves `progress_pct_var` stuck at `"..."` for jobs like Master DB (`4338`) and Delta scan (`7668`); (b) Run 2 with `pipeline_mode=True, initial_plan=None` shows `subbars_row` at L8554 before `batch_start` without resetting `dl_bar`, `conv_bar`, `dl_detail_var`, `conv_detail_var`, or `stats_var`, flashing Run 1's 100% sub-bars/labels; (c) `_ui_queue` events (`stage`, `progress`) carry no `run_token` and `_drain_queue()` drains at most 80 activity events before processing `_ui_control_queue` (`done`), so leftover Run 1 events can bleed into an immediately started Run 2 (e.g. `_start_preview(confirm_download=True)` → `_start_download()`). |
| 2.3 | **`_start_download_spine_deps()` `pipeline_mode` Accuracy** | **Not Reproduced** | Info | `src/gui.py:10269-10281` (`_start_download_spine_deps`); `src/dataminer.py:2825-2865` (`download_spine_dependencies`), `1973-2047` (`datamine`), `3078` (`_run_pipeline`) | `download_spine_dependencies()` calls `self.datamine(...)` (L2857), which calls `self.preview_targets(...)` then `self._run_pipeline(...)` (L2030), emitting `batch_start`, `dl_settled`, and `proc_settled`. Keeping `pipeline_mode=True` is **correct** once 2.2 resets sub-bars cleanly while discovery runs. |
| 3.1 | **Mixed Known-Size + Unknown-Size (`Content-Length`) Attribution** (GPT P1 #3, Neon P1-3) | **Confirmed** | P1 | `src/downloader.py:21-29, 455-469` (`InFlightTransfer`, `RobustDownloader.download`); `src/progress_telemetry.py:337-353` (`PipelineTelemetryState.snapshot`) | Unknown-size targets (`expected_size == 0` in `_dl_targets`) update `InFlightTransfer.expected_bytes` with HTTP `Content-Length` (`display_expected > 0`, L455–L469). `PipelineTelemetryState.snapshot()` at L346 (`elif exp > 0 and known_total > 0 and written <= exp:`) credits those bytes into `inflight_known_bytes`, inflating the known-size byte pool (up to 100% of `known_total` while the actual known-size targets are at 0 B) and contributing 0 to `inflight_unknown_units`. |
| 3.2 | **Uncached Manifest Fetches Polluting Delta `inflight`** (GPT P1 #3, Neon P1-3) | **Confirmed** | P1 | `src/dataminer.py:1334-1346, 1589-1612` (`download_cdn_assets`, `get_manifests`); `src/manifests/abstract_manifest.py:136-158` (`AbstractManifest.download`); `src/abc/abstract_manifest_file.py:46-82`; `src/progress_telemetry.py:340-353` | During Delta batches 1/2, `PipelineTelemetryState` is already in `mode="pipeline"` (`initial_plan`). `download_cdn_assets()` passes the shared `transfer_mailbox` into `get_manifests()` → `Manifest.download()` → `dl.download()`. Because `InFlightTransfer` has no `target_id`, uncached manifest-index bytes are added into `inflight_known_bytes` for the asset batch. Scoping `InFlightTransfer` with `target_id` lets manifests pulse `active_http_count` without polluting asset byte/unit progress. |
| 3.3 | **Mailbox Token Leak Before `try:` (`mkdir` / `_create_part_path`)** (GPT P2-1, Neon P2-3) | **Confirmed** | P2 | `src/downloader.py:412-423, 558-562` (`RobustDownloader.download`) | `active_tel.start_transfer(...)` runs at L414, **before** `dest.parent.mkdir()` (L416), `self._create_part_path(dest)` (L419), and `try:` (L423). Any `OSError`/`PermissionError` in `mkdir()` or `mkstemp()` bypasses `finally:` (L558) and permanently leaks the token in `mailbox._inflight`. |
| 3.4 | **`inflight_count` Remains Non-Zero During Retry Backoff Sleep** (Neon P2-3, GPT P2-1) | **Confirmed** | P2 | `src/downloader.py:412-415, 540-556` (`RobustDownloader.download`); `tests/test_progress_telemetry.py:326-359` | On retryable error, L543 calls `active_tel.reset_transfer(transfer_token)`, which zeroes `bytes_written` but leaves the entry in `_inflight` throughout the `time.sleep()` backoff window (`inflight_count == 1` while `active_http_count == 0`). Pairing `start_transfer()` / `finish_transfer()` inside the per-attempt `try ... finally` eliminates both the backoff phantom slot and the pre-`try` leak (3.3). |
| 3.5 | **`RobustDownloader.get(stream=True)` GC Leak (`weakref.finalize`)** (GPT P2-1, Neon P2-5) | **Confirmed** | P2 | `src/downloader.py:343-366` (`RobustDownloader.get`) | If a caller calls `dl.get(url, stream=True)` and drops the response without `close()` / `with`, `active_tel.end_http()` never runs, permanently sticking `active_http_count >= 1` (infinite signal animation). Guarding with a cycle-free `weakref.finalize(resp, _release_http)` prevents leaks on GC. |
| 4.1 | **Delta `ManifestTarget.content_hash` vs `AssetBundle.hash` Parity** (GPT P1 #4) | **Not Reproduced** | Info | `src/delta_update.py:188-199, 284, 301` (`build_manifest_targets`, `ManifestTarget.to_metadata_match`); `src/manifests/manifest.py:77, 102-110`; `src/asset_bundle.py:81-83`; `src/dataminer.py:1389-1391`; `src/progress_telemetry.py:55`; `src/gui.py:8177-8182` | Despite its field name, `build_manifest_targets()` populates `ManifestTarget.content_hash` from `getattr(item, "hash", "")` (the field-3 CDN pool token, NOT `content_md5`). Both `item_canonical_telemetry_id()` and `download_cdn_assets()` also key on `item.hash`, so real `AssetBundle(hash != content_md5)` already matches end-to-end. Add an explicit regression test to lock this invariant. |
| 4.2 | **Delta `stage2_needed` vs `download_cdn_assets(index_asset_inventory=bool(bundles))` & Fallback Settlement** (GPT P1 #4, Neon P1-5) | **Confirmed** | P1 | `src/gui.py:8187-8197` (`_download_delta_selection`); `src/dataminer.py:1563` (`download_cdn_assets`), `3138-3164, 3342-3356` (`_run_pipeline`, `_enqueue_conversion`) | `_download_delta_selection()` sets `stage2_needed = (profile != ALL)`, declaring `plan_proc = []` when `profile == ALL` and `enable_convert == False`. Yet `download_cdn_assets()` always passes `index_asset_inventory=bool(bundles)` (L1563), causing `_run_pipeline()` (`needs_stage2=True`) to grow `_proc_eligible` mid-run across Batch 1 and Batch 2! Conversely, once Delta pre-declares `stage2_needed=True` for `asset_bundle` targets, if `AssetInventory(...)` fails to open at L3141 (`inventory is None`, `needs_stage2=False`) with `enable_convert=False`, `_enqueue_conversion()` (L3346) skips `proc_settled`, stranding pre-declared bundles below 100%. |
| 4.3 | **`retry_failed()` `CdbFile(...)` Validation Parity Between Plan & Execution** (Neon P1-6) | **Confirmed** | P1 | `src/dataminer.py:2200-2206` vs `2330-2358` (`retry_failed`); `src/files/cdb_file.py:29-47` (`CdbFile.__init__`) | Upfront `"plan"` only checks `rsize > 0`, non-bool `size`/`truth_version`, and non-empty `content_md5`/`hash`, whereas `CdbFile(...)` also enforces 32-hex-char `content_md5`, `int(truth_version)` conversion, and `resolve_output_path()` traversal safety. An invalid CDB record enters `plan_dl_targets` (`N_dl += 1`) then gets skipped at L2351, preventing `dl_fraction` / `total_fraction` from ever reaching 100%. |
| 4.4 | **`retry_failed()` Paired Download+Conversion When `active.enable_convert=False`** (Neon P1-6) | **Confirmed** | P1 | `src/dataminer.py:2219-2244, 2408-2484` (`retry_failed`) | When a target has both `download` and `conversion` failure records and `active.enable_convert=False`, `"plan"` adds the target to `plan_proc_ids` (L2243). If the download retry settles as `"skipped"` (e.g. `DownloadMode.SKIP_ANY` accepting a size-mismatched local file) so `dl_settled` does not resolve `proc`, and Step 2 finds `raw_is_current == False`, L2473 (`elif paired_download_retry:`) logs a warning and returns without emitting `proc_settled`, stranding the target unresolved in `_proc_eligible`. |
| 4.5 | **`SoundFile`/`MovieFile` `raw_path` vs `_path` Canonical Normalization Parity** (Neon P1-6) | **Confirmed** | P1 | `src/progress_telemetry.py:17-56` (`canonical_telemetry_target_id`, `item_canonical_telemetry_id`); `src/dataminer.py:2207, 2241, 2360-2362, 2461-2463, 2508-2510, 2609` (`retry_failed`) | `item_canonical_telemetry_id()` normalizes paths via `Path(raw_path).as_posix()` (collapsing `./`, `//`, trailing `/`), whereas `canonical_telemetry_target_id()` only runs `.replace("\\", "/").strip()` and `retry_failed()` passes un-normalized `rpath` directly into `canonical_telemetry_target_id()` (L2207, L2241) while execution emits `item_canonical_telemetry_id(kind, item)` (L2609, L3184, L4151). Also `CdbFile.raw_path` skips `Path.as_posix()`. Normalizing inside `canonical_telemetry_target_id()` via `PurePosixPath` (and building retry targets via shared constructors) eliminates all drift. |
| 4.6 | **`ExternalProcessCancelledError` Classified as `failed_convert` in `retry_failed()` & `convert_local_files()`** (Neon P1-6) | **Confirmed** | P1 | `src/dataminer.py:444-445` (`_convert_target_worker`), `2580-2621` (`retry_failed`), `2748-2804` (`convert_local_files`) vs `3829-3848` (`_run_pipeline._process_conversion_result`) | Unlike `_run_pipeline`, neither `retry_failed()`'s conversion-only pass nor `convert_local_files()` checks for `ExternalProcessCancelledError` when `cancel_event.is_set()`. A cancelled conversion increments `failed_converts`, logs `[CONV-FAIL]`, and emits `proc_settled(outcome="failed_convert")`—incrementing `proc_resolved` on cancelled work instead of emitting `outcome="cancelled"`. |
| 5.1 | **`GradientProgressBar` `tk.Canvas` Missing `width=` (10c ≈ 378px / 567px@150% DPI)** (Neon P1-7) | **Confirmed** | P1 | `src/ui/progress_telemetry.py:106-112, 677-685, 721-750` (`GradientProgressBar`, `build_progress_telemetry_footer`); `src/gui.py:697` (`minsize(980, 680)`) | `tk.Canvas(...)` omits `width=`, defaulting to Tk's `10c` (~378px at 96 DPI, ~567px at 150% DPI). Placing two `GradientProgressBar` instances (`dl_bar`, `conv_bar`) side by side in `subbars_row` produces a requested width of ~1,120px at 100% DPI and ~1,500px at 150% DPI—exceeding `root.minsize(980, 680)` and risking clipping `Cancel` or forcing horizontal overflow. |
| 5.2 | **`subbars_row` `uniform` & Detail Label Widths** (Neon P1-7, P2-2) | **Confirmed** | P2 | `src/ui/progress_telemetry.py:713-759` (`build_progress_telemetry_footer`) | `subbars_row` columns 1 and 4 lack `uniform="subbar"`, and `dl_detail_var`/`conv_detail_var` `ttk.Label`s lack fixed `width=`. Changing byte/count string lengths causes horizontal bar jitter and asymmetric `DL`/`Conv` bar widths. |
| 5.3 | **`_flush_relayout()` `winfo_width() == 1` Unmapped Trap** (Neon P2-2) | **Confirmed** | P2 | `src/ui/progress_telemetry.py:141-170` (`GradientProgressBar._on_configure`, `_flush_relayout`) | Unmapped Tk widgets return `winfo_width() == 1` (truthy!), so `int(self._canvas.winfo_width() or self._width_hint)` evaluates to `1`, clamping `self._width_hint` to `8` and `self._height` to `6`. Must require `raw > 1` before overriding `_width_hint` / `_height`. |
| 5.4 | **Narrow-Width Slice `x1` Border Overflow** (Neon P2-2) | **Confirmed** | P2 | `src/ui/progress_telemetry.py:199-204` (`GradientProgressBar._relayout`) | When `inner_w < 48`, the final slice(s) compute `x0 == ix1`, and `if x1 <= x0: x1 = x0 + 1` pushes `x1 == ix1 + 1`, painting past the inner bounds over the right border. Must clamp `x0 <= ix1 - 1` and `x1 <= ix1`. |
| 5.5 | **`_on_container_map` Missing Tray/Minimized Guard (`can_resume`)** (Neon P2-3) | **Confirmed** | P2 | `src/ui/progress_telemetry.py:403-451, 611-614` (`ProgressTelemetryFooter._on_container_map`); `src/gui.py:1833-1839, 10398-10406` (`_on_root_mapped`) | `_on_root_mapped` guards against `_in_tray` and `_is_window_minimized()`, but `ProgressTelemetryFooter._on_container_map` unconditionally calls `self.set_paused(False)`, allowing spurious `<Map>` events while minimized/in-tray to restart the 90ms animation timer. |
| 5.6 | **Explicit `btn_cancel` Tooltip Missing in Footer Builder** (Neon P2-4) | **Confirmed** | P2 | `src/ui/progress_telemetry.py:778-815` (`build_progress_telemetry_footer`) | `build_progress_telemetry_footer()` registers explicit tooltips for `btn_minimize_tray`, `signal_canvas`, `total_bar.canvas`, `dl_bar.canvas`, and `conv_bar.canvas`, but omits `btn_cancel` (leaving standalone footer instances without a Cancel tooltip and relying on text-key fallback in `gui.py`). |
| 5.7 | **`_start_delta_update()` Missing `DatabaseUpdater.set_telemetry()`** (Neon P2-5) | **Confirmed** | P2 | `src/gui.py:7505-7511` (`_start_delta_update`) vs `4321-4322` (`_start_master_db_update`) | `_start_delta_update()` calls `DatabaseUpdater.for_settings(self.settings, active_db).ensure_latest(...)` without attaching `callbacks.transfer_mailbox` via `updater.set_telemetry(...)`. |
| 5.8 | **`docs/ledger/DELTA_AND_GUI.md` Stale Legacy Anchoring Text** (GPT P2-2) | **Confirmed** | P2 | `docs/ledger/DELTA_AND_GUI.md:62-67` | L67 still describes the legacy single-bar download-anchor heuristic as the active primary behavior rather than a fallback when telemetry widgets are absent; L63–L65 also need updates to reflect the polished contracts. |
| 5.9 | **Robo Ninon / Custom HTTPS `DatabaseUpdater` Ignores `_telemetry`** | **New Finding** | P2 | `src/db_updater.py:812-820` (`inspect_remote`), `1324-1353` (`_download_and_install_locked`) | `DatabaseUpdater._telemetry` is wired into `RobustDownloader` for Official CDB (`L704`, `L1117`), but the direct `urllib` HTTPS path (`_open_https_url`) for Robo Ninon / Custom Master DB never calls `begin_http()`/`end_http()`, leaving `active_http_count == 0` in the connection signal tooltip during non-CDB DB checks/downloads. |
| 5.10 | **`_show_metadata_unity_cross_reference()` Single-Bundle Download Missing `pipeline_mode=True`** | **New Finding** | P2 | `src/gui.py:5441-5516` (`_show_metadata_unity_cross_reference` → `_inspect_selected_bundle`) | Calls `dm.download_cdn_assets([target], ...)` and `_on_pipeline_finished(summary)`, yet calls `_run_in_background(..., show_log=True)` without `pipeline_mode=True` (unlike the other two `download_cdn_assets` callers at L5859 and L6130). Adding `pipeline_mode=True` keeps sub-bar presentation consistent. |
| 5.11 | **Pipeline Returning 0 Targets / Unmatched Delta Target Settlement** | **New Finding** | P2 | `src/gui.py:8740-8765` (`_handle_ui_event("done")`); `src/dataminer.py:3109-3111` (`_run_pipeline`) | When a `pipeline_mode=True` run matches 0 targets (`datamine()` returns early at L3111 before `batch_start`), `tel_state._mode` remains `"indeterminate"`. Without transitioning indeterminate single-bar/empty-pipeline runs cleanly on `"done"` (`not was_cancelled` → 100% / `"Complete"` or `"0.00%"` on cancel/error), `progress_pct_var` remains stuck at `"..."`. |

---

## 2. Minimal Patch Plan (Single Polish Commit, Version `1.0.111`)

Keep `src/__init__.py`, `README.md`, and `LEDGER.md` strictly at `1.0.111`. Apply all fixes in one focused commit across the 7 files below.

### 2.1 `src/downloader.py`
1. **Add `weakref` import and `target_id: str = ""` on `InFlightTransfer` (`L21-L29`):**
   - `InFlightTransfer(token, name, bytes_written, expected_bytes, updated_at, target_id="")`.
2. **Thread `target_id` through `TransferTelemetryMailbox` (`L73-L118`):**
   - `start_transfer(self, token, name, expected_bytes=0, *, target_id="")`
   - `update_transfer(self, token, name, bytes_written, expected_bytes=0, *, target_id="")`
   - `reset_transfer(self, token)` preserves `existing.target_id`.
3. **Add GC-safe `weakref.finalize` to `RobustDownloader.get(stream=True)` (`L343-L366`):**
   - Create a cycle-free `_release_http(lock, released_flag, tel)` closure capturing **zero** reference to `resp`.
   - Attach `finalizer = weakref.finalize(resp, _release_http)` and call `finalizer()` in `_tracked_close`'s `finally:` block (idempotent + thread-safe).
4. **Fix pre-`try` leak, backoff `inflight_count`, and `target_id` plumbing in `RobustDownloader.download()` (`L368-L562`):**
   - Add keyword parameter `target_id: str = ""` to `download()`.
   - Run `dest.parent.mkdir(parents=True, exist_ok=True)` and `part_path = self._create_part_path(dest)` **before** entering `try:` and **without** pre-starting an inflight slot.
   - Inside the per-attempt loop (`for attempt in range(1, attempts + 1):`), pair `begin_http()` + `start_transfer(transfer_token, transfer_label, expected_size, target_id=target_id)` with `finish_transfer(transfer_token)` + `end_http()` inside the per-attempt `try ... finally` block (and pass `target_id=target_id` to `update_transfer()`).
   - Result:
     - `mkdir()` / `_create_part_path()` errors can never leak a mailbox token.
     - During retry backoff `time.sleep()`, both `active_http_count == 0` AND `inflight_count == 0`.
     - On attempt 2+, a fresh transfer slot starts at `bytes_written = 0`.
     - Outer `finally:` still unlinks `part_path`.

### 2.2 `src/abc/abstract_manifest_file.py`
1. Add optional keyword argument `target_id: str = ""` to `AbstractManifestFile.download()` (`L46-L82`) and forward `"target_id": target_id` in `download_options` to `dl.download(...)`.
2. Leave `AbstractManifest.download()` (`src/manifests/abstract_manifest.py:136-161`) passing default `target_id=""` so manifest fetches pulse `active_http_count` without entering pipeline target byte/unit attribution.

### 2.3 `src/progress_telemetry.py`
1. **Normalize paths consistently in `canonical_telemetry_target_id()` (`L17-L34`):**
   - Import `PurePosixPath` and normalize non-empty `raw_norm` with `PurePosixPath(raw_norm).as_posix()` (collapsing `./`, `//`, trailing `/`, matching `item_canonical_telemetry_id()` across Windows and POSIX).
2. **Add `failed: bool = False` to `TelemetrySnapshot` (`L98-L121`) and `PipelineTelemetryState` (`L127-L141`):**
   - Add `self._failed: bool = False`.
   - Add `mark_failed(self, *, run_token: int | None = None) -> None` setting `self._failed = True`.
   - In `handle_event("run_finished")`: support `failed` flag (`if event.get("failed"): self._failed = True`); if neither `cancelled` nor `failed`, set `self._completed = True`.
3. **Rewrite `PipelineTelemetryState.snapshot()` (`L263-L433`) for target-scoped attribution, work-unit `Total`, and truthful cancel/fail:**
   - Include `failed=self._failed` on every returned `TelemetrySnapshot`.
   - When `self._mode in {"idle", "indeterminate", "single"}` and no pipeline targets exist:
     - If `self._cancelled or self._failed`: do not report `mode="indeterminate"` as active; reflect `cancelled`/`failed` cleanly.
   - For pipeline mode:
     - Build `matched_inflight: dict[str, InFlightTransfer]` strictly from transfers where `transfer.target_id` is non-empty, `in self._dl_targets`, and `not in self._dl_settled` (skipping all transfers when `self._cancelled or self._failed or self._completed`). If duplicate transfers share a `target_id`, keep the one with greater `bytes_written`.
     - **Per-target loop** over `self._dl_targets.items()`:
       - If `expected_size > 0`:
         - `known_total += expected_size`, `known_count += 1`.
         - If settled: `settled_known_bytes += expected_size`, `dl_work_units += 1.0`.
         - Else if `tid in matched_inflight`:
           - `written = max(0, int(tr.bytes_written))`
           - `cap = max(0, int(expected_size * 0.99))`
           - `inflight_known_bytes += min(written, cap)`
           - `dl_work_units += min(0.99, written / float(expected_size))`
       - Else (`expected_size == 0`, unknown-size pool — **never** touches `inflight_known_bytes`):
         - `unknown_count += 1`.
         - If settled: `settled_unknown_count += 1`, `dl_work_units += 1.0`.
         - Else if `tid in matched_inflight`:
           - `written = max(0, int(tr.bytes_written))`
           - `exp = max(0, int(tr.expected_bytes))`
           - If `written > 0`:
             - If `exp > 0 and written <= exp`: `u = min(0.95, written / float(exp))`
             - Else: `u = min(0.95, written / float(max(written + 64 * 1024, exp)))`
             - `inflight_unknown_units += u`
             - `dl_work_units += u`
     - **Bar 2 (`DL`)** remains byte-weighted (`dl_bytes_done / known_total`, or blended with `unknown_ratio` for mixed/unknown batches).
     - **Bar 1 (`Total`)** uses the strict per-target work-unit formula:
       ```python
       raw_total = (dl_work_units + proc_resolved) / float(total_denom)
       ```
     - **Monotonicity vs truthful cancel/fail:**
       - If `self._cancelled or self._failed`: return settled `raw_dl_fraction` and settled `raw_total` directly (bypassing `_max_dl_fraction` / `_max_total_fraction` watermarks from discarded `.part` bytes).
       - Else (active/completed): update and apply `_max_dl_fraction` and `_max_total_fraction` as before.

### 2.4 `src/dataminer.py`
1. **Pass `target_id` in `_run_pipeline._download_item()` (`L3283`):**
   - `status = item.download(downloader=dl, mode=item_mode, quiet=True, target_id=item_canonical_telemetry_id(kind, item))`.
2. **Fallback `proc_settled` when `AssetInventory` fails to open (`L3342-L3356`):**
   - In `_run_pipeline._enqueue_conversion()`: change `if kind == "asset_bundle" and needs_stage2:` to `if kind == "asset_bundle" and (needs_stage2 or index_asset_inventory):`, emitting `outcome="skipped_convert" if needs_stage2 else "inventory_failed"`. (Safe no-op in `PipelineTelemetryState._resolve_proc_locked` if the target was not pre-declared in `_proc_eligible`; guarantees 100% settlement when Delta pre-declares bundles and `AssetInventory` fails to open under `enable_convert=False`.)
3. **Emit `proc_settled(outcome="cancelled")` cleanly in `_run_pipeline._process_conversion_result()` (`L3829-L3848`):**
   - When returning early on `ExternalProcessCancelledError`, emit `proc_settled(target_id=..., outcome="cancelled")` (marks state cancelled without incrementing `proc_resolved`).
4. **Fix `retry_failed()` upfront plan / execution parity (`L2155-L2649`):**
   - Extract a small helper `_build_retry_cdb_file(record, base_dir, fallback_version)` that invokes `CdbFile(...)` directly, and call it in **both** the upfront plan (`L2200-L2206`) and execution (`L2330-L2358`) so every invalid CDB record (bad MD5, non-int `truth_version`, unsafe path, non-positive/bool size) is excluded identically from both `N_dl` and execution.
   - Build target objects (or normalize via `item_canonical_telemetry_id`) consistently for `AssetBundle`, `CdbFile`, `SoundFile`, `MovieFile` across upfront plan and execution.
   - In `cdn_conversion_groups` (`L2473-L2481`, `elif paired_download_retry:`): emit `proc_settled(target_id=item_canonical_telemetry_id(kind, item), outcome="failed_download", name=item.name)` so paired download+conversion retries under `active.enable_convert=False` cannot stall unresolved when `raw_is_current` is `False` (e.g., `SKIP_ANY`).
   - In `retry_failed()` conversion-only pass (`L2580-L2621`) and `convert_local_files()` (`L2748-L2804`): detect `ExternalProcessCancelledError` when `cancel_event is not None and cancel_event.is_set()` (matching `_run_pipeline._process_conversion_result` L3829–L3848), set `cancelled = True`, skip `failed_converts` / `[CONV-FAIL]`, keep records untouched, and emit `proc_settled(target_id=..., outcome="cancelled")`.

### 2.5 `src/db_updater.py`
1. In `inspect_remote()` (`L817-L820`) and `_download_and_install_locked()` (`L1323-L1354`), wrap `_open_https_url(...)` and response streaming with `if tel is not None: tel.begin_http()` / `finally: if tel is not None: tel.end_http()` so Robo Ninon and Custom HTTPS Master DB operations accurately drive `active_http_count`.

### 2.6 `src/ui/progress_telemetry.py`
1. **`GradientProgressBar` (`L81-L215`):**
   - Add `width: int = 80` parameter (default compact requested width; `total_bar` uses `width=120`, `dl_bar`/`conv_bar` use `width=80`), pass `width=self._requested_width` to `tk.Canvas(...)` (`L106-L112`), and initialize `self._width_hint = max(8, int(width))`.
   - In `_on_configure()` (`L149-L152`) and `_flush_relayout()` (`L165-L170`): only accept `width` when `> 1` and `height` when `> 1`; otherwise fall back to `self._width_hint` / `self._height`.
   - In `_relayout()` (`L199-L204`): clamp slice coords strictly inside `[ix0, ix1]`:
     ```python
     x0 = min(ix1 - 1, max(ix0, ix0 + round((idx * inner_w) / n)))
     x1 = min(ix1, max(x0 + 1, ix0 + round(((idx + 1) * inner_w) / n)))
     ```
2. **`ProgressBarFacade` (`L339-L398`):**
   - Add `reset(self, *, mode="determinate", value=0.0, maximum=100.0)` to clear stale `_state` between runs.
   - Add optional `on_single_bar_change: Callable[[str, float, float], None] | None = None` callback (wired by `gui.py` to `self._pipeline_telemetry.set_single_bar(...)`) so direct `progress_bar.configure(...)` / `start()` / `stop()` calls stay synchronized with `PipelineTelemetryState` across 60ms `_drain_queue()` polls.
3. **`ProgressTelemetryFooter` (`L400-L621`):**
   - Add `can_resume: Callable[[], bool] | None = None` to `__init__()` and `build_progress_telemetry_footer()`. Guard `_on_container_map()` with `if self._can_resume is not None and not self._can_resume(): return`.
   - Add `reset_for_run(self, *, pipeline_mode: bool, indeterminate: bool)` that resets `self._facade.reset(...)`, zeroes `total_bar`/`dl_bar`/`conv_bar` to `0.0`, resets `dl_detail_var` (`"Preparing..."` if `pipeline_mode and indeterminate` else `"0/0"`), `conv_detail_var` (`"Waiting..."` if `pipeline_mode and indeterminate` else `"Disabled / Raw only"`), `total_pct_var` (`"..."` if `indeterminate` else `"0.00%"`), sets `subbars_visible`, and syncs `_indeterminate` / signal idle state cleanly.
   - In `apply_snapshot()` (`L517-L560`):
     - Do not re-enable `_indeterminate = True` when `snapshot.cancelled or snapshot.failed or snapshot.completed`.
     - When `snapshot.mode == "single"`: update `total_bar.set_fraction(snapshot.total_fraction)`.
     - When `snapshot.mode == "pipeline"` and `(snapshot.cancelled or snapshot.failed)`: still render truthful settled `total_fraction`, `dl_fraction`, `proc_fraction`, and `total_pct_var`.
4. **`build_progress_telemetry_footer()` (`L623-L817`):**
   - Pass explicit `width=120` to `total_bar` and `width=80` to `dl_bar` and `conv_bar`.
   - Configure `subbars_row.columnconfigure(1, weight=1, uniform="subbar")` and `subbars_row.columnconfigure(4, weight=1, uniform="subbar")`.
   - Give `dl_detail_label` a compact fixed `width=24` and `conv_detail_label` `width=19` (both `anchor="w"`) so `980x680` @ 100% and 150% DPI stay jitter-free and within width budget.
   - Register explicit `bind_tooltip(btn_cancel, ...)` inside `if bind_tooltip is not None:` (`L778-L815`).

### 2.7 `src/gui.py`
1. **Footer wiring (`L1833-L1846`):**
   - Pass `can_resume=lambda: not (getattr(self, "_in_tray", False) or self._is_window_minimized())` into `build_progress_telemetry_footer(...)`.
   - Bind `self.progress_bar.set_single_bar_observer(...)` (or sync in `_handle_ui_event`) so `ProgressBarFacade` changes reflect in active `self._pipeline_telemetry`.
2. **`_start_delta_update()` (`L7505-L7511`):**
   - Instantiate `updater = DatabaseUpdater.for_settings(self.settings, active_db)` and call `if hasattr(updater, "set_telemetry"): updater.set_telemetry(getattr(callbacks, "transfer_mailbox", None))` before `updater.ensure_latest(...)`.
3. **`_download_delta_selection()` (`L8187-L8197`):**
   - Set `stage2_needed = True` (matching `download_cdn_assets()`'s `index_asset_inventory=bool(bundles)` for all Delta `asset_bundle` targets; `compute_proc_eligible()` scopes `needs_stage2` strictly to `asset_bundle`).
4. **`_show_metadata_unity_cross_reference()` (`L5511`):**
   - Pass `pipeline_mode=True` to `_run_in_background(...)` for consistency with the other `download_cdn_assets` entrypoints.
5. **`_run_in_background()`, `_handle_ui_event()`, and `_drain_queue()` (`L8513-L8850`):**
   - In `_run_in_background()`:
     - Flush any stale activity events from `self._ui_queue` before incrementing `_run_token` (or drop any queued `"stage"`/`"progress"` event whose tagged `run_token != self._run_token`, while keeping `_handle_ui_event()` backward-compatible with untagged payloads used by existing unit tests such as `tests/test_pipelined_dataminer.py:897`).
     - Reset `footer.reset_for_run(pipeline_mode=bool(pipeline_mode), indeterminate=(initial_plan is None))` and reset `stats_var` for pipeline runs (`"DL: 0  |  SKIP: 0  |  FAIL DL: 0  |  CONV: 0  |  FAIL CONV: 0"`).
   - In `_handle_ui_event("progress")` single-bar branch (`L8650-L8671`):
     - Call `tel_state.set_single_bar(mode="determinate", value=done, maximum=tot, run_token=self._run_token)` so the 60ms `_drain_queue()` poll preserves determinate single-bar progress instead of reverting to `"indeterminate"`.
   - In `_handle_ui_event("done")` (`L8740-L8765`):
     - If `tel_state` is in `"indeterminate"` (single-bar or 0-target pipeline):
       - On cancel: `tel_state.set_single_bar(mode="determinate", value=0.0, maximum=100.0)` and `self.progress_pct_var.set("Cancelled")`.
       - On clean finish: `tel_state.set_single_bar(mode="determinate", value=100.0, maximum=100.0)` and `self.progress_pct_var.set("100%")` (then `cb(res)` may refine the text, e.g., `"Complete"` or `"100.00%"`).
     - Apply final `tel_state.snapshot(None)` BEFORE calling `cb(res)` so `_done` callbacks that set `progress_bar` / `progress_pct_var` always win cleanly.
   - In `_handle_ui_event("error")` (`L8766-L8786`):
     - Call `tel_state.mark_failed()` (NOT `tel_state.mark_cancelled()`!).
     - If `p_snap.mode == "pipeline"`: render truthful settled fraction (`self.progress_pct_var.set(f"{p_snap.total_fraction * 100.0:.2f}%")`); if `"indeterminate"` / `"single"`, show settled single-bar fraction (or `0.0` / `"Failed"` if indeterminate) rather than stale Run 1 `100%`.

### 2.8 `docs/ledger/DELTA_AND_GUI.md`
- Update lines `62-67` to reflect:
  - Target-scoped `InFlightTransfer.target_id`, backoff-sleep inflight slot removal, `weakref.finalize` on `get(stream=True)`, and `DatabaseUpdater` HTTP telemetry across all providers.
  - Per-target work-unit Bar 1 (`Total`) vs byte-weighted Bar 2 (`DL`), distinct `failed: bool` (`mark_failed()`), truthful settled fractions on cancel/fail without watermark leakage.
  - `can_resume` tray guard on `<Map>`, compact requested canvas widths + `uniform` sub-bar columns, single-bar `set_single_bar()` sync with `_drain_queue()`, and `reset_for_run()` cross-run hygiene.
  - Clarify on L67 that the legacy download-anchor heuristic applies only as a fallback when telemetry widgets are absent.

---

## 3. Targeted Regression Test Plan (`tests/test_progress_telemetry.py`)

All headless tests run identically on Windows and Ubuntu CI (`python -m unittest discover -s tests -v`); the real-Tk geometry test runs automatically on Windows CI (and locally) and skips gracefully only when no display is available on headless Ubuntu.

### 3.1 Headless State-Machine & Math Tests (`PipelineTelemetryStateTests`)
1. **`test_unequal_size_batch_work_unit_total_vs_byte_weighted_dl`:**
   - Plan `[("small", 100), ("large", 900)]`, `proc_ids=["small", "large"]`.
   - Settle `"small"` (100 B): assert `dl_fraction == 0.10`, `total_fraction == 0.25` (1.0 / 4), `proc_fraction == 0.0`.
   - Separate state: settle `"large"` (900 B): assert `dl_fraction == 0.90`, `total_fraction == 0.25` (1.0 / 4).
   - In-flight `"large"` at 450 B with `"small"` settled & converted: assert `dl_fraction == 0.55` (`550/1000`), `total_fraction == 0.625` (`(1.0 + 0.5 + 1.0) / 4`).
2. **`test_cancel_and_fail_clear_inflight_watermarks_and_distinguish_failed_flag`:**
   - Single target `[("big", 1000)]`, `proc_ids=[]`. Poll `snapshot()` with `InFlightTransfer(..., target_id="big", bytes_written=950, expected_bytes=1000)` → assert `dl_fraction == 0.95`, `total_fraction == 0.95`.
   - Call `mark_cancelled()` and poll `snapshot(None)`: assert `cancelled is True`, `failed is False`, `dl_fraction == 0.0`, `total_fraction == 0.0`.
   - Repeat with a second state calling `mark_failed()`: assert `failed is True`, `cancelled is False`, `dl_fraction == 0.0`, `total_fraction == 0.0`.
3. **`test_target_scoped_inflight_prevents_unknown_content_length_and_manifest_pollution`:**
   - Plan `[("k1", 1000), ("u1", 0)]`, `proc_ids=[]`.
   - Poll with `InFlightTransfer(token=1, name="u1", target_id="u1", bytes_written=1000, expected_bytes=5000)` + uncached manifest `InFlightTransfer(token=2, name="story_assetmanifest", target_id="", bytes_written=900, expected_bytes=1000)`:
     - Assert `dl_bytes_done == 0` (neither `u1`'s `Content-Length` nor the manifest pollutes `k1`'s known-byte pool!).
     - Assert `0.0 < dl_fraction < 0.5` (`u1` contributes only to the unknown-size half, and manifest contributes 0).
     - Assert `active_http_count` still reflects the manifest's active HTTP request.
4. **`test_canonical_target_id_normalizes_paths_and_matches_real_assetbundle_hash_vs_md5`:**
   - Assert `canonical_telemetry_target_id("sound", "./v//vo_001.awb", "h1", "") == item_canonical_telemetry_id("sound", SoundFile("v/awb/vo_001.awb", "h1", 100, raw_path="v/vo_001.awb"))`.
   - Build a real `ManifestTarget` via `build_manifest_targets()` from an `AssetBundle("a/story.unity3d", "pool_tok_333", 500, content_md5="a" * 32, manifest_name="a_story_assetmanifest")` and assert Delta's `canonical_telemetry_target_id(...)` equals `item_canonical_telemetry_id("asset_bundle", bundle)`.

### 3.2 Downloader & DB Updater Hygiene Tests (`TransferTelemetryMailboxTests`)
5. **`test_download_mkdir_and_mkstemp_failure_does_not_leak_inflight_token`:**
   - Patch `RobustDownloader._create_part_path` (and separately `Path.mkdir`) to raise `PermissionError` → assert exception propagates and `mailbox.snapshot().inflight == ()` and `active_http_count == 0`.
6. **`test_retry_backoff_sleep_has_zero_active_http_and_zero_inflight_slots`:**
   - Update/extend existing retry-backoff test (`L326-L359`) to assert during `time.sleep()`: `snap.active_http_count == 0` AND `snap.inflight == ()` (`inflight_count == 0`), then attempt 2 succeeds cleanly.
7. **`test_get_stream_gc_releases_active_http_without_explicit_close`:**
   - Call `resp = dl.get(url, stream=True)`, verify `active_http_count == 1`, `del resp`, `gc.collect()` → assert `active_http_count == 0` (no reference cycle preventing GC).
8. **`test_db_updater_https_telemetry_tracks_non_cdb_providers`:**
   - Attach `TransferTelemetryMailbox` to `DatabaseUpdater` with Robo Ninon provider, mock `_open_https_url` to inspect `mailbox.snapshot().active_http_count == 1` inside `inspect_remote()` and `_download_and_install_locked()`, and assert `0` afterward (including on error).

### 3.3 Delta & `retry_failed()` / `convert_local_files()` Parity Tests (`DataminerTelemetryParityTests`)
9. **`test_delta_all_profile_no_convert_fixed_denominator_and_inventory_open_failure_fallback`:**
   - Run `_download_delta_selection` (headless) with `asset_content_profile=ALL`, `enable_convert=False`, 1 `other` bundle + 1 `changed` bundle: assert `n_proc == 2` upfront and stays constant (`2`) across both `download_cdn_assets` batches, reaching `1.0` monotonically.
   - Repeat with `AssetInventory` patched to raise `sqlite3.OperationalError` on open: assert `proc_resolved == 2`, `total_fraction == 1.0` (does not stall at 50%).
10. **`test_retry_failed_invalid_cdb_record_excluded_from_plan_denominator`:**
    - Queue 1 valid sound + 1 invalid CDB record (`content_md5="bad"` or traversal path `../bad.cdb`): assert upfront `"plan"` declares `n_dl == 1` (excluding invalid CDB) and completion reaches `total_fraction == 1.0`.
11. **`test_retry_failed_paired_download_conversion_enable_convert_false_skip_any_settles`:**
    - Queue paired `download` + `conversion` records for one `SoundFile` with `active.enable_convert=False`, `download_mode=SKIP_ANY`, stale size-mismatched file on disk: assert `raw_is_current` is `False`, warning is logged, `proc_settled` still resolves the paired unit, and `total_fraction == 1.0`.
12. **`test_retry_failed_and_convert_local_files_classify_external_process_cancel_honestly`:**
    - Run `retry_failed()` conversion-only pass and `convert_local_files()` with `cancel_event.set()` and worker returning `ExternalProcessCancelledError`: assert `failed_converts == 0`, `summary.cancelled is True`, emitted telemetry uses `outcome="cancelled"`, and `proc_resolved == 0` (`total_fraction < 1.0`).

### 3.4 GUI Single-Bar, Cross-Run & Footer Widget Tests (`ProgressTelemetryUITests`)
13. **`test_single_bar_progress_survives_60ms_drain_queue_and_run1_to_run2_has_no_stale_state`:**
    - Headless `KyoukaAssetExplorerApp`:
      - Run 1 (single-bar job) finishes at `100%` (setting `progress_bar` to `value=100`).
      - Run 2 (single-bar job) emits `("progress", ("Explorer", 3, 10, "m3", DatamineSummary()))`, then `_drain_queue()` runs multiple times: assert `total_bar.set_fraction` stays `0.3` and `footer._indeterminate` stays `False` (no 60ms overwrite!).
      - Run 3 (indeterminate single-bar job) raises an exception (`"error"`): assert `tel_state.snapshot().failed is True`, `cancelled is False`, `total_bar` does NOT jump to `1.0` from Run 1's stale `facade._state["value"]`.
      - Run 4 (pipeline Run 1 finishes at 100%, then pipeline Run 2 starts with `initial_plan=None`): assert `dl_bar` and `conv_bar` reset to `0.0`, `dl_detail_var`/`conv_detail_var` reset (not Run 1's counts), and stale Run 1 queued `"progress"` events in `_ui_queue` are ignored.
14. **`test_gradient_bar_unmapped_winfo_1_and_narrow_width_slice_clamping`:**
    - Mock `winfo_width() == 1, winfo_height() == 1` during `_flush_relayout()`: assert `_width_hint` does NOT shrink to `8` (preserves prior hint).
    - Call `_relayout(width=20, height=12)` with `segments=48`: assert every slice satisfies `ix0 <= x0 < x1 <= ix1` (zero right-border overflow).
15. **`test_container_map_respects_can_resume_tray_guard_and_btn_cancel_tooltip`:**
    - Construct `ProgressTelemetryFooter(..., can_resume=lambda: False)`: pause for tray, fire `_on_container_map(SimpleNamespace(widget=container))` → assert `footer._paused is True` and no animation timer is scheduled; flip `can_resume` to `True`, fire `_on_container_map` → assert animation resumes.
    - Verify `btn_cancel` is registered in `bind_tooltip` inside `build_progress_telemetry_footer()` with non-empty English text.
16. **`test_start_delta_update_attaches_telemetry_to_db_updater`:**
    - Headless `_start_delta_update()` test verifying `DatabaseUpdater.set_telemetry(callbacks.transfer_mailbox)` is called before `ensure_latest()`.
17. **`test_real_tk_footer_geometry_at_980x680_and_150_percent_dpi` (extends `test_real_tk_smoke_skipped_when_headless`):**
    - Real `tk.Tk()` (skipped cleanly if headless), set `root.geometry("980x680")`, show `subbars_row` with realistic long text (`"999.9 MiB/1.2 GiB · 1,234/2,000"` and `"Disabled / Raw only"`), call `root.update_idletasks()`:
      - Assert `container.winfo_reqwidth() <= 960` at default scaling (`1.0x`) AND at `root.tk.call("tk", "scaling", 2.0)` (~150% DPI on 96-DPI baseline) that `dl_bar`, `conv_bar`, `btn_minimize_tray`, and `btn_cancel` all have positive width and fit within the 980px width budget without clipping.
      - Assert `btn_cancel` is in `bound_widgets`.
