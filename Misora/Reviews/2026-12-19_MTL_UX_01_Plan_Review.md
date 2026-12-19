# Lead Plan Review & Consolidated Binding Addendum (v2) — `MTL-UX-01` (Issue #53)

- **Date:** 2026-12-19 (WIB)
- **Reviewer:** Misora Lead Project AI (incorporating 2 independent pre-implementation peer reviews)
- **Reviewed Plan:** `ImaterialC/A` `Misora/Plans/2026-12-19_MTL_UX_01_Implementation_Plan.md` (`4276e148bdff53636e2e6c71250d443f7d412181`)
- **Prior Review Revision:** `36ea08b83d32638cc4021dd990ec4a2e8ddac259` (v1, 6 adjustments — superseded by this consolidated v2)
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` `main@7cdce410341b520f704474ca1722bc1ad1c76e68` (`__version__ = "1.4.15.38"`, unchanged)
- **Tracking Issue:** `ImaterialC/Misora-Editor` Issue #53
- **Verdict:** **`READY FOR CORE/GUI CODING (WITH CONSOLIDATED BINDING ADDENDUM v2 — 12 MANDATORY ADJUSTMENTS)`**

---

## 1. Explicit Lead Policy Rulings (`DEC-28` & Launch Scope)

1. **`DEC-28` Decoder & Source Scope:** Every terminal `UnicodeDecodeError` raised by `detect_encoding_and_decode()` on eligible XUAT dictionary files (`.txt` / `.xuat.old`) *after* passing all OS, containment, reparse-point, hardlink, and open-handle checks transitions to non-blocking `ScanHealth.PARTIAL` (`complete=True`). Plausible CP932 files continue to be indexed; malformed individual rows without `=` remain skipped per line without discarding the file.
2. **Partial-Miss External Dispatch Semantics:** Explicitly **ACCEPT** usable-partial semantics including ordinary provider fallback on cache misses (both when healthy dictionaries exist and when all dictionaries are undecodable -> `READY_EMPTY` + warning), while preserving every existing S1 consent, paid-provider, conflict-selection, and direct-override gate. Keep `core/mtl_engine.py` **outside** the production allowlist. Surface the consequence clearly in the Amber warning tooltip and `ScanReportDialog` (`N corrupt file(s) skipped; missing entries may fall back to external MTL`).
3. **Decision ID Reservation:** Record the PA-05a regular-file decode-bypass amendment as **`DEC-28`** in `docs/project/DECISIONS.md` (avoiding collision with `DEC-27` claimed by isolated Draft PR #50 `feature/gloss-01`, subject to final merge-time reconciliation).
4. **Reference Hygiene Note:** `ImaterialC/Misora-Reference` split files live under `misora_part/` (singular) and predate PR #52; all line-accurate work MUST target `ImaterialC/Misora-Editor` `main@7cdce410` directly.

---

## 2. Consolidated Binding Technical Adjustments (v2 — Mandatory for Implementation)

### A. PA-05a / `DEC-28` Non-Blocking Decode Bypass (`core/xuat_index.py`, `misora.py`, `ui/xuat_cache.py`)

#### Adjustment 1 — Unified Dual-Channel Recording Across All 4 Skip Sites (`core/xuat_index.py`)
- Add `self.decode_skipped_files: List[Tuple[Path, str]] = []` and `self.blocking_skipped_files: List[Tuple[Path, str]] = []` on `XuatIndex`, routed through **one** helper `_record_skip(idx, path, reason, *, blocking: bool = True)` that appends to `idx.skipped_files` AND to exactly one classified list.
- Route **all four** existing `skipped_files` write sites through `_record_skip`: (a) `_files.walk` exception handler, (b) `_files` root-`lstat` optional-root handler, (c) `_scan` outer `except Exception`, and (d) `build_xuat_index` root-resolution errors (`errors` extend). Never retain prior rows or a reusable success stamp for a newly corrupt file. Compare both classified lists in `_scan()` incremental reuse.
- Scope `total_failure_count()`, `failure_details()`, `first_failure_summary()`, and `diagnostic_lines()` strictly to **blocking failures** (`blocking_skipped_files` + `not idx.complete` fallback). Scope `decode_warning_count()`, `decode_warning_details()`, `first_warning_summary()`, and `warning_diagnostic_lines()` strictly to `decode_skipped_files`.
- Add a `PARTIAL`-specific formatting branch in `CacheSnapshot.summary()` (e.g. `(1 corrupt skipped)` without nested parentheses) while keeping existing `EXCLUDED` / `MISSING` suffixes untouched.

#### Adjustment 2 — CR-Only Decode Diagnostics, Empty-Snapshot Polling & Refresh/Dialog Lifecycle (`core/xuat_index.py`, `misora.py`, `ui/xuat_cache.py`)
- Update `_format_decode_error(raw, exc)` to count logical line separators (`\r\n`, `\n`, `\r`, aligned to 2-byte code units for UTF-16 LE/BE) so CR-only dictionaries report accurate 1-based lines + 0-based absolute file byte offset without displaying a confusing secondary BOM-relative offset.
- In `misora.py:_poll_xuat_index_queue()`: check `snapshot is not None` (never `if snapshot:`, because `CacheSnapshot.__bool__` reflects indexed entries!), compute `total_fail` and `n_warn` **outside** the optional `logger` branch, and log blocking failures (`not snapshot.complete or total_fail > 0`) and decode warnings (`n_warn > 0`) independently so mixed failure + decode-warning scans report both cleanly. Call `mgr.complete(...)` with `first_warning_summary()` when `snapshot.complete and n_warn > 0`; call `mgr.fail(...)` only when `not snapshot.complete`.
- In `ui/xuat_cache.py`:
  - `ScanReportDialog` enumerates **all** records (no 20-item cap inside the dialog; bound only logs/tooltips), displaying separate sections for blocking failures, decode-skipped warnings, and `excluded_paths` (preventing `PARTIAL` from masking reparse exclusions).
  - Restore a still-live prior grab (`previous = parent.grab_current()`) on Escape, `WM_DELETE_WINDOW`, and destroy ONLY if no newer dialog owns the grab; break `app` refs on destroy.
  - Ensure `refresh()` always delivers one terminal notification (`on_terminal`) — never return early after opening a zero-hit `ScanReportDialog`. Keep `read_indexed_source()` fail-closed and verify `XuatCleanupDialog` remains fail-closed per-file on `UnicodeDecodeError`.
  - On matched boxes (especially Archive boxes sharing `#FEF3C7`/`#92400E`), rely on `warn_banner` (not pill color alone) as the primary non-blocking warning cue.

### B. Sugoi v4 / YOJET Wire Compatibility (`core/mtl_plugins/http_transport.py`, `core/mtl_plugins/sugoi_plugin.py`)

#### Adjustment 3 — Shared Absolute Deadline & Bounded Error-Body Handling (`http_transport.py`, `sugoi_plugin.py`)
- Add `class OfflineHTTPError(ValueError)` with `self.status_code: int` and `scrub_secrets(...)` formatting in `http_transport.py`.
- **Fix the `0.5s` floor overrun:** Add an optional keyword parameter `deadline: Optional[float] = None` to `post_offline_raw()` (retaining default `budget = max(0.5, float(timeout_sec or 12.0))` for unrelated callers). When `deadline` is supplied, cap the opener/socket timeout strictly at `max(0.001, deadline - time.monotonic())` without re-applying the `0.5s` floor; recheck `deadline` after consent, before opening, during reads, and before accepting success.
- Bound and close `HTTPError` response reads safely within remaining socket time (`try/finally: close()`, preferring status-only or tiny bounded read with socket timeout tightened to remaining budget).
- In `sugoi_plugin.py`: compute `deadline = time.monotonic() + max(0.5, float(timeout_sec or 12.0))` (aligned with transport's `or 12.0` default) and pass `deadline=deadline` to both transport calls. Gate the single legacy `"translate"` fallback (root-style primary only, on `OfflineHTTPError` with `status_code in (400, 404, 422, 500)`) on `deadline - time.monotonic() > 0.05`, `cancel_event`, and live `_check_consent()`. Never retry on 503, 401/403, 429, timeout, cancel, validation error, redirect, or 2xx `{"error": ...}`. If both attempts fail, retain sanitized status summaries from both.

#### Adjustment 4 — Exact Route Selection & Hardened Response Parsing (`sugoi_plugin.py`)
- Ignore URL query strings when selecting dialect; use exact normalized path matching (`path_low = (parsed.path or "").rstrip("/").lower()`):
  - `path_low == "/translate"` and `parsed.port in (14366, 14377)` -> YOJET `/translate` (`{"t": [text]}`).
  - `parsed.port == 5000` or `path_low == "/translate"` (other ports) -> LibreTranslate (`{"q", "source", "target", "format": "text"}`, strict `translatedText` string, zero Sugoi fallback).
  - Otherwise (root `/` or custom Sugoi path) -> Sugoi v4 / YOJET primary `{"message": "translate sentences", "content": text}` with single bounded `"translate"` fallback.
- In `_parse_sugoi_response()`:
  - Reject empty/whitespace-only outputs, HTML error pages masquerading as plain text (e.g., `<html`/`<!doctype`), malformed JSON starting with `{`/`[`, empty lists, mixed-type lists, and non-string scalar JSON types.
  - Check JSON error fields with strict identity (`val is not None and val is not False`, avoiding Python's `0 == False` equality trap) and pass parsed error text through `scrub_secrets()` before raising.

### C. ATLAS V14 Safe Async Auto-Detect & Consent (`core/mtl_plugins/atlas_supervisor.py`, `ui/dialogs/mtl.py`, `ui/dialogs/options_modal.py`)

#### Adjustment 5 — Non-Windows Safety, Hardened Launcher/Registry Probing & Pre-Descent Reparse Checks (`atlas_supervisor.py`)
- **`NameError` / Linux CI guard:** `detect_atlas_candidates()` MUST early-return `([], [])` when `sys.platform != "win32"` BEFORE referencing `_CREATE_NO_WINDOW` or importing `winreg`. Import `winreg` lazily inside the win32 branch and read `getattr(subprocess, "CREATE_NO_WINDOW", 0)`.
- **Zero bare-`py` CWD/PATH hijack:** Probe read-only `winreg` (both native & `KEY_WOW64_32KEY` / `WOW6432Node`, expanding `REG_EXPAND_SZ`, appending `python.exe` to directory-valued `InstallPath` or reading `ExecutablePath`, wrapped in `try/except OSError`) and standard local directories FIRST. If probing Python Launcher (`-0p`), ONLY invoke a verified absolute, non-reparse launcher (`%SystemRoot%\py.exe`, then `%LOCALAPPDATA%\Programs\Python\Launcher\py.exe`) — NEVER bare `"py"`. Keep `shell=False`, `stdin=DEVNULL`, `CREATE_NO_WINDOW`, `encoding="utf-8", errors="replace"`, `maxsplit=1` space-safe path parsing, `*`/`-32` ranking hints, and case-insensitive dedup.
- **Pre-descent validation:** Lexically reject relative, device, or UNC paths during discovery before filesystem access; validate parent directories root-first before globbing/descending; always pass the required `label` argument to `validate_no_reparse_points(path, label)`. In `validate_atlas_draft_inline()`, distinguish missing/unreadable paths cleanly from reparse points without weakening fail-closed denial.

#### Adjustment 6 — Async Auto-Detect & Strict S1 Consent Invariant (`mtl.py`, `options_modal.py`)
- Run `Auto-Detect` asynchronously off the Tk main thread in **both** `MTLSettingsDialog` and `OptionsSettingsModal` via a module-level Tk-free worker + queue + `after` poll (disable button while scanning, cancel/ignore stale replies on close/page-clear/generation mismatch). Debounce or `<FocusOut>`-trigger inline path validation so slow paths never stall typing.
- Display the normalized executable (`...\python.exe`) and `ATLAS V14` directory BEFORE enabling Trust. Any change to canonical identity — including programmatic Auto-Detect fill or `dir` -> `dir\python.exe` normalization — MUST clear Trust (`atlas_trusted = False`). Honor `_suppress_auto_clear` strictly on initial load only. If a Save action alters the displayed identity via normalization, abort the probe and require explicit fresh Trust.

### D. Unified `OptionsSettingsModal` & Transactional Save/Test (`ui/dialogs/options_modal.py`, `ui/dialogs/mtl.py`)

#### Adjustment 7 — `OptionsSettingsModal` Contracts, Idempotent Navigation & DPI Pack Order (`options_modal.py`)
- Preserve the exact 5-tuple `CATEGORIES`, zero `"Offline Plugins"` literal anywhere in `options_modal.py` (including comments and docstrings), and keep the existing top **"ENABLED MTL ENGINES"** `ttk.Checkbutton` grid verbatim (all 7 full engine IDs including `"DeepL"` and `"XUAT Cache"`, preserving `test_v15_s04` and avoiding a duplicate XUAT checkbox).
- Make `show_category("mtl")` / `select_mtl_engine(engine_name)` **idempotent when already on `"mtl"`** so repeated `Config` jumps from the drawer switch notebook tabs without clearing the page, losing unsaved drafts, or releasing MeCab holds. Use ONE canonical mapping between tab display labels and engine IDs (`"Custom HTTP"` <-> `"Custom Offline HTTP"`, `"ATLAS V14"` <-> `"ATLAS V14 (32-bit Bridge)"`; `"XUAT Cache"` focuses the XUAT Cache Source section without mutating `Active Engine` or probing Google).
- Pack the unified MTL bottom action bar (`Save MTL Settings`, `Test Connection` / `Save & Test`, inline status reason) with `side="bottom"` **before** the scrollable canvas so it never clips at 125%/150% DPI. Create new modal Tk vars with `master=self.window` (never destroy app-owned `_mtl_drawer_engine_vars`).
- Guard all new `_mtl_*` cleanup hooks in `_clear_page()`, `close()`, and `_refresh_modal_theme()` against bare `test_mecab_ruby` stubs; track every trace/tooltip via `_track_trace` / `_track_tooltip`; keep workers pure-Python at module scope with generation/page/closing guards.

#### Adjustment 8 — Raw URL Validation, All-3-Secrets DPAPI Guard & Prompt Isolation (`options_modal.py`, `mtl.py`)
- Validate raw loopback URLs **before** `.strip()` (matching `validate_offline_loopback_url()`). Allow saving revocation or clearing broken settings even when `Test` is disabled; unrelated blank engines must not block saving another engine.
- Preserve unresolved `dpapi:` ciphertext unchanged across unrelated saves, mask from widgets, and refuse unresolved `dpapi:` before probing across **all three** secret-bearing engines (`DeepL`, `Custom Offline HTTP`, `LLM / OpenAI`).
- Keep LLM system-prompt editing isolated from live auto-save (return edited text to the draft instead of mutating live `app.mtl_config` and saving immediately via `AIPromptSettingsDialog`).

#### Adjustment 9 — `commit_mtl_config_transaction()` Method Lookup & `Save & Test` Semantics (`mtl.py`, `options_modal.py`)
- Use `_safe_inst_get()` strictly for optional **instance state** (e.g., `logger`, `_mtl_drawer_cards`, `_mtl_plugin_runtime`), NEVER to look up class-defined bound methods (`_save_user_prefs`, `show_toast`, etc.) which live on the class rather than `vars(obj)`.
- Keep dialog-specific `_cancel_in_flight_test()` inside `MTLSettingsDialog._commit_save()` (preserving `test_pa05b` harness assertions) and order cancellation strictly before launching a new probe.
- On persistence returning `False` or raising, roll back `app.mtl_config` with zero runtime/revision/cache mutation. After successful commit, `Save & Test` probes the **currently selected notebook tab's canonical engine ID** via a detached committed clone (`probe_cfg.active_engine = tab_engine_id`) without mutating the user's global `Active Engine` combobox (noting near `Test` that an LLM probe sends the configured system prompt).

### E. Non-Truncated MTL Drawer Cards & Strict AST Locks (`ui/mixins/mtl_drawer.py`, `ui/xuat_cache.py`)

#### Adjustment 10 — Shared Card Status Renderer, No `btn_config` Collision & Error-Detail Cap (`ui/xuat_cache.py`, `ui/mixins/mtl_drawer.py`)
- Store the error bar's `Config` button under a distinct key (e.g., `card_entry["btn_err_config"]`) so it never overwrites XUAT Cache's `card_entry["btn_config"]`.
- Funnel **all** card status writes across both `ui/mixins/mtl_drawer.py` AND `ui/xuat_cache.py` (`invalidate_external`, `invalidate_engines`, `_set_external_cards_status`, stale/cancelled poll paths) through a single shared renderer / `_sync_err_bar(card)` helper placed in `ui/xuat_cache.py` (with `mtl_drawer.py` delegating to it — zero reverse import). Drive `err_bar` visibility via explicit state rather than label substring matching so healthy/transitional states always `pack_forget()` `err_bar` without clearing unrelated manual scratchpads.
- Cap displayed card/tooltip error text (e.g., `<= 450` chars + `"… (see Log)"`), strip control/bidi characters and HTML tags (e.g., Flask HTML 500 bodies), and apply `scrub_secrets()` before display so a 1 MiB server response cannot freeze Tk or leak tokens (full scrubbed text goes to Log).

#### Adjustment 11 — Narrow-Drawer Wrap Safety & Presentation-Only Stub Guard (`ui/mixins/mtl_drawer.py`)
- Inside `err_bar`, pack `btn_err_config` first (`side="right"`) before `lbl_error` (`side="left", fill="x", expand=True`), and compute `wraplength` from actual bar width minus measured button width and padding (`max(90, width - btn_w - 18)`) on first show and `<Configure>` resize, keeping `Config` reachable even at 180 px drawer width.
- In `_refresh_mtl_drawer_box()`, gate the presentation-only readiness check on `_safe_inst_get(self, "_mtl_plugin_runtime", None) is not None` so minimal unit stubs without offline runtime keep `"Ready"`. Keep unconditional fail-closed dispatch checks intact (`test_pa05b`). Never trigger full `_refresh_mtl_drawer_box()` (which wipes scratchpads/undo) just to restyle card readiness after Settings save.

#### Adjustment 12 — Strict `test_mod_12` & `test_bugfix_w2b` AST/Hygiene Locks (`ui/mixins/mtl_drawer.py`)
- Place all new helpers at **module scope**, never on `MtlDrawerMixin` (preserving exact **26** methods, **3 × `after(50)`** inside `MtlDrawerMixin`, zero `destroy()`/`after_idle()`/`after_cancel()`/`super()`).
- Add **ZERO** new `tk.*Var` constructors anywhere in `ui/mixins/mtl_drawer.py` (file-wide AST check enforces exact **1 `StringVar`**; store error-bar state as plain bool/dict keys on `card_entry`).
- Use `_legacy_create_tooltip` / `_legacy_best_contrast_fg` inside `_rebuild_mtl_drawer_cards`, keep zero unused runtime imports / zero undefined symtable globals, preserve exact header pack order `btn_refresh.pack(` -> `btn_globe.pack(` -> `lbl_status.pack(` (`width=1`), and create/pack `err_bar` as a sibling `before=scratch`.

---

## 3. Execution Split (Quota-First)

1. **Smart Agent (Core/GUI Production Coding ONLY — fresh branch off `main@7cdce410`):**
   - Branch: `fix/mtl-ux-01-policy-sugoi-atlas-ux` off `main@7cdce410341b520f704474ca1722bc1ad1c76e68`.
   - Production & contract-doc allowlist ONLY: `core/xuat_index.py`, `ui/xuat_cache.py`, `misora.py`, `core/mtl_plugins/http_transport.py`, `core/mtl_plugins/sugoi_plugin.py`, `core/mtl_plugins/atlas_supervisor.py`, `ui/dialogs/mtl.py`, `ui/dialogs/options_modal.py`, `ui/mixins/mtl_drawer.py`, `docs/project/DECISIONS.md` (`DEC-28`), and `docs/specs/TECHNICAL_SPEC.md`.
   - Run at most ONE BOM-safe in-memory `compile()` check on touched `.py` files (NEVER `py_compile`).
   - Do NOT edit `tests/**`, `core/mtl_engine.py`, `docs/architecture/MISORA_SYMBOL_INDEX.md`, `__init__.py`, `.github/workflows/ci-headless.yml`, `feature/gloss-01`, or `PriconneRe-TL`. Do NOT commit or push yet.
   - Publish `[HANDOFF: READY FOR TESTING & CHORES]` report to `ImaterialC/A/Misora/Reports/2026-12-19_MTL_UX_01_Core_Implementation_Report.md` and stop.
2. **Chores Agent (Tests inside existing 36 CI suites, N-4 Index & Live Windows QA):**
   - Update affected assertions in `tests/test_pa05a_headless_contract.py` (including L1287–1310, L1331, L1339–1345, and targeted `_read_source` / scoped permission fault for L1352–1356) and add regression coverage inside existing suites (`test_pa05a`, `test_pa05b`, `test_mod_12`, `test_bugfix_w2b`, `test_mecab_ruby`, `test_v15_s04`, `test_pa05a_live_tk`) covering all 12 adjustments (mixed blocking + decode order, all-corrupt empty snapshot, CR-only line/byte count, shared deadline `60ms` floor check, `btn_err_config` + `err_bar` desync, async detect + non-win32 guard, idempotent `select_mtl_engine`, 1 MiB error-detail cap, all-3-secrets DPAPI, and class-method binding).
   - Run targeted + full 36-suite headless CI + local Windows live-Tk QA (`7023000.unity3d`, live YOJET `127.0.0.1:14366`, live ATLAS V14 Auto-Detect & translation, Light/Dark 125% DPI at 760x520 & 900x650), regenerate & `--check` `MISORA_SYMBOL_INDEX.md`, verify `0` new `.pyc`, commit cleanly (Commit 1: prod + docs + tests; Commit 2: N-4 index), and push for Lead PR & audit.
