# `[HANDOFF: READY FOR TESTING & CHORES]` — `MTL-UX-01` (Issue #53) Core Implementation Report

- **Date:** 2026-12-19 (WIB)
- **Target Repo & Branch:** `ImaterialC/Misora-Editor` · `fix/mtl-ux-01-policy-sugoi-atlas-ux` (uncommitted, unpushed)
- **Base Commit:** `main@7cdce410341b520f704474ca1722bc1ad1c76e68` (`__version__ = "1.4.15.38"`, unchanged)
- **Approved Plan:** `ImaterialC/A` `Misora/Plans/2026-12-19_MTL_UX_01_Implementation_Plan.md` (`4276e148bdff53636e2e6c71250d443f7d412181`)
- **Binding Review & Addendum v2:** `ImaterialC/A` `Misora/Reviews/2026-12-19_MTL_UX_01_Plan_Review.md` (`d422254990eded34190d8db9010523be6242215c`)
- **Tracking Issue:** `ImaterialC/Misora-Editor` Issue #53 (incl. `#issuecomment-7864348359`)

---

## Summary

All 4 scoped components of `MTL-UX-01` and all 12 mandatory adjustments + `DEC-28` policy rulings from Consolidated Binding Addendum v2 (`d4222549`) are implemented strictly within the 11-file authorized production/contract-doc allowlist on `fix/mtl-ux-01-policy-sugoi-atlas-ux`. No commits/pushes were made in `D:\Misora-Editor`.

---

## Changes (11 Allowlisted Files — `+2833 / -286`)

### 1. PA-05a / `DEC-28` Non-Blocking Decode Bypass (Adjustments 1 & 2)
- **`core/xuat_index.py`**
  - Added `ScanHealth.PARTIAL = "partial (corrupt file skipped)"`.
  - Added `XuatIndex.blocking_skipped_files` and `XuatIndex.decode_skipped_files` routed through single helper `_record_skip(idx, path, reason, *, blocking=True)` across **all 4** existing skip sites (`_files.walk`, `_files` optional root `lstat`, `_scan` outer `except Exception`, `build_xuat_index` root-resolution `errors`) plus the `UnicodeDecodeError` handler (`blocking=False`, upgrading `OK`/`EXCLUDED`/`MISSING` to `PARTIAL` without downgrading `ERROR`/`CANCELLED`).
  - Guarded optional-root `FileNotFoundError` to `if idx.health == ScanHealth.OK: idx.health = ScanHealth.MISSING`.
  - Updated `_scan()` incremental reuse equality to compare both `blocking_skipped_files` and `decode_skipped_files`.
  - Rewrote `_format_decode_error(raw, exc)` to count logical line separators (`\r\n`, `\n`, `\r`, 2-byte aligned for UTF-16 LE/BE) with 1-based line and 0-based absolute file byte offset, omitting the confusing secondary BOM-relative offset.
  - Scoped `total_failure_count()`, `failure_details()`, `first_failure_summary()`, and `diagnostic_lines()` strictly to blocking failures (`blocking_skipped_files` + `not idx.complete` fallback); added `decode_warning_count()`, `decode_warning_details(max_items=20)`, `first_warning_summary()`, and `warning_diagnostic_lines()` strictly scoped to `decode_skipped_files` (with `max_items <= 0` returning all records for `ScanReportDialog`).
  - Added `PARTIAL`-specific suffix in `CacheSnapshot.summary()` (`({n_warn} corrupt skipped)`) with no nested parentheses; preserved `EXCLUDED` / `MISSING` suffixes untouched.
- **`misora.py`**
  - `_poll_xuat_index_queue()`: checks `snapshot is not None`, computes `total_fail` and `n_warn` **outside** the optional `logger` branch, logs blocking failures and decode warnings independently (with partial-miss fallback note), calls `mgr.complete(..., warn_msg)` when `snapshot.complete and n_warn > 0`, and calls `mgr.fail(...)` only when `not snapshot.complete`.
- **`ui/xuat_cache.py`**
  - Added `WARN_PILL = ("#FEF3C7", "#92400E")`.
  - Added unbounded `ScanReportDialog(tk.Toplevel)` and `open_scan_report(app, parent=None)` with separate sections for Blocking Failures, Decode Warnings (incl. external-MTL fallback notice), and Excluded Unsafe Paths (`excluded_paths`), safe prior-grab restoration on Escape/`WM_DELETE_WINDOW`/`destroy` (only if no newer dialog owns the grab), and `app`/`parent` reference clearing on destroy.
  - Added `warn_banner` in `build_header()`, warning-aware `sync_card()` (preserving matched `btn_open`/`btn_apply` enabled state and relying on `warn_banner` alongside Archive/matched pills), `"Scan Report (⚠ N)"` button in non-read-only `Review`, and zero-hit `inspect=True` report launch in `refresh()` without suppressing single `on_terminal` delivery.

### 2. Sugoi v4 / YOJET Wire Compatibility (Adjustments 3 & 4)
- **`core/mtl_plugins/http_transport.py`**
  - Added `OfflineHTTPError(ValueError)` carrying `status_code` and `scrub_secrets(...)` message.
  - Added optional `deadline: Optional[float] = None` to `post_offline_raw()` (keeping `max(0.5, float(timeout_sec or 12.0))` only when `deadline is None`; no `0.5s` floor overrun when supplied), rechecking deadline after consent, before open, during reads, and before returning success.
  - Bounded `HTTPError` body read (`rem > 0.005`, socket timeout tightened) with `try/finally: exc.close()`.
- **`core/mtl_plugins/sugoi_plugin.py`**
  - Exact normalized path matching ignoring query strings: YOJET `/translate` on ports `14366`/`14377` -> `{"t": [text]}`; LibreTranslate (`:5000` or other-port `/translate`) -> `{"q","source","target","format":"text"}` (zero fallback); otherwise Sugoi v4 / YOJET root primary `{"message": "translate sentences", "content": text}`.
  - Shared `deadline = time.monotonic() + max(0.5, float(timeout_sec or 12.0))` passed to all transport calls; single bounded legacy `"translate"` fallback strictly on root primary `OfflineHTTPError` in `{400, 404, 422, 500}` gated on `deadline - time.monotonic() > 0.05`, `cancel_event`, and live `_check_consent()`. Preserves `RequestCancelledError` / `TimeoutError` propagation and retains sanitized summaries from both attempts on double failure.
  - Hardened `_parse_sugoi_response()` (and LibreTranslate error check): rejects empty/whitespace-only outputs, HTML error pages, malformed JSON starting with `{`/`[`, empty lists, mixed-type lists, non-string scalars, and strict identity error checks (`is not None and is not False`) with `scrub_secrets()`.

### 3. ATLAS V14 Safe Async Auto-Detect & Consent (Adjustments 5 & 6)
- **`core/mtl_plugins/atlas_supervisor.py`**
  - Added `normalize_atlas_python_path()`, `validate_atlas_draft_inline()`, and `detect_atlas_candidates(*, py_launcher_timeout=2.0)` (plus private lexical/root-first pre-descent helpers `_strip_outer_quotes`, `_is_safe_local_abs_path`, `_precheck_inline_path`, `_is_dir_reparse_safe`, `_norm_dedup_key`).
  - `detect_atlas_candidates()` returns `([], [])` immediately when `sys.platform != "win32"` before referencing `CREATE_NO_WINDOW` or lazily importing `winreg`.
  - Probes read-only `winreg` (native + `KEY_WOW64_32KEY` / `WOW6432Node`, `REG_EXPAND_SZ`, `ExecutablePath` / `InstallPath\python.exe`) and standard local directories first (pre-descent root-first reparse validation), then verified absolute non-reparse `%SystemRoot%\py.exe` / `%LOCALAPPDATA%\Programs\Python\Launcher\py.exe` ONLY (never bare `py`, `shell=False`, `stdin=DEVNULL`, `CREATE_NO_WINDOW`, `maxsplit=1`, `*`/`-32` ranking, case-insensitive dedup). Never sets `atlas_trusted = True`.
- **`ui/dialogs/mtl.py`** & **`ui/dialogs/options_modal.py`**
  - Added pure-Python module-level async Auto-Detect workers (`run_atlas_detect_worker`, `_run_mtl_atlas_detect_worker`) + queue/`after(50)` polling with button disable during scan and stale-reply guards.
  - Added `<FocusOut>`, browse, and debounced (`150 ms`) inline validation + `dir` -> `dir\python.exe` normalization.
  - Enforced strict S1 consent reset whenever canonical identity changes (including programmatic Auto-Detect fill or `dir` -> `dir\python.exe` normalization), honoring suppress flags on initial load only.

### 4. Unified `OptionsSettingsModal`, Transactional Save/Test & Drawer Error UX (Adjustments 7–12)
- **`ui/dialogs/mtl.py`**
  - Extracted shared `commit_mtl_config_transaction(app, prev_cfg, draft)` using `_safe_inst_get()` strictly for optional instance state and `getattr()` for class-defined methods (`_save_user_prefs`, `show_toast`, `_cancel_mtl_all_batch`, `_refresh_xuat_index_async`). Rolls back `app.mtl_config` on `False` or exception with zero runtime/revision/cache mutation.
  - Added `_sync_drawer_cards_readiness()` so post-save drawer updates never wipe scratchpads/undo.
  - Kept `self._cancel_in_flight_test()` inside `MTLSettingsDialog._commit_save()`.
  - Added raw pre-`.strip()` loopback URL checks and all-3-secrets unresolved `dpapi:` checks (`DeepL`, `Custom Offline HTTP`, `LLM / OpenAI`) in `_test_gate_reason()`.
  - Added optional `draft_prompt` / `on_save_prompt` parameters to `AIPromptSettingsDialog` for draft-isolated LLM system prompt editing.
- **`ui/dialogs/options_modal.py`**
  - Preserved exact 5-tuple `CATEGORIES`, zero `"Offline Plugins"` literal anywhere in file, and verbatim top `"ENABLED MTL ENGINES"` checkbutton grid (all 7 engine IDs, zero duplicate XUAT checkbox).
  - Added canonical `_MTL_TAB_SPECS` / `_MTL_ENGINE_TO_TAB` / `_MTL_TAB_TO_ENGINE` mapping, idempotent `show_category("mtl")`, and `select_mtl_engine(engine_name)`.
  - Packed unified bottom action bar (`Save MTL Settings`, `Test Connection` / `Save & Test`, inline reason) with `side="bottom"` **before** the scrollable canvas; created new modal Tk vars with `master=self.window`.
  - Guarded all `_mtl_*` cleanup hooks in `_clear_page()`, `close()`, and `_refresh_modal_theme()` against bare stubs via `_safe_opt_get()`.
  - Implemented `Save & Test` probing the currently selected notebook tab via a detached clone without mutating `Active Engine`, aborting probe when normalization altered ATLAS identity, warning that LLM probes send the configured system prompt, validating raw URLs pre-`.strip()`, guarding unresolved `dpapi:` across all 3 secret engines, and isolating LLM prompt editing to draft state.
  - Added conditional `⚠ View Scan Report` button in `XUAT Cache Source` when `decode_warning_count() > 0` or `not complete`.
- **`ui/xuat_cache.py` & `ui/mixins/mtl_drawer.py`**
  - Added shared `sanitize_card_error_text()` (`<= 450` chars + `"… (see Log)"`, `scrub_secrets()`, HTML/script/style stripping, control/bidi stripping), `update_err_bar_wrap()`, `sync_err_bar()`, and `set_card_status()` in `ui/xuat_cache.py`.
  - Funneled **all** card status writes in both `ui/xuat_cache.py` and `ui/mixins/mtl_drawer.py` (incl. `Skipped (paid)`, `Cancelled`, `Refresh required`, `invalidate_external`, `invalidate_engines`, `_set_external_cards_status`) through `set_card_status()`.
  - Stored error bar button under `card_entry["btn_err_config"]` (no `btn_config` collision with XUAT Cache).
  - Packed `btn_err_config` right-first inside `err_bar` before `lbl_error`, syncing `wraplength = max(90, width - btn_w - 18)` on first show and `<Configure>`.
  - Gated `_refresh_mtl_drawer_box()` readiness check on `_safe_inst_get(self, "_mtl_plugin_runtime", None) is not None`.
  - Logged full scrubbed drawer errors to `logger.warning("MTL Drawer", ...)`.
  - Preserved exact `MtlDrawerMixin` locks (verified via AST inspection below).

### 5. Contract Docs
- **`docs/project/DECISIONS.md`**: Added `DEC-28` (`ACTIVE`).
- **`docs/specs/TECHNICAL_SPEC.md`**: Updated `PA-05a` (`ScanHealth.PARTIAL`, `DEC-28`, `ScanReportDialog`) and `PA-05b` (Sugoi v4/YOJET wire format, shared deadline, ATLAS Auto-Detect/normalization, unified `OptionsSettingsModal`, drawer `err_bar` contract).

---

## Verification Run (Hard Stop Honored)

- **BOM-safe in-memory compile (Python 3.12, `-B -W error::SyntaxWarning`):**
  ```
  py -3.12 -B -W error::SyntaxWarning -c "import pathlib; files=['core/xuat_index.py','ui/xuat_cache.py','misora.py','core/mtl_plugins/http_transport.py','core/mtl_plugins/sugoi_plugin.py','core/mtl_plugins/atlas_supervisor.py','ui/dialogs/mtl.py','ui/dialogs/options_modal.py','ui/mixins/mtl_drawer.py']; [compile(pathlib.Path(f).read_text(encoding='utf-8-sig'), f, 'exec') for f in files]; print('COMPILE_OK', len(files))"
  ```
  Result: **`COMPILE_OK 9`** (exit 0).
- **Static AST / hygiene spot-checks (read-only):**
  - `ui/mixins/mtl_drawer.py`: `methods: 26`, `after(50): 3`, `StringVar: 1`, `bad_calls: []`, `super: 0`, header pack order `btn_refresh.pack` (L612) → `btn_globe.pack` (L623) → `lbl_status.pack` (L641).
  - `ui/dialogs/options_modal.py`: 0 occurrences of `"Offline Plugins"` (case-insensitive).
  - `.pyc` hygiene: `fd -e pyc -HI .` reports `78` pre-existing `.pyc` files; all Python commands ran with `-B` (0 new `.pyc` created).
- **Unverified:** No unit tests, live-Tk tests, full 36-suite CI run, `MISORA_SYMBOL_INDEX.md` regeneration, or live Windows QA were executed (per hard stop).

---

## Intentionally Stale Assertions (for Chores Agent)

In `tests/test_pa05a_headless_contract.py`:
- **L1287:** `assertFalse(snap.complete)` → `assertTrue(snap.complete)` + `CacheState.READY_WITH_DATA`, `problem == ""`, `decode_warning_count() == 1`, healthy sibling lookup/MTL check.
- **L1288:** `ScanHealth.ERROR` → `ScanHealth.PARTIAL` + `len(decode_skipped_files) == 1` + `skipped_files` accounting parity.
- **L1309–1310:** `mgr.fail` → `mgr.fail.assert_not_called()`, `mgr.complete.assert_called_once()`, `broken.txt` in `mgr.complete` message (keep `logger.warning` exact path + `line 3, byte 8`).
- **L1331:** `"Scan incomplete"` → Amber warning pill (`#FEF3C7` / `#92400E`, `"corrupt skipped"`, `cursor="hand2"`, tooltip with `broken.txt` + `line 3, byte 8`).
- **L1339–1345:** `assertTrue(zero_match.problem)` → `zero_match.problem == ""` + `open_scan_report` / `ScanReportDialog` check.
- **L1352–1356:** Replace `bad_file.write_bytes(b"a=1\n\xff")` fixture setup with a scoped OS `PermissionError` fault so `xuat_cache.usable(app)` remains `False`.

---

## Remaining Tests & Chores Checklist (for Chores Agent)

- [ ] Update stale assertions above in `tests/test_pa05a_headless_contract.py`.
- [ ] Add regression coverage inside existing 36 CI suites (`test_pa05a`, `test_pa05b`, `test_mod_12`, `test_bugfix_w2b`, `test_mecab_ruby`, `test_v15_s04`, `test_pa05a_live_tk`):
  - Mixed blocking + decode-warning scan order & logger-independent counts.
  - All-corrupt empty snapshot (`READY_EMPTY` + warning) polling (`snapshot is not None`).
  - CR-only / CRLF / UTF-16 LE & BE line/byte offsets without secondary BOM-relative offset.
  - Shared `deadline` eliminating `0.5s` floor overrun (`~60 ms` budget test), `HTTPError` bounded/closed read, exact route matching (ignoring query), HTML/empty/mixed-list rejection, `0 != False` error key check.
  - Non-win32 `detect_atlas_candidates()` early return, winreg + verified launcher only (no bare `py`), pre-descent reparse checks, async Auto-Detect, strict S1 consent reset on normalization/fill.
  - `OptionsSettingsModal` 5-category/zero-`"Offline Plugins"` lock, idempotent `show_category("mtl")` / `select_mtl_engine()`, bare-stub cleanup safety, raw pre-`.strip()` URL validation, all-3-secrets DPAPI guard, draft-isolated LLM prompt dialog, `Save & Test` detached-clone probe & normalization abort, class-method binding in `commit_mtl_config_transaction()`.
  - `btn_err_config` distinct key, shared `set_card_status` / `err_bar` desync freedom, `<= 450`-char HTML-stripped scrubbed error cap (incl. 1 MiB body), narrow-drawer right-first wraplength, `MtlDrawerMixin` AST locks (`26 / 3 / 1`).
- [ ] Run targeted + full 36-suite headless CI with `-B -W error::SyntaxWarning`.
- [ ] Run local Windows 11 live-Tk QA (`7023000.unity3d`, live YOJET `127.0.0.1:14366`, live ATLAS V14 Auto-Detect & translation, Light/Dark 125% DPI at `760x520` & `900x650`).
- [ ] Regenerate and verify `docs/architecture/MISORA_SYMBOL_INDEX.md` (`tools/generate_symbol_index.py` + `--check`).
- [ ] Confirm `0` new `.pyc` files, commit cleanly (Commit 1: prod + docs + tests; Commit 2: N-4 index), and push for Lead PR & audit.
