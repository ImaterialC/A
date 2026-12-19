# Finalized Implementation Plan — `MTL-UX-01` (Issue #53)

- **Date:** 2026-12-19 (Asia/Bangkok)
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` `main@7cdce410341b520f704474ca1722bc1ad1c76e68` (`__version__ = "1.4.15.38"`, unchanged)
- **Tracking Issue:** `ImaterialC/Misora-Editor` Issue #53
- **Prior Plan & Findings (`ImaterialC/A`):**
  - `Misora/Plans/2026-12-19_MTL_UX_01_Implementation_Plan.md` (`13f1347b`, superseded/refined by this document)
  - `Misora/Reports/2026-12-19_MTL_UX_And_PA05a_Policy_Findings.md` (`45cdb756`)
- **Local Runtime Wire Reference:** `C:\Tool\YOJET\pys\yojetServer.py`, `C:\Tool\YOJET\pys\yojetServerCT2.py`, `C:\Tool\YOJET\pys\startServer.py`, `C:\Tool\YOJET\config.json`
- **Branch Isolation & Exclusions:** Keep Draft PR #50 (`feature/gloss-01@54e2ac4d`) completely isolated until `main` merge. Implement `MTL-UX-01` on a fresh branch cut strictly from `main@7cdce410341b520f704474ca1722bc1ad1c76e68` (e.g., `fix/mtl-ux-01-policy-sugoi-atlas-ux`). Out of scope: `MECAB-02`, `PERF-01`/`T-12`, `PA-05b2`, `PA-05c`, `PA-06`, `Q-18`, and `PriconneRe-TL` edits.

---

## Goal Description

Resolve all four live Windows QA findings tracked in Issue #53 on `main@7cdce410341b520f704474ca1722bc1ad1c76e68`:

1. **PA-05a Policy Amendment (`DEC-28` candidate):** Bypass regular text-file decode errors (`UnicodeDecodeError`) per-file as non-blocking `ScanHealth.PARTIAL` warnings with exact path, BOM-aware line, and byte-offset diagnostics so healthy dictionaries remain usable for matching, Apply, and cache-first MTL, while keeping every OS/path/reparse/hardlink/open-handle security check strictly fail-closed.
2. **Sugoi v4 / YOJET Wire Compatibility:** Update `core/mtl_plugins/sugoi_plugin.py` (with an `OfflineHTTPError` status helper in `http_transport.py`) to match the real `C:\Tool\YOJET\pys\yojetServer.py` / `yojetServerCT2.py` wire contract (`"message": "translate sentences"`, JSON string/array responses, and YOJET `/translate` `{"t": [text]}`), while preserving legacy Sugoi `"translate"`, LibreTranslate, and strict 2xx error rejection.
3. **ATLAS V14 Auto-Detect, `dir\python.exe` Normalization & Inline Validation:** Add Windows-only `Auto-Detect` scanning standard 32-bit Python and `ATLAS V14` installs (strictly PE32 x86 + non-reparse filtered, never auto-granting S1 consent), automatic `dir\python.exe` resolution when a Python directory is entered/picked, and live inline pre-save validation.
4. **Unified MTL Settings UX & Non-Truncated Drawer Card Errors:** Consolidate MTL engine configuration inside `Options & Settings -> MTL & XUAT Settings` (preserving the exact 5 `CATEGORIES` and zero `"Offline Plugins"` strings), streamline `Save & Test` ergonomics while strictly respecting DEC-25 S1 saved consent, and add a non-truncated collapsible error/hint bar with a direct `Config` button on MTL Drawer cards while preserving every mixin callable lock (`26/20/55/16/13`).

---

## User Review Required

> [!IMPORTANT]
> **PA-05a Policy Amendment (`DEC-28` candidate):** Regular `.txt`/`.xuat.old` files that pass OS/reparse/handle checks but fail strict `detect_encoding_and_decode()` (`UnicodeDecodeError`) will transition from blocking `ScanHealth.ERROR` (`complete=False`) to non-blocking `ScanHealth.PARTIAL` (`complete=True`). Healthy files in the same directory become immediately matchable, applyable, and usable by `MTLEngine.translate()`. All OS/IO/permission/traversal errors, symlinks/NTFS junctions/hardlinks (`EXCLUDED`), and mid-read handle swaps (`ERROR`) remain unchanged.

> [!NOTE]
> **Decision Numbering:** `feature/gloss-01` (Draft PR #50) already claims `DEC-27` on its branch. Recording this PA-05a decode-bypass ruling as **`DEC-28`** in `docs/project/DECISIONS.md` avoids a decision-ID collision when both branches converge on `main` (or we can confirm the ID on merge).

> [!NOTE]
> **Legacy `MTLSettingsDialog` Retained:** Existing headless & live-Tk tests (`test_mod_04`, `test_p3_s11`, `test_pa05a`, `test_pa05b`, `test_s8a`, `test_stab_w0_03`) directly exercise `MTLSettingsDialog`. The plan keeps `MTLSettingsDialog` fully intact and backward-compatible (upgraded with the shared ATLAS Auto-Detect / `dir\python.exe` / inline validation helpers) while making `Options & Settings -> MTL & XUAT Settings` the primary unified configuration surface.

---

## Hard Invariants to Preserve

| Invariant | Exact Lock | Enforcing Test(s) |
|---|---|---|
| `MtlDrawerMixin` callables & timers | **26** callables, **3 × `after(50)`**, **1 `StringVar`**, no `super()`/`destroy()`/`after_idle()`/`after_cancel()` | `tests/test_mod_12_ui_mixins_mtl_drawer_extract.py` |
| `MtlDrawerMixin` card header pack order | `btn_refresh.pack` → `btn_globe.pack` → `lbl_status.pack` (`width=1`) | `tests/test_bugfix_w2b_mtl_concurrency_drawer.py:527-533` |
| Other mixin callable locks | `SearchReplaceMixin` **20** (`2 × after(100)`), `AllScriptViewMixin` **55** (`0 after`), `ChromeMixin` **16**, `PanelsMixin` **13**, `SideDrawerMixin` **13** | `tests/test_mod_06..13_*.py` |
| `OptionsSettingsModal` categories | Exact 5-tuple `CATEGORIES` (`appearance`, `paths`, `mtl`, `ai_quick_launch`, `debug`) and literal `"Offline Plugins"` absent from `ui/dialogs/options_modal.py` | `tests/test_mecab_ruby_headless_contract.py:1235-1241`, `test_pa02b`, `test_pa03` |
| XUAT `skipped_files` accounting | `idx.files_scanned == len(idx.files_indexed) + len(idx.skipped_files)` (decode-skipped files stay in `idx.skipped_files`) | `tests/test_stab_w1_07`, `test_v15_s07`, `test_v15_s11b` |
| Offline HTTP & S1 security (DEC-25) | Pre-`urlsplit` loopback IP literal validation, `ProxyHandler({})`, redirect refusal, 256 KiB/1 MiB caps, live S1 consent recheck before I/O, never auto-trust | `tests/test_pa05b_headless_contract.py` |
| Hosted CI suite lock & hygiene | **36** headless suites in `.github/workflows/ci-headless.yml` (add new tests inside existing suites), zero module-scope `import misora` in `ui/`/`core/`, zero `.pyc`, N-4 `MISORA_SYMBOL_INDEX.md --check` PASS, `__version__ = "1.4.15.38"` | `tests/test_pa04`, `test_pa05b`, `test_mecab_ruby`, `test_p3_s02_hygiene` |

---

## Proposed Changes

### 1. PA-05a Non-Blocking Decode-Failure Handling (`DEC-28`)

#### [MODIFY] [xuat_index.py](file:///d:/Misora-Editor/core/xuat_index.py)
- Add `PARTIAL = "partial (corrupt file skipped)"` to `ScanHealth(str, Enum)`.
  - `XuatIndex.complete` (`self.health not in (ScanHealth.ERROR, ScanHealth.CANCELLED)`) automatically treats `ScanHealth.PARTIAL` as **complete / usable** while keeping `ERROR` and `CANCELLED` fail-closed.
- Add `self.decode_skipped_files: List[Tuple[Path, str]] = []` to `XuatIndex.__init__`.
- In `_scan()`:
  - Keep `_read_source(path, category, idx.roots, cached_stamp)` **100% unchanged** so `_canonical()` and dual `_verify_open()` (reparse points, symlinks, NTFS junctions, hardlinks `st_nlink != 1`, `GetFinalPathNameByHandleW`, `FILE_BASIC_INFO.ChangeTime`, mid-read swaps) execute *before* any decoding and still raise into `except Exception:` → `ScanHealth.ERROR`.
  - When `detect_encoding_and_decode(raw)` raises `UnicodeDecodeError as dec_exc`:
    ```python
    try:
        decoded = detect_encoding_and_decode(raw)
    except UnicodeDecodeError as dec_exc:
        reason = _format_decode_error(raw, dec_exc)
        idx.decode_skipped_files.append((path, reason))
        idx.skipped_files.append((path, reason))
        if idx.health in (ScanHealth.OK, ScanHealth.EXCLUDED):
            idx.health = ScanHealth.PARTIAL
        continue
    ```
  - Note: appending to **both** `idx.decode_skipped_files` and `idx.skipped_files` preserves `files_scanned == len(files_indexed) + len(skipped_files)` and preserves existing `total_failure_count()` / `failure_details()` / `diagnostic_lines()` reporting, while cleanly separating non-blocking decode skips from blocking OS/IO/swap errors.
  - Note: in `_files()` and `_parse_rows()`, `idx.health` transitions to `EXCLUDED` only when `idx.health == ScanHealth.OK`, so `PARTIAL` is never downgraded to `EXCLUDED`; any subsequent OS/IO/swap exception sets `ScanHealth.ERROR` (properly upgrading from `PARTIAL` to blocking `ERROR`).
  - Include `previous.decode_skipped_files == idx.decode_skipped_files` in the `_scan()` incremental-reuse equality check so repairing a corrupt file on disk always triggers a fresh rebuild.
- On `CacheSnapshot`:
  - `complete` and `problem` remain strictly gated on `not idx.complete` (`ERROR`/`CANCELLED`), so `PARTIAL` yields `complete == True`, `problem == ""`, and `state == CacheState.READY_WITH_DATA` (when healthy entries exist) or `READY_EMPTY`.
  - Add non-blocking warning accessors:
    - `decode_warning_count(self) -> int`
    - `decode_warning_details(self, max_items: int = 20) -> List[Tuple[str, Optional[Path], str]]`
    - `first_warning_summary(self, max_reason_len: int = 120) -> str`
    - `warning_diagnostic_lines(self, max_items: int = 20) -> List[str]`
  - Update `summary()` so `ScanHealth.PARTIAL` displays concise counts, e.g. `Active Game: 220490 entries, 1820 files (1 corrupt skipped)`.

#### [MODIFY] [xuat_cache.py](file:///d:/Misora-Editor/ui/xuat_cache.py)
- Add `WARN_PILL = ("#FEF3C7", "#92400E")` (WCAG AA Amber, 7.1:1 contrast, matching existing `PILLS[ARCHIVE]` palette).
- Add `ScanReportDialog(tk.Toplevel)` (and helper `open_scan_report(app, parent=None)`) displaying a scrollable read-only list of all skipped/failing files (category, full path, line/byte diagnostic) with `Refresh XUAT` and `Close` actions; restore any prior modal grab on close.
- In `build_header(app, frame, header)`:
  - Add an optional compact clickable Amber warning strip `warn_banner` (`tk.Label`, bg `#FEF3C7`, fg `#92400E`, `cursor="hand2"`, initially hidden via `pack_forget()`) wired to `open_scan_report(app)` + 350 ms tooltip.
- In `sync_card(app)`:
  - Guard `warn_banner = card.get("warn_banner")` safely so minimal test stubs without `"warn_banner"` keep working.
  - When `usable(app)` is `True` and `n_warn = snapshot.decode_warning_count() > 0`:
    - **Matched box (`row` present):** Keep `btn_open` and `btn_apply` `"normal"`, preserve matched category pill and translation in scratchpad, append the first 3 `warning_diagnostic_lines` to pill tooltip, and show `warn_banner` (`f"⚠ {n_warn} corrupt file{'s' if n_warn != 1 else ''} skipped · View report"`).
    - **Unmatched box (`row` is `None`, not conflict):** Style the pill in WCAG AA Amber (`#FEF3C7` / `#92400E`) with text `f"⚠ {n_warn} corrupt skipped"` (appending ` *` if unregistered), `cursor="hand2"`, tooltip containing `warning_diagnostic_lines(max_items=3)` + `"Click to inspect Scan Report"`, and show `warn_banner` when present.
  - When `not usable(app)` (blocking OS/traversal/swap `ERROR`): preserve `"Scan incomplete"` blocking pill, disabled `btn_open`/`btn_apply`, and read-only `Review`.
- In `refresh()` / `review_matches(..., inspect=True)`:
  - When `inspect=True`, `usable(app)` is `True`, the target has 0 rows (no conflict), and `snapshot.decode_warning_count() > 0`: open `open_scan_report(app, parent=parent)` instead of doing nothing.
  - When `Review` opens on a conflict/matched box while `decode_warning_count() > 0`: `self.read_only` remains `False` (conflict selection stays enabled!), and a `"Scan Report (⚠ N)"` button in `Review`'s bottom toolbar lets the user inspect skipped corrupt files without blocking Apply.

#### [MODIFY] [misora.py](file:///d:/Misora-Editor/misora.py)
- In `_poll_xuat_index_queue()` (lines 13811–13839):
  - Blocking incomplete (`not snapshot.complete`): unchanged (`logger.warning("XUAT Index", "XUAT scan incomplete...")` + each diagnostic line + `mgr.fail(...)`).
  - Non-blocking partial decode (`snapshot.complete` and `snapshot.decode_warning_count() > 0`):
    - Log `logger.warning("XUAT Index", f"XUAT scan skipped {n_warn} corrupt file(s); healthy files remain active.")` plus each line of `snapshot.warning_diagnostic_lines(max_items=20)`.
    - Call `mgr.complete("reload_xuat", seq, f"{snapshot.summary()} — {snapshot.first_warning_summary()}")` (status bar & progress manager finish cleanly with warning details, not failed).

#### [MODIFY] [test_pa05a_headless_contract.py](file:///d:/Misora-Editor/tests/test_pa05a_headless_contract.py) — Explicit Affected Assertions List
Every existing assertion affected by amending PA-05a regular-file decode failures is enumerated below:

1. **`test_bom_aware_decode_error_diagnostics_logging_tooltip_and_zero_hit_review` (`tests/test_pa05a_headless_contract.py:1264-1345`):**
   - **L1287:** `self.assertFalse(snap.complete)` → **`self.assertTrue(snap.complete)`** (plus assert `snap.state == CacheState.READY_WITH_DATA`, `snap.problem == ""`, `snap.decode_warning_count() == 1`, and healthy `self.file` lookup `"空" == "Sky"` + `MTLEngine.translate("空", xuat_cache=snap) == "Sky"`).
   - **L1288:** `self.assertEqual(snap.game.health, ScanHealth.ERROR)` → **`self.assertEqual(snap.game.health, ScanHealth.PARTIAL)`** (plus assert `len(snap.game.decode_skipped_files) == 1` and `snap.game.files_scanned == len(snap.game.files_indexed) + len(snap.game.skipped_files)`).
   - **L1309–1310:** `mgr.fail.assert_called_once()` & `self.assertIn("broken.txt", mgr.fail.call_args.args[2])` → **`mgr.fail.assert_not_called()`**, **`mgr.complete.assert_called_once()`**, and **`self.assertIn("broken.txt", mgr.complete.call_args.args[2])`** (keep `app.logger.warning` exact path + `line 3, byte 8` assertions at L1305–1308 intact).
   - **L1331:** `self.assertTrue(str(pill.cfg.get("text", "")).startswith("Scan incomplete"))` → assert Amber warning pill (`"corrupt skipped"` in text, `bg == "#FEF3C7"`, `fg == "#92400E"`, `cursor == "hand2"`, `"broken.txt"` & `"line 3, byte 8"` in tooltip); also verify on matched box (`"空"`) that `btn_open` and `btn_apply` are `"normal"`.
   - **L1339–1345:** `self.assertTrue(zero_match.problem)` & `Review` mock → assert **`self.assertEqual(zero_match.problem, "")`**, and assert clicking/inspecting (`xuat_cache.refresh(..., inspect=True)` or `open_scan_report`) opens `ScanReportDialog` with `broken.txt` + `line 3, byte 8`.
2. **`test_per_engine_manual_override_four_tuple_bypass_and_bulk_fail_closed` (`tests/test_pa05a_headless_contract.py:1347-1356`):**
   - **L1352–1356:** Previously wrote `bad_file.write_bytes(b"a=1\n\xff")` purely as a convenient way to force `xuat_cache.usable(app) == False`. Replace that fixture setup with a real OS read failure (`patch.object(Path, "open", ...)` raising `PermissionError(13, "sharing violation", ...)` during `_refresh_xuat_index_async`) so `xuat_cache.usable(app)` remains `False` and lines 1358–1476 remain untouched.
3. **Unchanged security & accounting tests (remain 100% green untouched):**
   - `test_incomplete_read_and_traversal_block_selection_apply_and_dispatch` (L428–480)
   - `test_optional_missing_cancelled_and_alias_policy` (L481–498)
   - `test_actual_open_swap_rejected_for_scan_and_viewer` (L499–515)
   - `test_disguised_cleanup_archive_excluded_vs_read_source_swap_error` (L1229–1262)
   - `test_stab_w1_07`, `test_v15_s07`, `test_v15_s11b` (`skipped_files` accounting)

---

### 2. Sugoi v4 / YOJET Wire Compatibility

#### Verified Local Wire Contract (`C:\Tool\YOJET\`)
- `C:\Tool\YOJET\config.json` selects `"model": "sugoi-ct2-4.0"` on `127.0.0.1:14366`; `yojetServer.py:176-178` dispatches `ct2` models to `yojetServerCT2.py` (Server Ver. 0.5).
- **`POST /`** (`yojetServer.py:406-428`, `yojetServerCT2.py:496-535`, `startServer.py:155-171`):
  - Expects `{"message": "translate sentences", "content": str | list[str]}`.
  - Plain `str` `content` returns JSON string `"..."`; `list[str]` `content` returns JSON array `["..."]`.
  - `"message": "translate"` matches no `if`/`elif` branch → Flask view returns `None` → HTTP 500 `TypeError`.
- **`POST /translate`**:
  - `yojetServer.py:385-395` (Fairseq, default port `14377`): reads ONLY `data.get("t")` (must be `list[str]` because `loadFromCache()` iterates `for line in keywords:`) → returns JSON array `["..."]`.
  - `yojetServerCT2.py:501-545` (CT2, default port `14366`): accepts BOTH `{"message": "translate sentences", "content": ...}` and `{"t": list[str]}`.
  - LibreTranslate (default port `5000`, `/translate`): expects `{"q": text, "source": src, "target": tgt, "format": "text"}` → returns `{"translatedText": "..."}`.

#### [MODIFY] [http_transport.py](file:///d:/Misora-Editor/core/mtl_plugins/http_transport.py)
- Add `class OfflineHTTPError(ValueError):` with `self.status_code: int` and raise it in `post_offline_raw()` on `urllib.error.HTTPError` (backward-compatible subclass of `ValueError`).

#### [MODIFY] [sugoi_plugin.py](file:///d:/Misora-Editor/core/mtl_plugins/sugoi_plugin.py)
- After `validate_offline_loopback_url(raw_url)` succeeds (preserving DEC-25 S8 pre-`urlsplit` rejection), inspect `parsed = urllib.parse.urlsplit(url)`:
  ```python
  _YOJET_PORTS = {14366, 14377}
  path_low = (parsed.path or "").lower()
  port = parsed.port
  is_yojet_translate_route = path_low.rstrip("/").endswith("/translate") and port in _YOJET_PORTS
  is_libre = (port == 5000) or ("translate" in path_low and not is_yojet_translate_route)
  ```
- **Branch A — LibreTranslate (`is_libre`):** unchanged (`{"q", "source", "target", "format": "text"}` → strict JSON object with `"translatedText": str`, rejecting `"error"` payloads).
- **Branch B — YOJET `/translate` (`is_yojet_translate_route`):** `POST` `{"t": [text]}` → parse via `_parse_sugoi_response()`.
- **Branch C — Sugoi v4 / YOJET root (default, e.g. `http://127.0.0.1:14366`):**
  - Track wall-clock `deadline = time.monotonic() + max(0.5, timeout_sec)`.
  - Primary request: `POST` `{"message": "translate sentences", "content": text}`.
  - Single bounded legacy fallback: ONLY if primary raises `OfflineHTTPError` with `exc.status_code in (400, 404, 422, 500)`:
    - Never retry on 503, timeouts, connection errors, cancellations, consent failures, or 2xx `{"error": ...}` bodies.
    - Check `cancel_event`, re-invoke `_check_consent()`, verify `rem = deadline - time.monotonic() > 0`, then retry once with `{"message": "translate", "content": text}` using `timeout_sec=rem`.
- **`_parse_sugoi_response(raw_bytes: bytes) -> str`:**
  - `JSONDecodeError`: reject if `stripped.startswith(("{", "["))`, else return `stripped` (legacy plain-text compat).
  - `str`: return `data`.
  - `list`: reject empty `[]`; require every element to be `isinstance(item, str)` (rejects `[{"error": ...}]`, `None`, numbers, bools); return `data[0]` if `len(data) == 1` else `"\n".join(data)`.
  - `dict`: preserve exact 2xx error rejection (`"error"` present & not `None`/`False`, or `"error"` present without translation key → `ValueError`); extract `str` from `"translation"`, `"result"`, or `"translatedText"`.
  - Reject all other JSON types (`None`, `bool`, `int`, `float`).

---

### 3. ATLAS V14 Auto-Detect, `dir\python.exe` Normalization & Inline Validation

#### [MODIFY] [atlas_supervisor.py](file:///d:/Misora-Editor/core/mtl_plugins/atlas_supervisor.py)
Add three pure-Python, Tk-free helpers (reusing `validate_no_reparse_points`, `inspect_pe32_x86`, and `validate_atlas_paths`):

1. **`normalize_atlas_python_path(raw_path: str) -> Tuple[str, bool]`**
   - Strips surrounding whitespace and matching outer quotes.
   - If the cleaned path is an existing non-reparse directory containing a regular non-reparse `python.exe`, returns `(str(Path(cleaned) / "python.exe"), True)`.
   - Otherwise returns `(cleaned, False)`.
2. **`validate_atlas_draft_inline(python32_path: str, dll_dir: str) -> Tuple[bool, str, str]`**
   - Normalizes `python32_path` via `normalize_atlas_python_path()`.
   - Handles blank states cleanly (distinct messages for both blank vs one blank).
   - Runs `validate_atlas_paths(norm_py, dll_dir)` and returns `(True, norm_py, status_msg)` or `(False, norm_py, clear_error_msg)` without spawning any worker process or mutating consent.
3. **`detect_atlas_candidates(*, py_launcher_timeout: float = 2.0) -> Tuple[List[str], List[str]]`**
   - Non-Windows (`sys.platform != "win32"`): returns `([], [])`.
   - **32-bit Python probe order (Windows):**
     1. `py -0p` (`subprocess.run(..., capture_output=True, text=True, timeout=py_launcher_timeout, creationflags=_CREATE_NO_WINDOW)`) — extracts paths (prioritizing `-32` entries like `-V:3.12-32 C:\Users\...\pythoncore-3.12-32\python.exe`).
     2. Standard filesystem globs: `%LOCALAPPDATA%\Python\pythoncore-*-32\python.exe`, `%LOCALAPPDATA%\Programs\Python\Python3*-32\python.exe`, `C:\Python3*-32\python.exe`, `C:\Program Files (x86)\Python3*\python.exe`.
     3. Read-only `winreg` lookup (`HKCU`/`HKLM` `Software\Python\PythonCore\*-32\InstallPath` & `WOW6432Node\Python\PythonCore\*\InstallPath`).
     - Every candidate MUST pass `validate_no_reparse_points` + `is_file()` + `inspect_pe32_x86(..., expect_dll=False, require_cui=True)` before being returned.
   - **ATLAS V14 folder probe order (Windows):**
     1. Standard directories: `%ProgramFiles(x86)%\ATLAS V14`, `%ProgramFiles%\ATLAS V14`, `C:\Program Files (x86)\ATLAS V14`, `C:\Program Files\ATLAS V14`, `D:\ATLAS V14`.
     2. Read-only `winreg` lookup (`HKLM\SOFTWARE\WOW6432Node\FUJITSU\ATLAS\V14`, `HKLM\SOFTWARE\FUJITSU\ATLAS\V14`, `HKCU\SOFTWARE\FUJITSU\ATLAS\V14`, and Uninstall `InstallLocation` entries mentioning `ATLAS V14`).
     - Every candidate MUST pass `validate_no_reparse_points(dir_path)` + `validate_no_reparse_points(dir_path / "AtleCont.dll")` + `inspect_pe32_x86(dll_path, expect_dll=True, require_cui=False)`.
   - **S1 Guarantee:** `detect_atlas_candidates()` NEVER modifies `MTLConfig`, NEVER persists anything, and NEVER sets `atlas_trusted = True`.

---

### 4. Unified MTL Settings UX & Non-Truncated MTL Drawer Cards

```mermaid
flowchart LR
    Card["MTL Drawer Card\n(Error / Not configured / Consent required)"]
    ErrBar["Collapsible Full-Width Error Bar\nWrapped message + [Config] button"]
    Modal["Options & Settings\n-> MTL & XUAT Settings (5 categories preserved)"]
    SubTab["Engine Sub-Tab\n(Google | DeepL | Sugoi | Custom HTTP | ATLAS V14 | LLM)"]
    Commit["Shared commit_mtl_config_transaction()\nTransactional save + DPAPI + S1 runtime sync + selective invalidation"]

    Card --> ErrBar
    ErrBar -->|Click Config| Modal
    Modal -->|select_mtl_engine| SubTab
    SubTab -->|Save / Save & Test| Commit
    Commit -->|Sync readiness| Card
```

#### [MODIFY] [mtl.py](file:///d:/Misora-Editor/ui/dialogs/mtl.py)
- Extract **`commit_mtl_config_transaction(app, prev_cfg, draft) -> Tuple[bool, Set[str]]`** as a module-level helper shared by `MTLSettingsDialog._commit_save()` and `OptionsSettingsModal._save_mtl_settings()`:
  - Performs transactional `_save_user_prefs(mtl_config_override=draft)` with rollback on `False`, `runtime.sync_from_config(draft)`, `_diff_affected_engines(prev_cfg, draft)`, `_mtl_provider_rev` bump (skipping no-op & timeout-only saves), F8 monotonic `_mtl_request_seq`/`_mtl_min_request_seq` bump + `_mtl_box_cancel_event` cancellation, per-engine `_mtl_drawer_min_seq`/`_mtl_drawer_cancel_events` invalidation, `xuat_cache.invalidate_external` / `invalidate_engines`, All Script batch cancel, and refreshes open MTL drawer cards' readiness status.
- Upgrade `MTLSettingsDialog` (keeping 100% compatibility with all existing tests & `master=self` Tk vars):
  - Add **`Auto-Detect`** button in the ATLAS V14 section (populates detected paths without checking `var_atlas_trusted`).
  - Auto-normalize `dir` → `dir\python.exe` on `<FocusOut>`, browse, and `_get_draft_config()` (clearing S1 trust if changed).
  - Add live inline validation label (`lbl_atlas_validation`) showing `validate_atlas_draft_inline()` status before Save.

#### [MODIFY] [options_modal.py](file:///d:/Misora-Editor/ui/dialogs/options_modal.py)
- Preserve `CATEGORIES` exact 5-tuple (`appearance`, `paths`, `mtl`, `ai_quick_launch`, `debug`) and ensure the literal substring `"Offline Plugins"` never appears anywhere in the file.
- Add `select_mtl_engine(self, engine_name: str) -> None` on `OptionsSettingsModal` to switch to `category="mtl"` and focus the matching engine sub-tab.
- Consolidate MTL configuration inside `_build_mtl_xuat(parent)` (scrollable, 125% DPI-safe, all traces/tooltips/poll timers cleaned in `_clear_page()` & `close()`):
  1. **XUAT Cache Source:** existing 3 category toggles + paths + conditional `⚠ View Scan Report` button (shown when `decode_warning_count() > 0` or `not complete`) + `Show XUAT Cache card in MTL Drawer` checkbox + safety backup checkbox.
  2. **MTL Engines & Providers (Unified Inline Section):**
     - Shared row: `Active Engine` combobox, `From`/`To` languages, `Timeout (sec)` spinbox, `Shield NGUI/Ruby tags` & `Use XUAT Cache lookup` checkboxes.
     - Compact `ttk.Notebook` (`_mtl_engine_notebook`) with 6 tabs: **`Google`**, **`DeepL`**, **`Local / Sugoi`**, **`Custom HTTP`**, **`ATLAS V14`**, **`LLM / OpenAI`**.
       - Each tab includes `[x] Show in MTL Drawer` (bound to `app._mtl_drawer_engine_vars[eng]` + `app._on_mtl_drawer_engine_toggled(eng)`), an inline status/validation badge, and that engine's full controls:
         - **DeepL:** Auth Key + Show + Pro checkbox.
         - **Local / Sugoi:** Loopback Server URL + protocol hint (`Sugoi v4 / YOJET: http://127.0.0.1:14366 | LibreTranslate: http://127.0.0.1:5000/translate`) + S1 Trust checkbox (auto-clears on URL edit).
         - **Custom HTTP:** Loopback Endpoint URL + optional Bearer token + Show + unresolved DPAPI `Clear` button/warning + non-Windows session-only notice + S1 Trust checkbox (auto-clears on URL edit).
         - **ATLAS V14:** `32-bit Python (.exe)` + Browse + `ATLAS Folder` + Browse + **`Auto-Detect`** button + live inline PE32 x86 / `AtleCont.dll` validation label + `dir\python.exe` auto-normalization + S1 Trust checkbox (auto-clears on path edit, never auto-checked by Auto-Detect) + non-sandbox disclosure.
         - **LLM / OpenAI:** Base URL + Model Name + API Key + `Edit LLM System Prompt...` button.
     - Bottom action bar for the unified MTL section:
       - **`Save MTL Settings`** (`Pink.TButton`) calling shared `commit_mtl_config_transaction()`.
       - **`Test Connection` / `Save & Test`** (`Small.TButton`) testing the currently selected engine tab (using fixed probe sample / DeepL `/v2/usage`, background thread + `queue.Queue` + `after(50)` poll, cancelled on tab switch / page clear / close):
         - If unsaved edits exist AND inline validation passes AND (for offline engines) the S1 Trust checkbox is checked: button displays **`Save & Test`**; clicking commits transactionally first and runs the probe only if commit succeeds (zero unsaved-state I/O, zero silent disabled confusion).
         - If an offline engine is untrusted or fails inline validation: button is disabled with an explicit amber inline reason right beside it.
  3. **Translation & XUAT Tools:** compact row (`Open MTL Drawer`, `Open AI Prompt Drawer`, `XUAT Cleanup & Archive Settings...`, `Apply Translation from Clipboard...`, `Copy AI Translation Prompt`).
  4. **MeCab Furigana (Render-Only):** preserved verbatim.

#### [MODIFY] [mtl_drawer.py](file:///d:/Misora-Editor/ui/mixins/mtl_drawer.py)
- **Zero new methods on `MtlDrawerMixin`** (preserves exact **26** callables, **3 × `after(50)`**, **1 `StringVar`**).
- Upgrade module-level `_format_card_error(error_text: str) -> Tuple[str, str]`:
  - Map common error classes to crisp, non-truncated short badges (`"Not configured"`, `"Consent required"`, `"HTTP 500"`, `"HTTP error"`, `"Connection refused"`, `"Timed out"`, `"Invalid path"`, `"Invalid response"`, `"Error"`) while returning the full scrubbed error message as `detail` (no mid-word `raw[:27] + "…"` slicing!).
- Add module-level helpers:
  - `_open_engine_config(app: Any, engine_name: str) -> None`: calls `modal = app._open_options_dialog(category="mtl")` and `modal.select_mtl_engine(engine_name)` (falling back to `app.on_open_mtl_settings()` if unavailable).
  - Update `_set_card_status(card, text, tooltip=None, *, show_error_bar=None)` so error / `Not configured` / `Consent required` states automatically show the card's collapsible `err_bar` (`lbl_error` wrapped text + `Config` button) directly above `scratchpad`, and healthy states (`Ready`, `Cached`, `✓ Ready`, `✓ Ready (Direct)`, `Translating...`, `Skipped ...`) hide `err_bar` via `pack_forget()`.
- In `_rebuild_mtl_drawer_cards()`:
  - Keep exact header pack order `btn_refresh.pack(...)` → `btn_globe.pack(...)` → `lbl_status.pack(...)` (`width=1`).
  - Create hidden `err_bar` (`tk.Frame`) containing `lbl_error` (`tk.Label`, wrapped, `anchor="w"`, `justify="left"`) + `btn_config` (`ttk.Button`, `text="Config"`, `style="Small.TButton"`, calling `_open_engine_config(self, eng)`) + 350 ms tooltip on `lbl_error`, stored in `card_entry`.
  - Update `_mtl_drawer_canvas` `<Configure>` binding to dynamically sync `lbl_error` `wraplength=max(140, e.width - 78)` across cards on drawer resize.
- In `_refresh_mtl_drawer_box()`:
  - When switching to a dialogue box and an offline engine has no cached translation, run `_check_offline_engine_readiness(self, eng)`: if unconfigured or untrusted, immediately surface `"Not configured"` / `"Consent required"` + the `err_bar` with its one-click `Config` button.

---

### 5. Documentation & Generated Symbol Index (Execution Phase)

- [MODIFY] [DECISIONS.md](file:///d:/Misora-Editor/docs/project/DECISIONS.md): add `DEC-28` recording the PA-05a regular-file decode-bypass amendment (`ScanHealth.PARTIAL`) and intact OS/path/reparse/handle fail-closed boundaries.
- [MODIFY] [TECHNICAL_SPEC.md](file:///d:/Misora-Editor/docs/specs/TECHNICAL_SPEC.md): update PA-05a section (`ScanHealth.PARTIAL` & `ScanReportDialog`) and PA-05b section (Sugoi v4/YOJET wire format, ATLAS Auto-Detect + `dir\python.exe` normalization + inline validation, unified `OptionsSettingsModal` MTL tab).
- [REGENERATE] [MISORA_SYMBOL_INDEX.md](file:///d:/Misora-Editor/docs/architecture/MISORA_SYMBOL_INDEX.md) via `python -B -W error::SyntaxWarning tools/generate_symbol_index.py` and verify with `--check`.

---

## Verification Plan

### Automated Tests (Headless CI — 36 Suites Preserved)
Run all commands with `-B -W error::SyntaxWarning` (zero `.pyc` files):

1. **BOM-safe in-memory compile check:**
   ```powershell
   python -B -W error::SyntaxWarning -c "import pathlib; [compile(p.read_text(encoding='utf-8-sig'), str(p), 'exec') for p in pathlib.Path('.').rglob('*.py') if '.git' not in p.parts]"
   ```
2. **Targeted contract & regression suites (including new unit tests added to existing suites):**
   - `tests/test_pa05a_headless_contract.py`: updated `ScanHealth.PARTIAL` assertions, healthy sibling usability during corrupt `.txt` presence, `ScanReportDialog` inspection, intact OS/reparse/hardlink/swap fail-closed checks, updated manual-override fixture.
   - `tests/test_pa05b_headless_contract.py`:
     - Sugoi v4 / YOJET `POST /` `"translate sentences"` returning JSON string `"..."` and JSON array `["..."]`, multi-item list, empty/malformed/mixed-type list rejection, YOJET `POST /translate` `{"t": [text]}`, legacy `"translate"` single fallback on HTTP 500/400 (and zero retry on 503 or 2xx `{"error": ...}`), LibreTranslate preservation.
     - ATLAS `normalize_atlas_python_path()` (`dir` → `dir\python.exe`, quote stripping, reparse rejection), `validate_atlas_draft_inline()`, mocked `detect_atlas_candidates()` (`py -0p`, `%LOCALAPPDATA%`, registry, PE32 x86 filtering, S1 trust remains `False`).
     - Shared `commit_mtl_config_transaction()` parity & `OptionsSettingsModal` unified MTL tab (`select_mtl_engine`, `Save & Test` consent gating, DPAPI preservation, trace/timer cleanup on `close()`).
     - `_format_card_error()` non-truncated classification + `_set_card_status()` `err_bar` show/hide + `_open_engine_config()` routing.
   - `tests/test_mod_04_ui_dialogs_mtl_extract.py`, `tests/test_mod_06..13_*.py` (verifying `26/20/55/16/13` callable locks + `3 × after(50)` + `1 StringVar`), `tests/test_bugfix_w2b_mtl_concurrency_drawer.py`, `tests/test_mecab_ruby_headless_contract.py`, `tests/test_pa02b_headless_contract.py`, `tests/test_pa03_headless_contract.py`, `tests/test_stab_w1_07_xuat_norm_escape_index.py`, `tests/test_v15_s07_xuat_cleanup_archive.py`, `tests/test_v15_s11b_scanner_save_preview.py`.
3. **Full 36-suite hosted-CI headless run** + **`python -B -W error::SyntaxWarning tools/generate_symbol_index.py --check`** + **zero-`.pyc` hygiene check**.

### Manual Verification (Local Windows 11 Live Tk QA)
1. **PA-05a Corrupt-File Bypass:** Restore/plant a single corrupt UTF-8 `.txt` alongside healthy `Active Game` dictionaries, open a story bundle (e.g. `7023000.unity3d`), verify healthy entries match & apply normally, Amber warning banner/pill surfaces exact path/line/byte, and clicking opens `Scan Report` with full details.
2. **YOJET / Sugoi v4 Live Test:** With local YOJET Server v0.5 (`127.0.0.1:14366`, `sugoi-ct2-4.0`) running, configure & trust in `Options & Settings -> MTL & XUAT Settings -> Local / Sugoi`, click `Save & Test`, verify clean translation with zero HTTP 500 in YOJET console, then test in MTL Drawer.
3. **ATLAS V14 Live Auto-Detect & Folder Normalization:** Open `Options & Settings -> MTL & XUAT Settings -> ATLAS V14`, click `Auto-Detect` (verify `pythoncore-3.12-32\python.exe` and `C:\Program Files (x86)\ATLAS V14` are detected with Trust remaining unchecked!), paste the bare folder `C:\Users\Cornelia\AppData\Local\Python\pythoncore-3.12-32` and verify automatic `...\python.exe` normalization + green inline PE32 validation, then explicitly check Trust, `Save & Test`, and verify live translation.
4. **Unified Options & Drawer Error UX (Light & Dark themes, 125% DPI):** Verify all 5 categories intact, sub-tabs scrollable without clipping, errored/unconfigured drawer cards display wrapped non-truncated messages + working one-click `Config` jump to the exact engine tab, and capture QA screenshots to `D:\Reference\Misora-Reference\`.
