# Unified Implementation Plan — `MTL-RUNTIME-01` (Issue #51)

**Target Repo & Baseline:** `ImaterialC/Misora-Editor` `main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b` (`__version__ = "1.4.15.38"`, unchanged)  
**Branch Strategy:** Implement once on `fix/mtl-runtime-01-xuat-search` off `main`, verify CI + local Windows QA, merge into `main`, then integrate cleanly into `feature/gloss-01@cd6af1d1437bc516484fd7a1b48c6071513bb39e` (Draft PR #50 remains isolated).  
**Evidence Baseline:** Issue #51 + Step 1 Local Diagnostic (`ImaterialC/A` `Misora/Reports/2026-12-18_MTL_Runtime_Local_Diagnostic.md`, commit `e893af23`).  
**Exclusions (Tracked Separately):** `MECAB-02`, `PERF-01`/`T-12`, `GLOSS-02`, `PA-05b2`, `PA-05c`, `PA-06`, `Q-18`, and sister-repo data repair of `PriconneRe-TL\...\Event\98\98_GnPEvent.txt`.

---

## Goal Description

Step 1 local diagnostics on `main@ef5d709f` proved that a single corrupt 2-byte UTF-8 sequence (`0x81 0xae` at line 33, byte 4748) in `Event\98\98_GnPEvent.txt` (1 of 1,821 `.txt` files) triggers strict `UnicodeDecodeError` in `core/xuat_index.py:_scan()`, setting `Active Game` to `ScanHealth.ERROR` (`CacheState.FAILED`) and blocking all `use_xuat_cache=True` MTL translations—even though 1,820/1,821 files (`CheerUpHeroes.txt:13`) parsed cleanly and `Google` succeeds independently (`0.506s`). Meanwhile:

1. **XUAT diagnostic blind spot & scan/refresh coupling:** `_poll_xuat_index_queue()` only logs/displays `snapshot.summary()`, hiding `skipped_files` (exact path & reason). In addition, `_scan()` catches `_parse_rows()`'s `_UnsafePath("Cleanup archive disguised as dictionary")` as `ScanHealth.ERROR` instead of `ScanHealth.EXCLUDED`, and clicking a single external engine's `↻` button unconditionally triggers a full 10-second XUAT rescan, wipes sibling cards via `invalidate_external()`, and blocks direct external translation on XUAT incomplete/hit.
2. **Unconfigured/unconsented offline engines:** When an offline engine (such as `ATLAS V14 (32-bit Bridge)` with blank paths / `atlas_trusted=False`) is refreshed, it either fails silently behind XUAT gating or truncates the consent error to `Error: ATLAS V14 (32-bit Bridge) requires saved` without a full tooltip.
3. **ATLAS card label & narrow drawer clipping:** `lbl_engine` renders raw `"ATLAS V14 (32-bit Bridge)"` and card headers pack left expanding labels before right action buttons, clipping `↻` / `🌐` at narrow drawer widths (`minsize=260px` / 125% DPI). Top-level `Refresh All` also shares row 1 with `[Dialogue]` and `[All Script]`, clipping at narrow widths.
4. **Search highlight lifecycle & palette:** Closing the Search bar (`_hide_search_bar()`) leaves `search_hit` tags stuck in editors and lets `_highlight_dialogue_matches()` / `_populate_as_card_body()` keep re-applying them on navigation/edits; there is no independent `Clear Highlights` action that preserves `active_search_results`; and `search_hit` reuses purple `highlight_bg` (identical to text selection and low-contrast in dark mode).

---

## User Review Required

> [!IMPORTANT]
> **Key Design Decision — Strict Fail-Closed XUAT vs. Explicit Per-Engine Isolation**
> 1. **Incomplete XUAT scans stay strictly fail-closed (`ScanHealth.ERROR`, `complete=False`) on `UnicodeDecodeError` / read / traversal errors.** We deliberately do **not** soften `UnicodeDecodeError` to `complete=True`, because an unreadable file in `Active Game` could contain a conflicting translation or turn a supposed miss into a hit—softening it would weaken `PA-05a` provenance/conflict safety. Instead, we surface the exact failing file path, line/byte offset, and reason in Logs, Status Bar, Toast, XUAT Cache pill tooltip, and read-only `Review` dialog so users can immediately fix or disable the broken source. (Only `_UnsafePath` raised specifically by `_parse_rows()` for a disguised cleanup archive is fixed to record `ScanHealth.EXCLUDED`, preserving post-discovery `_read_source()` swap detection as `ScanHealth.ERROR`.)
> 2. **Explicit per-engine refresh (`Google ↻`, `ATLAS V14 ↻`, etc. in Dialogue; `Refresh Selected` for non-XUAT engines in All Script) is isolated from XUAT gating:** clicking an individual external engine's `↻` button dispatches **only** that engine directly without triggering a full XUAT rescan or wiping sibling cards. When XUAT is incomplete or matched, the result is stamped `("manual_override", box_uid, src_hash)` (never written to the XUAT-gated LRU cache and never accepted by bulk `Apply All`), while allowing explicit manual `←` / `Apply Selected` for that exact `(box_uid, src_hash)`.
> 3. **Cache-first batch & core paths remain 100% fail-closed when `use_xuat_cache=True`:** `Refresh All`, All Script `Translate All` / `Apply All`, `XUAT Cache` refresh/apply, `F8`, legacy `TranslatorAssistantDialog` / `BatchTranslateDialog`, and `MTLEngine.translate()` retain full `PA-05a`/`PA-05b` fail-closed guarantees, while now surfacing clear card-level status (`Blocked (XUAT)` / `Skipped (XUAT hit)`) and actionable failing-file diagnostics.

> [!NOTE]
> **Zero-Conflict Integration with `feature/gloss-01` (Draft PR #50)**
> - All new regression tests will be added to the existing CI-registered suites (`tests/test_pa05a_headless_contract.py`, `tests/test_pa05b_headless_contract.py`, `tests/test_bugfix_w2a_search_engine_mixin.py`, `tests/test_bugfix_w2b_mtl_concurrency_drawer.py`). This keeps `.github/workflows/ci-headless.yml` at **36** suites on `main`, avoiding merge conflicts with PR #50's 36→37 CI count bump in `ci-headless.yml`, `test_pa04_headless_contract.py`, `test_pa05b_headless_contract.py`, and `test_mecab_ruby_headless_contract.py`.
> - None of the modified `ui/`/`core/` files overlap PR #50's touched files, and all `misora.py` edits sit in line ranges completely disjoint from `feature/gloss-01` hunks.

---

## Architecture & Control Flow

```mermaid
flowchart TD
    subgraph Dialogue["MTL Drawer (Dialogue & All Script)"]
        A["XUAT Cache Refresh / Pill"] --> XSCAN["Async XUAT Scan (_refresh_xuat_index_async)"]
        B["Refresh All / Translate All (use_xuat_cache=True)"] --> XSCAN
        C["Per-Engine Card ↻ / All Script Refresh Selected (External)"] --> PRE{"Offline S1 Readiness Preflight"}
    end

    XSCAN --> PUB["_publish_xuat(snapshot) + Log exact skipped_files/excluded_paths"]
    PUB --> CHK{"snapshot.complete?"}
    CHK -- "No (ScanHealth.ERROR)" --> FAIL["Fail-Closed: XUAT card='Scan incomplete' + exact file/reason tooltip & read-only Review;\nBatch external cards='Blocked (XUAT)' (hint: use card ↻)"]
    CHK -- "Yes + Hit" --> HIT["XUAT card ready / Review conflicts;\nBatch external cards='Skipped (XUAT hit)'"]
    CHK -- "Yes + Miss" --> PRE

    PRE -- "Unconfigured / Unconsented" --> CARDERR["Card='Not configured' or 'Consent required' + full tooltip + toast;\n0 worker threads/subprocesses"]
    PRE -- "Ready" --> DISP["translate_async (single engine; no XUAT rescan; sibling cards untouched)"]
    DISP --> PROV{"XUAT usable + verified miss?"}
    PROV -- "Yes" --> NORM["Bind (xuat_rev, miss_match) + normal LRU cache"]
    PROV -- "No (Explicit per-engine bypass)" --> OVR["Bind ('manual_override', uid, src_hash); skip LRU cache;\nCard='✓ Ready (Direct)'; manual ← / Apply Selected allowed; Apply All blocked"]
```

### Hard Invariant Preservation Map

| Invariant | Limit / Rule | How Plan Preserves It |
|---|---|---|
| `MtlDrawerMixin` callables | **26** (`test_mod_12`) | All new helpers (`_engine_display_label`, `_check_offline_engine_readiness`, `_format_card_error`, `_set_card_status`) at module scope in `ui/mixins/mtl_drawer.py`; constants on class unchanged. |
| `SearchReplaceMixin` callables | **20** (`test_mod_13`, `test_bugfix_w2a`) | New `on_clear_search_highlights` method lives on `MisoraApp` in `misora.py`. |
| `ChromeMixin` / `PanelsMixin` / `AllScriptViewMixin` | **16** / **13** / **55** | Only edit existing methods (`_build_menu`, `_hide_search_bar`, `_build_main_panels`, `_populate_as_card_body`). |
| `OptionsSettingsModal` categories | **5** (`test_mecab_ruby`) | Untouched. |
| `THEME_PRESETS` & `_detect_active_preset_name()` | Saved Light/Dark configs preserve preset identity | Amber `search_hit` tokens live in `SEARCH_HIT_PALETTE` + `get_search_hit_palette(theme)` in `ui/theme_utils.py`, avoiding key-mismatch or Light-over-Dark config merges. |
| CI suite count & version | **36** suites, `__version__ = "1.4.15.38"` | Add tests to existing CI suites; keep `__init__.py` and `ci-headless.yml` untouched. |
| Module isolation & hygiene | Zero module-scope `import misora` in `ui/`/`core/`; zero `.pyc`; N-4 symbol index | Run `py -3.12 -B tools/generate_symbol_index.py` + `--check` after code edits. |

---

## Proposed Changes

### Component 1 — XUAT Scan Diagnostics & Disguised Archive Policy

#### [MODIFY] [xuat_index.py](file:///d:/Misora-Editor/core/xuat_index.py)
1. **Line-aware decode diagnostics & `_UnsafePath` isolation inside `_scan()` (lines 607–629):**
   - Catch `_UnsafePath` **only** around `_parse_rows(path, rel, decoded.text, category)` so a cleanup archive disguised as a `.txt` dictionary records `idx.excluded_paths.append(path)` and `ScanHealth.EXCLUDED` (matching `_UnsafePath`'s documented policy without affecting `_read_source()`, where a post-discovery symlink/handle substitution still raises into `except Exception:` and sets `ScanHealth.ERROR`).
   - When `detect_encoding_and_decode(raw)` raises `UnicodeDecodeError`, enrich the recorded skip reason with the 1-based line number computed from `raw[:exc.start].count(b"\n") + 1` (e.g., `line 33, byte 4748: <original UnicodeDecodeError message>`). Keep `idx.health = ScanHealth.ERROR` (`complete=False`).
   ```python
   if raw is not None and (raw != recent or stamp != previous.file_stats.get(path)):
       digest = hashlib.sha256(raw).hexdigest()
       if rows is None or digest != previous.file_fingerprints.get(path):
           try:
               decoded = detect_encoding_and_decode(raw)
           except UnicodeDecodeError as dec_exc:
               line_no = raw[:dec_exc.start].count(b"\n") + 1
               raise ValueError(f"line {line_no}, byte {dec_exc.start}: {dec_exc}") from dec_exc
           try:
               rows = tuple(_parse_rows(path, rel, decoded.text, category))
           except _UnsafePath:
               idx.excluded_paths.append(path)
               if idx.health == ScanHealth.OK:
                   idx.health = ScanHealth.EXCLUDED
               continue
   ```
2. **Actionable diagnostic helpers on `CacheSnapshot` (after line 712):**
   - Preserve existing `problem` and `summary()` return strings verbatim for backward compatibility.
   - Add three pure read-only helpers:
     - `failure_details(self, max_items: int = 20) -> List[Tuple[str, Optional[Path], str]]`: iterates `self.enabled.items()`, yields `(cat_name, path, reason)` for every `(path, reason)` in `idx.skipped_files` (plus `(cat_name, None, idx.health.value)` if `not idx.complete and not idx.skipped_files`), capped at `max_items` when `max_items > 0`.
     - `total_failure_count(self) -> int`: total skipped/error entries across enabled categories.
     - `first_failure_summary(self, max_reason_len: int = 120) -> str`: concise single-line string for status bar / toast, e.g. `Active Game: Event\98\98_GnPEvent.txt — line 33, byte 4748: 'utf-8' codec can't decode byte 0x81...` (using root-relative path when possible, plus ` (+N more; see Log)` when multiple failures exist).
     - `diagnostic_lines(self, max_items: int = 20) -> List[str]`: full absolute path + reason lines (plus `... and K more failing file(s); see Log` overflow line when truncated) for logging, tooltips, and the read-only `Review` detail pane.

#### [MODIFY] [misora.py](file:///d:/Misora-Editor/misora.py) (XUAT Queue Polling Diagnostics, lines 13721–13758)
- In `_poll_xuat_index_queue()`, immediately after `self._publish_xuat(payload)` when `snapshot is not None`:
  - If `not snapshot.complete` or any enabled index has `skipped_files`:
    - Safely obtain `logger = getattr(self, "logger", None)`.
    - Log a warning summary (`f"XUAT scan incomplete ({snapshot.total_failure_count()} failing file(s)): {snapshot.problem}"`) followed by each line from `snapshot.diagnostic_lines(max_items=20)` so exact absolute paths and decode/read errors always appear in the Debug Console & log file.
  - If any enabled index has `excluded_paths`:
    - Log up to 10 excluded paths at `info` level (bounded).
  - When reporting `mgr.fail("reload_xuat", seq, ...)`, append `snapshot.first_failure_summary()` after `snapshot.summary()` (preserving `snapshot.summary()` so existing tests asserting category names like `BackUp Translation` in `lbl_status` stay green).

---

### Component 2 — XUAT Cache UI, Read-Only Review Diagnostics & Per-Engine Isolation

#### [MODIFY] [xuat_cache.py](file:///d:/Misora-Editor/ui/xuat_cache.py)
1. **Actionable XUAT Card Tooltip & Read-Only Review Diagnostics:**
   - In `sync_card(app)` (lines 338–340): when `app.xuat_entries is not None and app.xuat_entries.problem`, append top 3 `diagnostic_lines(max_items=3)` to `hint` (shown on both `pill` and `btn_open` tooltips) with guidance to click the pill to inspect available rows or fix/disable the failing source and refresh.
   - In `Review.__init__()` and `Review.preview()` (lines 466–552): read `snapshot = getattr(getattr(parent, "app", parent), "xuat_entries", None)` and store `self.diagnostic_lines = snapshot.diagnostic_lines(max_items=8) if snapshot is not None else []`. In `preview()`, when `self.read_only`:
     - If no row is selected: display `"Incomplete scan. Inspect available sources only. Fix or disable the failed source, then refresh before applying."` followed by `"\n\nFailing source(s):\n" + "\n".join(self.diagnostic_lines)`.
     - If a row is selected: display `_describe(row) + "\n" + row.value`, plus a compact `"\n\n[Read-only — " + first_failure + "]"` footer so the user never loses sight of why Apply is locked.
   - In `refresh()` (line 670): when `not usable(app)` and `snapshot.problem`, include `snapshot.first_failure_summary()` in the `"XUAT incomplete: ..."` message (e.g., `f"XUAT incomplete: {snapshot.problem} — {first_diag}. Refresh to retry."`).
   - In `build_header(app, frame, header)` (lines 448–456): change `width=7` to `width=0` (with compact `padx=1`) on `Open File`, `Config`, `Refresh` buttons inside the 3-column uniform grid so all 3 buttons remain unclipped at 260px / 125% DPI.
2. **Manual-Override Provenance Helpers (Preserving Strict Batch Gating):**
   - Add helper `is_manual_override_provenance(prov, box) -> bool`:
     - Returns `True` iff `isinstance(prov, tuple) and len(prov) == 3 and prov[0] == "manual_override"` and `box is not None` and `prov[1] == _uid(box)` and `prov[2] == _hash_source(box.clean_text)` (using late-resolved `_hash_mtl_source` fallback).
   - In `external_card_valid(app, box, card)` (lines 157–169):
     - If `external_gated(app)` and `is_manual_override_provenance(card.get("provenance"), box)` and not `card.get("stale")`: return `True` (allows explicit single-card `←` Apply after user explicitly clicked that engine's `↻` button, bound strictly to the exact `(box_uid, src_hash)`!).
     - Otherwise keep the exact existing `expected = external_miss_decision(app, box)` check (100% preserving `PA-05a` tests!).
   - In `all_result_valid(app, box, ctx, *, allow_untracked: bool = False, allow_manual_override: bool = False) -> bool` (lines 137–154):
     - When `allow_manual_override=True` and `is_manual_override_provenance(recorded, box)`: return `True` (used **only** by `_on_mtl_all_script_apply_selected`, `_load_mtl_all_scratchpad`, and `_refresh_mtl_all_script_view` display; `_on_mtl_all_script_apply_all` keeps default `allow_manual_override=False`!).
   - `cached_external()` remains **strictly verified-miss only** (`manual_override` results are never written to `_mtl_drawer_cache` when `external_gated(app)` is True).
3. **Clear Batch Card Feedback in `refresh_engines()` (lines 585–607):**
   - Preserve exact cache-first behavior for `Refresh All` (and `test_pa05a_headless_contract.py:671`).
   - When `status != "success"` (e.g. incomplete XUAT): in addition to `app.show_toast(message)`, update each requested external engine card's status to `"Blocked (XUAT)"` with tooltip `f"{message}\nClick ↻ on this card to translate directly, or fix/disable the failing XUAT source."` (using safe `card.get("lbl_status")` / `card.get("status_tooltip")` guards for headless stubs).
   - When XUAT matched (`decisions[active[0]][0].rows`): in addition to the existing toast, update each requested external engine card's status (when not already `"Cached"` / `"✓ Ready"`) to `"Skipped (XUAT hit)"` with tooltip `"XUAT matched. Review the XUAT Cache card or click ↻ on this card to translate directly."`.

---

### Component 3 — Per-Engine Isolation, Offline Readiness Feedback & Narrow Drawer UX

#### [MODIFY] [mtl_drawer.py](file:///d:/Misora-Editor/ui/mixins/mtl_drawer.py)
> [!NOTE]
> All new helpers are placed at **module scope** (outside `MtlDrawerMixin`) so `MtlDrawerMixin` preserves its exact **26-callable** lock (`test_mod_12_ui_mixins_mtl_drawer_extract.py`), exact 4 class constants, exact 3 `after(50, ...)` calls, and exact 1 `tk.StringVar(master=self, ...)`.

1. **Module-scope Display Label & Offline Readiness / Error Formatting Helpers:**
   ```python
   _MTL_ENGINE_DISPLAY_LABELS: Dict[str, str] = {
       "ATLAS V14 (32-bit Bridge)": "ATLAS V14",
   }

   def _engine_display_label(engine_name: str) -> str:
       return _MTL_ENGINE_DISPLAY_LABELS.get(engine_name, engine_name)

   def _set_card_status(card: Optional[Dict[str, Any]], text: str, tooltip: Optional[str] = None) -> None:
       if not isinstance(card, dict):
           return
       lbl = card.get("lbl_status")
       if lbl is not None and lbl.winfo_exists():
           lbl.config(text=text)
       tip = card.get("status_tooltip")
       if tip is not None and hasattr(tip, "set_text"):
           tip.set_text(tooltip if tooltip is not None else text)

   def _check_offline_engine_readiness(app: Any, engine_name: str) -> Optional[Tuple[str, str]]:
       """Return (short_status, full_detail) if an offline engine lacks config/S1 consent, else None."""
       from core.mtl_plugins import OFFLINE_ENGINES
       if engine_name not in OFFLINE_ENGINES:
           return None
       runtime = _safe_inst_get(app, "_mtl_plugin_runtime", None)
       cfg = _safe_inst_get(app, "mtl_config", None)
       if runtime is None or cfg is None:
           return None
       try:
           runtime.require_consent(engine_name, cfg)
           return None
       except ValueError as exc:
           detail = str(exc)
           if engine_name == "ATLAS V14 (32-bit Bridge)":
               py32 = (getattr(cfg, "atlas_python32_path", "") or "").strip()
               dll_dir = (getattr(cfg, "atlas_dll_dir", "") or "").strip()
               if not py32 or not dll_dir:
                   return (
                       "Not configured",
                       "ATLAS V14 paths are not set. Configure 32-bit Python & ATLAS directory "
                       "and save user consent in MTL Settings.",
                   )
           elif engine_name == "Local / Sugoi":
               if not (getattr(cfg, "local_mtl_url", "") or "").strip():
                   return ("Not configured", "Local / Sugoi URL is not set. Configure and save in MTL Settings.")
           elif engine_name == "Custom Offline HTTP":
               if not (getattr(cfg, "custom_offline_http_url", "") or "").strip():
                   return ("Not configured", "Custom Offline HTTP URL is not set. Configure and save in MTL Settings.")
           return ("Consent required", detail)

   def _format_card_error(engine_name: str, error_text: str) -> Tuple[str, str]:
       """Return compact (short_status, full_tooltip) for an engine card error."""
       raw = str(error_text or "Translation failed").strip()
       low = raw.lower()
       if "requires saved user consent" in low or "saved user consent" in low:
           return ("Consent required", raw)
       if "not configured" in low or "not set" in low:
           return ("Not configured", raw)
       short = raw if len(raw) <= 28 else raw[:27] + "…"
       return (f"Error: {short}", raw)
   ```
2. **Narrow-Width-Safe Top Header & Card Layout:**
   - **`_build_mtl_tab()` & `_set_mtl_drawer_mode()` (lines 91–175, 356–399):**
     - Row 1 (`hdr`): `[Dialogue]` and `[All Script]` mode toggle buttons (`side="left"`).
     - Row 2 (`self._mtl_refresh_bar`, Dialogue-only frame packed directly below `hdr`, hidden cleanly in `all_script` mode): holds `self.btn_mtl_refresh_all` (`side="right"`, retaining `self.ico_refresh` icon & `Pink.TButton`). In `_set_mtl_drawer_mode()`:
       - `"all_script"`: `pack_forget()` both `self.btn_mtl_refresh_all` and `self._mtl_refresh_bar`.
       - `"dialogue"`: re-pack `self._mtl_refresh_bar` (before `self._mtl_dialogue_ctx_bar`) and `self.btn_mtl_refresh_all`.
     - Canvas `<Configure>` binding: set `win_id` width to `max(180, e.width)` (instead of `max(220, e.width)`) and update `self.lbl_mtl_source_preview.configure(wraplength=max(160, e.width - 12))` when it exists.
   - **`_build_mtl_all_script_pane()` (line 231):**
     - Use `style="Small.TButton"` on `self.btn_mtl_all_apply_sel` alongside `btn_mtl_all_refresh_sel` so both fit cleanly at `260px` / 125% DPI.
     - Keep `self.cmb_mtl_all_engine` values as `list(self._MTL_DRAWER_ENGINE_ORDER)` (internal IDs preserved for dispatch/config parity); use `_engine_display_label(eng)` in `lbl_mtl_all_scratch_hdr`.
   - **`_rebuild_mtl_drawer_cards()` (lines 459–568):**
     - Pack card header widgets in **non-clipping priority order**:
       1. `btn_apply` (`side="left", padx=(0, 4)`) — preserves `btn_apply.winfo_rootx() < lbl_engine.winfo_rootx()` (`test_v15_s09_core_fixes_54d.py:602`).
       2. For non-XUAT engines: `btn_refresh` (`side="right", padx=(2, 0)`) packed **BEFORE** labels!
       3. Optional `btn_globe` (`side="right", padx=(2, 2)`) packed **BEFORE** labels!
       4. `lbl_engine` (`text=_engine_display_label(eng)`, `side="left", padx=(0, 4)`). When `_engine_display_label(eng) != eng`, attach `_legacy_create_tooltip(lbl_engine, eng)` so `"ATLAS V14 (32-bit Bridge)"` remains inspectable on hover.
       5. For non-XUAT engines: `lbl_status` with **`width=1`**, `anchor="w"`, packed **LAST** (`side="left", padx=(4, 4), fill="x", expand=True`), with `status_tooltip = _legacy_create_tooltip(lbl_status, "Ready")` stored in `card_entry["status_tooltip"]`.
       6. For `XUAT Cache`: `controls = xuat_cache.build_header(self, card, card_hdr)` (unchanged `pill` with `width=1, fill="x", expand=True` packed last).
3. **Per-Engine Refresh Isolation & Offline Preflight:**
   - **`_on_mtl_drawer_refresh_engine(self, engine_name)` (lines 742–745):**
     - If `engine_name == xuat_cache.ENGINE`: call `xuat_cache.refresh_dialogue(self)`.
     - Otherwise: call `self._dispatch_mtl_drawer_engine(engine_name, bypass_cache=True, bypass_xuat_gate=True)` directly (zero XUAT rescan, zero `invalidate_external`, zero sibling card wiping!).
   - **`_on_mtl_all_script_refresh_selected(self)` (lines 1360–1393):**
     - If `eng == xuat_cache.ENGINE`: call `self._dispatch_mtl_all_box(b_idx, box, eng, bypass_cache=True)` + refresh view (runs XUAT discovery as before).
     - Otherwise: call `self._dispatch_mtl_all_box(b_idx, box, eng, bypass_cache=True, bypass_xuat_gate=True)` + refresh view directly!
   - **`_dispatch_mtl_drawer_engine(self, engine_name, bypass_cache=False, bypass_xuat_gate=False)` (lines 746–840):**
     - Run `_check_offline_engine_readiness(self, engine_name)` before spawning a thread:
       - If not ready `(short_st, detail)`: call `_set_card_status(card, short_st, detail)`, clear `card["provider_text"]`/`card["provenance"]`, log at `info`, and when `bypass_cache` (single-engine click) call `self.show_toast(f"{_engine_display_label(engine_name)}: {short_st} — configure and save in MTL Settings.")`. Return immediately (0 threads/subprocesses).
     - When `xuat_cache.external_gated(self)`:
       - Compute `miss_decision = xuat_cache.external_miss_decision(self, box)`.
       - If `miss_decision is not None`: attach `("dialogue", None, self._xuat_index_seq, miss_decision)` (normal verified-miss provenance).
       - Else if `bypass_xuat_gate`: attach `("dialogue", None, None, ("manual_override", b_uid, src_hash))` (explicit direct override).
       - Else: `_set_card_status(card, "Refresh required", "Refresh XUAT Cache before translating.")` and return (preserves PA-05a fail-closed default!).
   - **`_dispatch_mtl_all_box(self, box_idx, box, eng, bypass_cache=False, bypass_xuat_gate=False)` (lines 1271–1358):**
     - Run `_check_offline_engine_readiness(self, eng)` preflight: if not ready `(short_st, detail)`, set `self._mtl_all_statuses[ctx] = "error"`, `self._mtl_all_errors[ctx] = detail`, show concise toast when `bypass_cache`, and return `False`.
     - Same `miss_decision` vs `("manual_override", b_uid, src_hash)` handling as `_dispatch_mtl_drawer_engine`.
   - **`_poll_mtl_drawer_queue(self)` (lines 922–1028):**
     - Detect `is_manual_override = len(req_meta) >= 10 and isinstance(req_meta[9], tuple) and len(req_meta[9]) == 3 and req_meta[9][0] == "manual_override"`.
     - When `is_manual_override`: bypass the `xuat_cache.usable(self)` / `req_meta[8]` gate (still enforcing `cancelled`, `stale_rev`, `stale_min`, `doc_id`, `file_p`, `open_documents`, `b_uid`, `src_hash`, `req_seq`), do **not** write to XUAT-gated `_mtl_drawer_cache`, record `prov = req_meta[9]`, and set card status to `"✓ Ready (Direct)"` with tooltip `"Translated directly (XUAT cache bypassed)."` (or All Script `"ready"`).
     - On `kind == "error"` in Dialogue mode: format via `_format_card_error(eng, str(payload))` and call `_set_card_status(card, short_st, full_tip)`.
   - **`_load_mtl_all_scratchpad()` & `_refresh_mtl_all_script_view()` & `_flush_mtl_all_scratchpad()`:**
     - Pass `allow_manual_override=True` to `xuat_cache.all_result_valid(...)` so an explicitly refreshed All Script row displays cleanly in the list/scratchpad and can be edited before `Apply Selected`.

#### [MODIFY] [misora.py](file:///d:/Misora-Editor/misora.py) (All Script Apply Selected & Translate All Preflight, lines 12430–12550)
- In `_on_mtl_all_script_apply_selected()` (line 12436): pass `allow_manual_override=True` to `all_result_valid(self, old_box, ctx_key, allow_untracked=True, allow_manual_override=True)` so explicit `Refresh Selected` results can be manually applied to that exact `(box_uid, src_hash)` while `_on_mtl_all_script_apply_all()` keeps default `allow_manual_override=False`.
- In `_on_mtl_all_script_translate_all()` (before batch worker launch, around line 12512): call `_check_offline_engine_readiness(self, eng)` (imported lazily from `ui.mixins.mtl_drawer`); if unconfigured/unconsented, show toast + status bar message and return cleanly without spawning `ThreadPoolExecutor` workers.

---

### Component 4 — Search Highlight Lifecycle, Independent `Clear Highlights` & Amber Palette Tokens

#### [MODIFY] [theme_utils.py](file:///d:/Misora-Editor/ui/theme_utils.py)
- Add WCAG AAA Amber Light/Dark search-hit tokens and helper without altering `THEME_PRESETS` keys (preserving `_detect_active_preset_name()` and existing saved configs):
  ```python
  SEARCH_HIT_PALETTE: Dict[str, Dict[str, str]] = {
      "light": {"bg": "#fde68a", "fg": "#451a03"},  # Amber 200 / Amber 950 — 12.03:1 WCAG AAA
      "dark": {"bg": "#78350f", "fg": "#fffbeb"},   # Amber 900 / Amber 50  —  8.75:1 WCAG AAA
  }

  def get_search_hit_palette(theme: Dict[str, str]) -> Dict[str, str]:
      """Return WCAG >= 4.5 readable Amber Light/Dark palette tokens for `search_hit`."""
      is_light = wcag_relative_luminance(theme.get("bg_panel", "#ffffff")) >= 0.179
      base = SEARCH_HIT_PALETTE["light" if is_light else "dark"]
      raw_bg = str(theme.get("search_hit_bg", "")).strip()
      raw_fg = str(theme.get("search_hit_fg", "")).strip()
      bg = raw_bg if HEX_COLOR_RE.match(raw_bg) else base["bg"]
      fg_pref = raw_fg if HEX_COLOR_RE.match(raw_fg) else base["fg"]
      fg = _ensure_wcag_fg(fg_pref, bg, "#1a1a1a", "#ffffff", min_ratio=4.5)
      return {"bg": bg, "fg": fg}
  ```

#### [MODIFY] [misora.py](file:///d:/Misora-Editor/misora.py) (Search Highlight Host State, Clear Action & Tag Styling)
1. Import `SEARCH_HIT_PALETTE` and `get_search_hit_palette` from `ui.theme_utils`.
2. In `MisoraApp.__init__` (alongside search state init): initialize `self._search_highlights_active: bool = True`.
3. Add `on_clear_search_highlights(self, *, silent: bool = False) -> None` on `MisoraApp` (keeps `SearchReplaceMixin` at **20** callables):
   - Sets `self._search_highlights_active = False`.
   - Removes `"search_hit"` tag (presentation-only; zero text/dirty/Undo mutation) from:
     - `txt_dialogue`, `txt_continuous`, `txt_box0_summary`, `txt_all_script` (if present and `winfo_exists()`).
     - Every card in `getattr(self, "_as_visible_cards", {}).values()` and `getattr(self, "_as_card_pool", ())` whose `txt_body` exists.
   - Preserves `active_search_results`, `search_file_groups`, `txt_results`, `_selected_result_idx`, and `active_search_options`.
   - If `not silent` and `hasattr(self, "show_toast")`: calls `self.show_toast("Cleared search highlights (results preserved)")`.
4. In `_configure_editor_rich_tags()` (lines 2425–2435):
   - Configure `"search_hit"` using `sh = get_search_hit_palette(t)` (`background=sh["bg"], foreground=sh["fg"], underline=True`).
   - Raise `"line_overflow"`, `"ngui_tag"`, `"search_hit"`, and then `widget.tag_raise("sel")` (guarded in `try/except tk.TclError`) so text selection stays visible above highlights. Also raise `"sel"` after `"search_hit"` in `_highlight_ngui_tags()` (lines 3881, 3902).
5. In `_highlight_dialogue_matches(self, explicit_span=None)` (lines 7386–7419):
   - Keep `self.txt_dialogue.tag_remove("search_hit", "1.0", tk.END)` at the top.
   - If `explicit_span is not None`: apply explicit highlight and return (ensures clicking a search result always highlights!).
   - Immediately before re-matching `self.active_search_options`, guard with `if not getattr(self, "_search_highlights_active", True): return`.

#### [MODIFY] [all_script_view.py](file:///d:/Misora-Editor/ui/mixins/all_script_view.py)
- In `_populate_as_card_body()` (lines 1162–1176): add `txt.tag_remove("search_hit", "1.0", tk.END)` and guard search highlighting with `getattr(self, "_search_highlights_active", True) and self.active_search_options and self.active_search_options.query.strip()`.

#### [MODIFY] [chrome.py](file:///d:/Misora-Editor/ui/mixins/chrome.py)
- In `_build_menu()` (around line 286): add `self.edit_menu.add_command(label="Clear Search Highlights", command=self.on_clear_search_highlights)` right before `"Clear Search Results"`. (Indexes 0–1 remain Undo/Redo; `_idx_edit_insert_continuation` is computed dynamically via `index("end")`.)
- In `_hide_search_bar()` (lines 717–721): immediately after setting `self._search_bar_visible = False`, invoke:
  ```python
  clear_hl = getattr(self, "on_clear_search_highlights", None)
  if callable(clear_hl):
      clear_hl(silent=True)
  ```
  (Safe on minimal `SimpleNamespace` stubs in `test_bugfix_w3a_ui_shell_codec.py`!)

#### [MODIFY] [panels.py](file:///d:/Misora-Editor/ui/mixins/panels.py)
- In `_build_main_panels()` (`tab_search_frame` `left_header`, lines 103–121):
  - Pack `self.btn_clear_res` (`side="right"`), add `self.btn_clear_highlights = ttk.Button(left_header, text="Clear Highlights", style="Small.TButton", command=self.on_clear_search_highlights)` packed `side="right", padx=(0, 3)` with tooltip `"Clear editor search highlights (keep search results)"`, and pack `self.lbl_results_title` (`width=1, side="left", fill="x", expand=True`) last so buttons never clip in narrow left docks.

#### [MODIFY] [search_replace.py](file:///d:/Misora-Editor/ui/mixins/search_replace.py)
- In `on_start_search()` (around line 242): set `self._search_highlights_active = True`.
- In `_select_result_index(self, idx, jump=True)` (around line 738, once `jump` is confirmed): set `self._search_highlights_active = True` before updating views / highlighting so clicking any result after closing Search or clicking `Clear Highlights` cleanly re-highlights the match (in Dialogue, Box 0 summary, Plain Text, and All Script modes).
- In `on_clear_search()` (lines 814–823): clear `active_search_options` and results, call `clear_hl = getattr(self, "on_clear_search_highlights", None); if callable(clear_hl): clear_hl(silent=True)` (with direct `tag_remove` fallback for minimal stubs that omit `on_clear_search_highlights`), and keep `_highlight_continuous_matches()` call when present.

---

### Component 5 — Tests & Symbol Index (Zero CI Count Conflict)

#### [MODIFY] [test_pa05a_headless_contract.py](file:///d:/Misora-Editor/tests/test_pa05a_headless_contract.py)
- Add tests covering:
  1. Disguised cleanup archive inside `Active Game` records `ScanHealth.EXCLUDED` + `excluded_paths` (`complete=True`), while post-discovery `_read_source()` swap still records `ScanHealth.ERROR` (`complete=False`).
  2. Strict `UnicodeDecodeError` in 1 of N files records `ScanHealth.ERROR` (`complete=False`), captures exact file path + line/byte reason in `skipped_files`, `CacheSnapshot.failure_details()`, `first_failure_summary()`, and `diagnostic_lines()`, and logs exact path + reason in `_poll_xuat_index_queue()` + populates `sync_card` tooltip and `Review` detail pane.
  3. Per-engine Dialogue `↻` (`_on_mtl_drawer_refresh_engine`) and All Script `Refresh Selected` isolate single external engine dispatch (no XUAT rescan, no sibling card wipe, works even on incomplete XUAT or XUAT hit, binds `("manual_override", uid, src_hash)` allowing manual `←` / `Apply Selected` while blocking bulk `Apply All` and never leaking into XUAT-gated `_mtl_drawer_cache`), while `Refresh All` and `Translate All` remain strictly fail-closed and show `"Blocked (XUAT)"` / `"Skipped (XUAT hit)"` card feedback.

#### [MODIFY] [test_pa05b_headless_contract.py](file:///d:/Misora-Editor/tests/test_pa05b_headless_contract.py)
- Add tests covering:
  1. Unconfigured / unconsented offline engines (`ATLAS V14 (32-bit Bridge)`, `Local / Sugoi`, `Custom Offline HTTP`) surface `"Not configured"` / `"Consent required"` on card `lbl_status` + actionable tooltip + All Script error on refresh with **0** worker threads or subprocesses spawned.
  2. `_engine_display_label("ATLAS V14 (32-bit Bridge)") == "ATLAS V14"` while `_MTL_DRAWER_ENGINE_ORDER`, `OFFLINE_ENGINES`, and card dict keys preserve `"ATLAS V14 (32-bit Bridge)"`.

#### [MODIFY] [test_bugfix_w2b_mtl_concurrency_drawer.py](file:///d:/Misora-Editor/tests/test_bugfix_w2b_mtl_concurrency_drawer.py)
- Add tests covering:
  1. Per-engine refresh isolation (clicking `Google ↻` does not wipe `DeepL` card or call `_refresh_xuat_index_async`).
  2. Card header pack priority (`btn_refresh` / `btn_globe` packed before `lbl_status(width=1)`) and `Refresh All` dedicated row geometry helper invariants.

#### [MODIFY] [test_bugfix_w2a_search_engine_mixin.py](file:///d:/Misora-Editor/tests/test_bugfix_w2a_search_engine_mixin.py)
- Add tests covering:
  1. `_hide_search_bar()` invokes `on_clear_search_highlights(silent=True)`, clearing `search_hit` across `txt_dialogue`, `txt_continuous`, `txt_box0_summary`, and pooled All Script cards without mutating text, dirty flag, or Undo/Redo, and suppressing re-highlighting on subsequent `_highlight_dialogue_matches()` / `_populate_as_card_body()` calls.
  2. Independent `on_clear_search_highlights()` preserves `active_search_results` and `search_file_groups`; subsequent `_select_result_index(idx, jump=True)` re-enables `_search_highlights_active` and re-highlights the match.
  3. `get_search_hit_palette(theme)` achieves WCAG >= 4.5 (actual 12.03:1 Light / 8.75:1 Dark) across all 4 `THEME_PRESETS`, differs from `highlight_bg`, and does not alter `THEME_PRESETS` keys or `_detect_active_preset_name()`.

#### [MODIFY] [MISORA_SYMBOL_INDEX.md](file:///d:/Misora-Editor/docs/architecture/MISORA_SYMBOL_INDEX.md)
- Regenerate solely via `py -3.12 -B tools/generate_symbol_index.py` and verify via `--check`.

---

## Verification Plan

### Automated Tests (Zero `.pyc`, `-B -W error::SyntaxWarning`)
1. **Syntax & Bytecode Check:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m py_compile core/xuat_index.py ui/xuat_cache.py ui/theme_utils.py ui/mixins/mtl_drawer.py ui/mixins/search_replace.py ui/mixins/chrome.py ui/mixins/panels.py ui/mixins/all_script_view.py misora.py
   ```
2. **Targeted Contract & Lock Suites:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_mod_01_ui_foundation_extract tests.test_mod_06_ui_mixins_chrome_extract tests.test_mod_07_ui_mixins_panels_extract tests.test_mod_10_ui_mixins_all_script_view_extract tests.test_mod_12_ui_mixins_mtl_drawer_extract tests.test_mod_13_ui_mixins_search_replace_extract tests.test_bugfix_w2a_search_engine_mixin tests.test_bugfix_w2b_mtl_concurrency_drawer tests.test_bugfix_w3a_ui_shell_codec tests.test_pa05a_headless_contract tests.test_pa05b_headless_contract
   ```
3. **Full 36-Suite CI Headless Parity + N-4 Symbol Index Check:**
   - Run all 36 suites listed in `.github/workflows/ci-headless.yml` Step D.
   - Run `py -3.12 -B tools/generate_symbol_index.py --check`.
   - Verify 0 new `.pyc` files and `0` leftover `atlas_worker.py` processes.

### Manual Verification (Local Windows Live Tk QA on `7023000.unity3d`)
1. **Incomplete XUAT Diagnostics (`PriconneRe-TL` with broken `Event\98\98_GnPEvent.txt`):**
   - Open `D:\A\Misora\sample\7023000.unity3d` Box 1 (`uid=11`).
   - Click `XUAT Cache` `[Refresh]`: verify pill shows `Scan incomplete`, tooltip & Log & Status Bar report exact path `Event\98\98_GnPEvent.txt` + `line 33, byte 4748`, `Open File`/`Apply` stay disabled, and clicking the pill opens read-only `Review` showing `CheerUpHeroes.txt:13` alongside the failing file reason.
2. **Per-Engine Isolation & Offline Consent Feedback:**
   - With `use_xuat_cache=True` and XUAT still incomplete, click `Google ↻`: verify `Google` translates Box 1 cleanly (~0.5s) with `✓ Ready (Direct)` without triggering a 10s XUAT rescan, and `←` Apply works.
   - Click `ATLAS V14 ↻` (unconfigured config): verify card immediately displays `Not configured` (with full MTL Settings tooltip) and toast, with `0` worker processes spawned and `Google` card intact.
   - Click `Refresh All`: verify fail-closed XUAT gate with `"Blocked (XUAT)"` card feedback and actionable failing-file toast.
   - Repeat in `All Script` mode (`Refresh Selected` on `Google` & `ATLAS V14` vs `Translate All`).
3. **Narrow Drawer Visual Check (260px width, Light & Dark, 96/125% DPI):**
   - Verify `ATLAS V14` short label (with full `ATLAS V14 (32-bit Bridge)` hover tooltip), `←`, `🌐`, `↻` card buttons, `XUAT Cache` `Open File | Config | Refresh`, and top-level `Refresh All` have zero clipping.
4. **Search Highlight Lifecycle & Amber Palette (Light & Dark):**
   - Run Find in `7023000.unity3d`: verify Amber highlight (`#FDE68A`/`#451A03` Light, `#78350F`/`#FFFBEB` Dark) is distinct from purple selection and NGUI tags.
   - Click `Clear Highlights` (and test `Edit -> Clear Search Highlights`): verify editor highlights clear while Search Results remain populated, navigating boxes does not resurrect highlights, and clicking a search result re-highlights it cleanly without mutating text/dirty/Undo state.
   - Close Search bar (`✕` / `Esc`): verify editor highlights clear immediately and remain cleared during editing/navigation.
