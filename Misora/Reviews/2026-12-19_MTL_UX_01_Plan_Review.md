# Lead Plan Review & Binding Addendum — `MTL-UX-01` (Issue #53)

- **Date:** 2026-12-19 (WIB)
- **Reviewer:** Misora Lead Project AI
- **Reviewed Plan:** `ImaterialC/A` `Misora/Plans/2026-12-19_MTL_UX_01_Implementation_Plan.md` (`4276e148bdff53636e2e6c71250d443f7d412181`)
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` `main@7cdce410341b520f704474ca1722bc1ad1c76e68` (`__version__ = "1.4.15.38"`, unchanged)
- **Tracking Issue:** `ImaterialC/Misora-Editor` Issue #53
- **Verdict:** **`READY WITH BINDING ADDENDUM (6 Mandatory Technical Adjustments)`**

---

## 1. Direct Source Audit Summary

The finalized plan (`4276e148`) is grounded against live `main@7cdce410` and local `C:\Tool\YOJET\` runtime sources. All four scoped components (`PA-05a` / `DEC-28` non-blocking decode-failure bypass, Sugoi v4 / YOJET wire compatibility, ATLAS V14 Auto-Detect + `dir\python.exe` normalization + inline validation, and unified `OptionsSettingsModal` MTL tab + non-truncated `MtlDrawerMixin` card errors) are coherent, cleanly scoped off `main@7cdce410`, and properly isolated from Draft PR #50 (`feature/gloss-01@54e2ac4d`).

Direct verification of `core/xuat_index.py`, `ui/xuat_cache.py`, `misora.py`, `core/mtl_plugins/http_transport.py`, `core/mtl_plugins/sugoi_plugin.py`, `core/mtl_plugins/atlas_supervisor.py`, `ui/dialogs/mtl.py`, `ui/dialogs/options_modal.py`, `ui/mixins/mtl_drawer.py`, and existing CI/live-Tk tests (`test_pa05a`, `test_pa05b`, `test_mecab_ruby`, `test_mod_12`, `test_bugfix_w2b`, `test_v15_s04`, `test_pa05a_live_tk`) uncovered **6 concrete traps** that must be resolved during implementation.

---

## 2. Binding Technical Adjustments (Mandatory for Implementation)

### Adjustment 1 — Separate Blocking Failures from Non-Blocking Decode Warnings (`core/xuat_index.py`, `misora.py`, `ui/xuat_cache.py`)
- **Verified Trap:** On `main@7cdce410`, `CacheSnapshot.total_failure_count()`, `failure_details()`, `first_failure_summary()`, and `diagnostic_lines()` iterate `idx.skipped_files`, and `misora.py:13815` (`_poll_xuat_index_queue`) gates blocking error logs on `if not snapshot.complete or total_fail > 0:`. Because decode-skipped files must remain in `idx.skipped_files` to preserve `files_scanned == len(files_indexed) + len(skipped_files)` (`test_stab_w1_07`, `test_v15_s07`, `test_v15_s11b`, and `ImportFromXUATDialog` `Skipped: N`), leaving `total_failure_count()` reading `idx.skipped_files` would misclassify `ScanHealth.PARTIAL` as a blocking failure (`"XUAT scan incomplete (1 failure(s)): "`).
- **Required Fix:**
  - On `XuatIndex`, track both `self.decode_skipped_files: List[Tuple[Path, str]] = []` and `self.blocking_skipped_files: List[Tuple[Path, str]] = []` (still appending both to `self.skipped_files` so accounting stays exact). Include `previous.decode_skipped_files == idx.decode_skipped_files` and `previous.blocking_skipped_files == idx.blocking_skipped_files` in `_scan()` incremental-reuse equality.
  - Scope `total_failure_count()`, `failure_details()`, `first_failure_summary()`, and `diagnostic_lines()` strictly to **blocking failures** (`blocking_skipped_files` + `not idx.complete` fallback).
  - Scope `decode_warning_count()`, `decode_warning_details()`, `first_warning_summary()`, and `warning_diagnostic_lines()` strictly to **`decode_skipped_files`**.
  - In `misora.py:_poll_xuat_index_queue()`: log blocking failures when `not snapshot.complete or total_fail > 0`, and independently log non-blocking decode warnings when `n_warn = snapshot.decode_warning_count() > 0` (so mixed blocking + decode-warning scans report both cleanly). Call `mgr.complete(...)` with `first_warning_summary()` when `snapshot.complete and n_warn > 0`; call `mgr.fail(...)` only when `not snapshot.complete`.
  - In `ui/xuat_cache.py`: `ScanReportDialog` displays both blocking failures (if any) and decode-skipped warnings (if any), restores `previous = parent.grab_current()` on close, and breaks `app` references on destroy.

### Adjustment 2 — Preserve `OptionsSettingsModal` Existing Test Contracts (`ui/dialogs/options_modal.py`)
- **Verified Traps:**
  1. `tests/test_mecab_ruby_headless_contract.py` (`test_disabling_mecab_clears_all_surface_inflight_keys_and_options_cancel_releases_hold`) instantiates a bare `Modal` stub lacking any new `_mtl_*` attributes and calls `OptionsSettingsModal._clear_page(modal)` directly. Unchecked access to new `_mtl_*` attributes or methods in `_clear_page()` / `close()` / `_refresh_modal_theme()` will fail hosted CI with `AttributeError`.
  2. `tests/test_v15_s04_layout_drawer_controls.py` opens `_open_options_dialog("mtl")` and asserts `[w for w in _collect_descendants(modal.window) if isinstance(w, ttk.Checkbutton) and str(w.cget("text")) == "DeepL"]` exists.
  3. `tests/test_pa05a_live_tk.py` asserts `modal._trace_ids` becomes completely empty after switching away from `"mtl"` (`show_category("debug")`), and `test_mecab_ruby_headless_contract.py` asserts exact 5-tuple `CATEGORIES` and `"Offline Plugins" not in options_modal.py`.
- **Required Fix:**
  - Keep a compact top **"MTL Drawer Cards"** checkbutton grid inside `_build_mtl_xuat()` using `ttk.Checkbutton` with exact engine-name labels (so `"DeepL"`, etc. remain discoverable and drawer visibility is toggleable at a glance without clicking through 6 tabs), immediately above the unified 6-tab `ttk.Notebook` (`Google`, `DeepL`, `Local / Sugoi`, `Custom HTTP`, `ATLAS V14`, `LLM / OpenAI`).
  - Guard all new `_mtl_*` cleanup calls/attributes inside `_clear_page()`, `close()`, and `_refresh_modal_theme()` with `getattr(...)` / `callable(...)` / `isinstance(..., dict)` checks so minimal test stubs keep passing.
  - Register every new Tk variable trace via `self._track_trace(...)` and every tooltip via `self._track_tooltip(...)`; run the inline MTL test worker via a module-level pure-Python helper capturing zero `self`/Tk/`app` references (matching `_run_mecab_test_worker`).

### Adjustment 3 — `commit_mtl_config_transaction()` Stub Parity & Sub-Tab `Save & Test` Semantics (`ui/dialogs/mtl.py`, `ui/dialogs/options_modal.py`)
- **Verified Traps:**
  1. `tests/test_pa05a_headless_contract.py:1185-1197` and `tests/test_pa05b_headless_contract.py:130-235` call `MTLSettingsDialog._on_save()` and `_commit_save(h, close_after=False)` directly on lightweight stubs missing several dialog/app attributes.
  2. In the unified `OptionsSettingsModal` 6-tab notebook, a user inspecting e.g. the `ATLAS V14` or `Local / Sugoi` tab may click `Save & Test` while the shared `Active Engine` combobox is still set to `Google`.
- **Required Fix:**
  - Keep every optional attribute read in `commit_mtl_config_transaction(app, prev_cfg, draft)` and `MTLSettingsDialog._commit_save()` guarded with `_safe_inst_get()`, preserving exact rollback on `save_fn(...) is False`, `_mtl_provider_rev` no-op/timeout-only preservation, and `MTLSettingsDialog` DPAPI preserved-state refresh.
  - In `OptionsSettingsModal`:
    - Validate loopback URLs via `validate_offline_loopback_url()` (and reject unresolved `dpapi:` bearer tokens on Custom HTTP) in inline validation for `Local / Sugoi` and `Custom HTTP`, alongside `validate_atlas_draft_inline()` for `ATLAS V14`.
    - `Test Connection` / `Save & Test` tests the **currently selected notebook tab's engine** using a cloned config (`probe_cfg.active_engine = selected_tab_engine`) without unexpectedly mutating the user's global `Active Engine` combobox. When unsaved edits exist, clicking `Save & Test` commits via `commit_mtl_config_transaction()` first and launches the probe ONLY if commit succeeds and live S1 consent passes.
    - After a successful commit, sync open Dialogue drawer cards' readiness status safely (only refreshing cards in readiness/error states or in `changed_engines`, preserving unrelated healthy cards and minimal test stubs).

### Adjustment 4 — Sugoi v4 / YOJET Remaining-Budget & Error Hygiene (`core/mtl_plugins/http_transport.py`, `core/mtl_plugins/sugoi_plugin.py`)
- **Verified Trap:** `post_offline_raw()` clamps `budget = max(0.5, float(timeout_sec or 12.0))`. If the primary `"translate sentences"` request exhausts the wall-clock deadline and returns an HTTP 500, calling the legacy `"translate"` fallback with `rem <= 0` would silently grant an extra `0.5s` or `12.0s` budget.
- **Required Fix:**
  - Add `class OfflineHTTPError(ValueError):` with `self.status_code: int` in `http_transport.py`, preserving exact `scrub_secrets(...)` message formatting.
  - In `sugoi_plugin.py`, before issuing the single legacy `"translate"` fallback on `OfflineHTTPError` with `status_code in (400, 404, 422, 500)`, require `rem = deadline - time.monotonic() > 0.05` (otherwise re-raise the primary `OfflineHTTPError` / `TimeoutError`), check `cancel_event`, and re-invoke `_check_consent()`.
  - Keep existing `test_pa05b_headless_contract.py` expectations green (plain-text Sugoi, LibreTranslate `translatedText`, HTTP 503 zero-retry, and 2xx JSON `{"error": ...}` rejection).

### Adjustment 5 — Strict `test_mod_12` & `test_bugfix_w2b` AST/Runtime Locks (`ui/mixins/mtl_drawer.py`)
- **Verified Traps (`tests/test_mod_12_ui_mixins_mtl_drawer_extract.py`):**
  - Exact **26** methods on `MtlDrawerMixin`, **3 × `after(50)`**, **1 × `tk.StringVar(master=self, ...)`** across the entire file, zero `destroy()`/`after_idle()`/`after_cancel()`/`super()` inside `MtlDrawerMixin`, zero unused runtime imports, zero undefined globals (`symtable`), and zero raw calls to `create_tooltip` / `best_contrast_fg` inside `_rebuild_mtl_drawer_cards` (must use `_legacy_create_tooltip` / `_legacy_best_contrast_fg`).
  - `test_bugfix_w2b_mtl_concurrency_drawer.py:527-533` locks `btn_refresh.pack(` -> `btn_globe.pack(` -> `lbl_status.pack(` (`width=1`) inside `_rebuild_mtl_drawer_cards`.
- **Required Fix:**
  - Place all new helpers (`_open_engine_config`, `_update_card_error_wraplengths`, upgraded `_format_card_error`, `_set_card_status`) at **module scope**, never on `MtlDrawerMixin`.
  - Keep `err_bar` packed inside `card` (`before=scratch` when shown, `pack_forget()` when hidden) so `card_hdr` pack order is untouched; style `err_bar` / `lbl_error` with WCAG AA contrast (`#FEF3C7` / `#92400E`) readable in both Light and Dark themes.
  - Guard all `card.get("err_bar")` / `card.get("lbl_error")` / `card.get("error_tooltip")` / `card.get("scratchpad")` lookups in `_set_card_status()` for minimal test stubs.
  - In `_refresh_mtl_drawer_box()`, run `_check_offline_engine_readiness()` on uncached offline cards only when `_safe_inst_get(self, "_mtl_plugin_runtime", None) is not None` so minimal unit stubs without offline runtime keep their expected `"Ready"` state.

### Adjustment 6 — ATLAS Auto-Detect Parsing & Non-Reparse Guarantees (`core/mtl_plugins/atlas_supervisor.py`)
- **Required Guardrails:**
  - Invoke `["py", "-0p"]` with `shell=False`, `stdin=subprocess.DEVNULL`, `creationflags=_CREATE_NO_WINDOW` (Windows), bounded timeout, and graceful `(OSError, subprocess.SubprocessError)` handling. Parse lines handling optional default `*` marker and leading tags (e.g. `-V:3.12-32`, `-3.12-32`), prioritizing `-32` entries and deduplicating case-insensitively.
  - Wrap all read-only `winreg` enumeration in `try/except OSError`.
  - Never silently dereference symlinks/junctions in `normalize_atlas_python_path()` — validate both directory and `dir\python.exe` with `validate_no_reparse_points()`.
  - Never mutate `MTLConfig` or grant `atlas_trusted = True` inside `detect_atlas_candidates()`.

---

## 3. Execution Split (Quota-First)

1. **Smart Agent (Core/GUI Production Coding ONLY — fresh branch off `main@7cdce410`):**
   - Branch: `fix/mtl-ux-01-policy-sugoi-atlas-ux` off `main@7cdce410341b520f704474ca1722bc1ad1c76e68`.
   - Production files ONLY: `core/xuat_index.py`, `ui/xuat_cache.py`, `misora.py`, `core/mtl_plugins/http_transport.py`, `core/mtl_plugins/sugoi_plugin.py`, `core/mtl_plugins/atlas_supervisor.py`, `ui/dialogs/mtl.py`, `ui/dialogs/options_modal.py`, `ui/mixins/mtl_drawer.py`, plus `docs/project/DECISIONS.md` (`DEC-28`) and `docs/specs/TECHNICAL_SPEC.md`.
   - Run at most ONE BOM-safe in-memory `compile()` check across touched `.py` files (NEVER `py_compile`, which writes `.pyc` even with `-B`).
   - Do NOT edit `tests/**`, `docs/architecture/MISORA_SYMBOL_INDEX.md`, `__init__.py`, `.github/workflows/ci-headless.yml`, `feature/gloss-01`, or `PriconneRe-TL`.
   - Publish `[HANDOFF: READY FOR TESTING & CHORES]` report to `ImaterialC/A/Misora/Reports/2026-12-19_MTL_UX_01_Core_Implementation_Report.md` and stop.
2. **Chores Agent (Component 5 Tests, N-4 Index & Live Windows QA):**
   - Update affected assertions and add new regression tests inside existing suites (`tests/test_pa05a_headless_contract.py`, `tests/test_pa05b_headless_contract.py`, etc.; keep Hosted CI at **36 suites**).
   - Run targeted + full 36-suite headless CI + local Windows live-Tk QA (`7023000.unity3d`, live YOJET `127.0.0.1:14366`, live ATLAS V14 Auto-Detect & translation, Light/Dark 125% DPI).
   - Regenerate & `--check` `docs/architecture/MISORA_SYMBOL_INDEX.md`, verify `0` new `.pyc`, commit cleanly (Commit 1: prod + docs + tests; Commit 2: N-4 index), and push for Lead PR & audit.
