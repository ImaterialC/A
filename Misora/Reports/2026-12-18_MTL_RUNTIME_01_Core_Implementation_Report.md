# Core Implementation Handoff Report — `MTL-RUNTIME-01` (Issue #51)

- **Date:** 2026-12-18 (Asia/Bangkok)
- **Target Repo & Branch:** `ImaterialC/Misora-Editor` · `fix/mtl-runtime-01-xuat-search` off `main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b` (`__version__ = "1.4.15.38"`, unchanged)
- **Approved Plan:** `ImaterialC/A` `Misora/Plans/2026-12-18_MTL_RUNTIME_01_Implementation_Plan.md` (`e676de2c46f6d4c839a05dd5721bc34007c11407`)
- **Binding Addenda Enforced:**
  - Addendum #1: `Misora/Reviews/2026-12-18_MTL_RUNTIME_01_Plan_Review.md` (`9f2367eb4ffffe218dcbe7c9e30d2df4f90f743c`)
  - Addendum #2: `Misora/Reviews/2026-12-18_MTL_RUNTIME_01_Peer_Review_Synthesis_Addendum2.md` (`804132ffe9605ca420a1817cc108ecf14eb7703b`)

---

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes
1. **`core/xuat_index.py`**
   - `_format_decode_error()` + `_scan()`: BOM-aware 1-based line number & absolute byte offset reporting for strict `UnicodeDecodeError` failures (keeping `ScanHealth.ERROR` / `complete=False`); isolates `_UnsafePath` specifically around `_parse_rows()` so disguised cleanup archives record `ScanHealth.EXCLUDED` without masking `_read_source()` swap detection.
   - `CacheSnapshot`: added `total_failure_count()`, `failure_details()`, `_display_failure_path()`, `first_failure_summary()`, and `diagnostic_lines()` while preserving existing `problem` and `summary()` strings.
2. **`ui/xuat_cache.py`**
   - Canonical 4-tuple provenance helpers `make_manual_override_provenance(app, box)` and `is_manual_override_provenance(prov, app, box)` using late-resolved `_hash_mtl_source` and `_get_box_uid`.
   - `all_result_valid(..., allow_manual_override=False)` and `external_card_valid()` updated to accept valid `manual_override` provenance on explicit single-box apply while keeping bulk `Apply All` (`allow_manual_override=False`) and `cached_external()` strictly fail-closed.
   - `sync_card()`, `Review`, `review_matches()`, `refresh()`, and `build_header()`: actionable failing-file tooltip/detail lines, 0-hit read-only `Review` opening (`len(rows) == 0` guarded in `Review.move()`), pill `"hand2"` cursor on `match.problem`, and `width=0` non-clipping `Open File | Config | Refresh` buttons.
   - `refresh_engines()` + `_set_external_cards_status()`: differentiates `"Cancelled"`, `"Refresh required"` (superseded), `"Blocked (XUAT)"`, `"XUAT error"`, and `"Skipped (XUAT hit)"` card feedback.
3. **`ui/mixins/mtl_drawer.py`** *(26-callable lock preserved; all new helpers at module scope)*
   - `_engine_display_label()`, `_set_card_status()`, `_check_offline_engine_readiness()` (fail-closed when `_mtl_plugin_runtime` or `mtl_config` is absent), `_format_card_error()`.
   - `_build_mtl_tab()`, `_set_mtl_drawer_mode()`, `_build_mtl_all_script_pane()`, `_rebuild_mtl_drawer_cards()`: display-only `"ATLAS V14"` card label (full `"ATLAS V14 (32-bit Bridge)"` preserved in config/dispatch/cache/tooltip), right-side action buttons (`btn_refresh`, `btn_globe`) packed before expanding `lbl_status(width=1)`, dedicated `_mtl_refresh_bar` row for `Refresh All`, and responsive preview wraplength.
   - `_on_mtl_drawer_refresh_engine()`, `_dispatch_mtl_drawer_engine()`, `_on_mtl_all_script_refresh_selected()`, `_dispatch_mtl_all_box()`, `_poll_mtl_drawer_queue()`, `_flush_mtl_all_scratchpad()`, `_load_mtl_all_scratchpad()`, `_refresh_mtl_all_script_view()`: isolated single-engine dispatch with 4-tuple `manual_override` two-stage queue bypass (skipping both XUAT gates and both LRU cache writes on override success, preserving valid `manual_override` during `_flush_mtl_all_scratchpad()`).
4. **`ui/theme_utils.py`**
   - Added `SEARCH_HIT_PALETTE` (`#fde68a`/`#451a03` Light = 12.03:1, `#78350f`/`#fffbeb` Dark = 8.75:1) and `get_search_hit_palette(theme)` without altering `THEME_PRESETS` keys.
5. **`ui/mixins/chrome.py`, `ui/mixins/panels.py`, `ui/mixins/all_script_view.py`, `ui/mixins/search_replace.py`, `misora.py`**
   - `misora.py`: `_poll_xuat_index_queue()` logs exact failing file paths/reasons and `excluded_paths` and appends `first_failure_summary()` to `mgr.fail(...)`; `MisoraApp.on_clear_search_highlights()` clears editor `search_hit` tags without mutating results/text/dirty/Undo; `_configure_editor_rich_tags()` & `_highlight_ngui_tags()` apply Amber `search_hit` tokens and raise `"sel"`; `_highlight_dialogue_matches()` and `_switch_dock_tab()` enforce `_search_highlights_active`; `_on_mtl_all_script_apply_selected()` passes `allow_manual_override=True`; `_on_mtl_all_script_translate_all()` runs `_check_offline_engine_readiness()` preflight.
   - `chrome.py`: `Edit -> Clear Search Highlights` menu item; `_hide_search_bar()` invokes `on_clear_search_highlights(silent=True)`.
   - `panels.py`: `Clear Highlights` button in Search dock header (packed right before expanding `lbl_results_title(width=1)`); `_set_left_panel_visible(False)` clears highlights when collapsing `"search"` tab.
   - `all_script_view.py`: `_populate_as_card_body()` and `_highlight_continuous_matches()` honor `_search_highlights_active`.
   - `search_replace.py`: `on_start_search()` and `_select_result_index(..., jump=True)` re-enable `_search_highlights_active`; `on_clear_search()` delegates highlight clearing.

### Verification Performed (Core Scope)
- **Single BOM-safe in-memory syntax & AST hygiene check (`py -3.12 -B -W error::SyntaxWarning -c`):**
  - `COMPILED_OK=9` (`core/xuat_index.py`, `ui/xuat_cache.py`, `ui/theme_utils.py`, `ui/mixins/mtl_drawer.py`, `ui/mixins/search_replace.py`, `ui/mixins/chrome.py`, `ui/mixins/panels.py`, `ui/mixins/all_script_view.py`, `misora.py`).
  - `AST_LOCKS_OK=5` (`MtlDrawerMixin=26`, `SearchReplaceMixin=20`, `ChromeMixin=16`, `PanelsMixin=13`, `AllScriptViewMixin=55`; zero module-scope `import misora` in `ui/` and `core/`).
  - `PYC_COUNT=75` (`0` new `.pyc` files; `py_compile` was NOT used).
- **Unverified (deferred per quota split):** Unit tests, full 36-suite CI headless verification, N-4 symbol index regeneration, and local Windows live Tk QA on `7023000.unity3d` were **not** executed in this coding-only session.

### Test Focus
- **XUAT scan diagnostics & `_UnsafePath` policy:**
  - Strict `UnicodeDecodeError` (UTF-8, BOM, UTF-16 LE/BE) records `ScanHealth.ERROR` (`complete=False`) with accurate 1-based line and file byte offset, surfaces exact path/reason in `CacheSnapshot.diagnostic_lines()`, `first_failure_summary()`, `_poll_xuat_index_queue()` logs, `sync_card` tooltip, and read-only `Review` (including 0-hit boxes).
  - Disguised cleanup archive inside `Active Game` records `ScanHealth.EXCLUDED` (`complete=True`), while post-discovery `_read_source()` substitution still records `ScanHealth.ERROR`.
- **Per-engine MTL isolation & 4-tuple `manual_override` invariants:**
  - Dialogue card `↻` (`Google`, `DeepL`, etc.) and All Script `Refresh Selected` bypass XUAT rescan/invalidation, leave sibling cards intact, reject stale/cross-doc/cross-box/cross-hash tuples, skip both `_mtl_drawer_cache_put()` and `xuat_cache.record_external_cache()`, allow manual `←` / `Apply Selected` (and preserve provenance in `_flush_mtl_all_scratchpad()`), and stay blocked from bulk `Apply All`.
  - `Refresh All`, `Translate All`, `F8`, legacy dialogs, and `MTLEngine.translate()` remain fail-closed when `use_xuat_cache=True`, with clear card feedback (`Blocked (XUAT)`, `Skipped (XUAT hit)`, `Cancelled`, `Refresh required`).
- **Offline readiness & narrow drawer layout:**
  - Unconfigured/unconsented `ATLAS V14 (32-bit Bridge)`, `Local / Sugoi`, and `Custom Offline HTTP` fail closed on `_check_offline_engine_readiness()` with `"Not configured"` / `"Consent required"` card status and `0` worker threads/subprocesses spawned.
  - Display-only `"ATLAS V14"` label (`_MTL_DRAWER_ENGINE_ORDER` & internal IDs preserved); right-side action buttons and dedicated `Refresh All` bar remain unclipped at `260px`.
- **Search highlight lifecycle & Amber palette:**
  - `_hide_search_bar()`, `_set_left_panel_visible(False)` on `"search"`, and `_switch_dock_tab("files")` clear `search_hit` tags without mutating text/dirty/Undo and prevent re-application across `_highlight_dialogue_matches()`, `_populate_as_card_body()`, and `_highlight_continuous_matches()`.
  - `on_clear_search_highlights()` preserves `active_search_results` and re-highlights on `_select_result_index(..., jump=True)`.
  - `get_search_hit_palette()` yields WCAG >= 4.5 Amber Light/Dark tokens without changing `THEME_PRESETS` keys.

### Remaining Chores
1. Author regression tests in the existing CI suites (`tests/test_pa05a_headless_contract.py`, `tests/test_pa05b_headless_contract.py`, `tests/test_bugfix_w2a_search_engine_mixin.py`, `tests/test_bugfix_w2b_mtl_concurrency_drawer.py`) keeping CI at **36** suites.
2. Regenerate and verify N-4 symbol index: `py -3.12 -B tools/generate_symbol_index.py` and `py -3.12 -B tools/generate_symbol_index.py --check`.
3. Run targeted MOD/PA/bugfix suites and full 36-suite headless CI check under `py -3.12 -B -W error::SyntaxWarning` and assert `0` new `.pyc` files.
4. Run live Windows Tk QA against `D:\A\Misora\sample\7023000.unity3d` and `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text` (Light & Dark themes, narrow `260px` drawer, Search highlight lifecycle, `Google ↻`, unconfigured `ATLAS V14 ↻`, `Refresh All`, `0` orphan processes) and publish verification report + screenshots to `ImaterialC/A` / `ImaterialC/Misora-Reference`.
5. Merge PR into `main`, then cleanly integrate `main` into `feature/gloss-01` (keeping Draft PR #50's GLOSS scope isolated).
