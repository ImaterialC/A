# Peer Review Synthesis & Binding Addendum #2 — `MTL-RUNTIME-01` (Issue #51)

- **Date:** 2026-12-18 (Asia/Bangkok)
- **Author:** Misora Lead Project AI (under full owner repository authority)
- **Inputs Synthesized:**
  - [Implementation Plan](../Plans/2026-12-18_MTL_RUNTIME_01_Implementation_Plan.md) (`e676de2c`)
  - [Lead Plan Review & Addendum #1](../Reviews/2026-12-18_MTL_RUNTIME_01_Plan_Review.md) (`9f2367eb`)
  - Independent Technical Review (full plan + baseline audit, verdict: `CONDITIONAL GO`)
  - Independent Critique (Qwen — public Issue #51 + baseline audit; `ImaterialC/A` private inaccessible)
- **Disposition:** **`FINAL PROJECT-LEAD-GO` (Binding Addendum #2 supersedes conflicting 3-tuple / `py_compile` details in `e676de2c` and `9f2367eb`)**

---

## 1. Accepted P0 Blockers (Mandatory Before / During Coding)

1. **P0-1 — Two-Stage Queue Validation for `manual_override` (`ui/mixins/mtl_drawer.py::_poll_mtl_drawer_queue`):**
   - Bypassing only the first XUAT gate (`req_meta[8]` / `xuat_cache.usable(self)`) is insufficient because both All Script and Dialogue branches perform a **second** `external_miss_decision()` check later in `_poll_mtl_drawer_queue()`.
   - **Binding rule:** Validate `is_manual_override` once using the single canonical 4-tuple validator. Always enforce ordinary freshness/identity checks (`cancelled`, `stale_rev`, `stale_min`, `doc_id`, `file_p`, `open_documents`, `b_uid`, `src_hash`, `req_seq`). Then branch cleanly:
     - Valid `manual_override` -> skip BOTH `usable()`/`req_meta[8]` AND the later `external_miss_decision()` check; bind the 4-tuple provenance; populate only the target Dialogue card or All Script selected box.
     - Ordinary gated request -> keep both existing strict `usable()` + `external_miss_decision()` checks unchanged.

2. **P0-2 — Single Canonical 4-Tuple Validator & Hash Parity (`ui/xuat_cache.py`, `ui/mixins/mtl_drawer.py`):**
   - Replace every remaining 3-tuple check (`len(prov) == 3`, `len(req_meta[9]) == 3`) with the 4-tuple `("manual_override", id(app.current_doc), b_uid, src_hash)`.
   - Define one canonical `xuat_cache.is_manual_override_provenance(prov, app, box) -> bool` in `ui/xuat_cache.py` checking all 4 elements (`prov[0] == "manual_override"`, `prov[1] == id(app.current_doc)`, `prov[2] == _uid(box)`, `prov[3] == _hash_source(box.clean_text)`), where `_hash_source` late-resolves `_hash_mtl_source` via `ui.legacy_seam.resolve_legacy_callable("_hash_mtl_source", _fallback_hash_mtl_source)` (no module-scope `import misora`).
   - Reuse `xuat_cache.is_manual_override_provenance(...)` everywhere (`_poll_mtl_drawer_queue`, `_flush_mtl_all_scratchpad`, `external_card_valid`, `all_result_valid`). Do not duplicate ad-hoc tuple-length checks.

3. **P0-3 — Skip BOTH Cache Writes on Manual Override (`ui/mixins/mtl_drawer.py::_poll_mtl_drawer_queue`):**
   - In both Dialogue and All Script `kind == "success"` paths, when `is_manual_override` is True, skip **both** `self._mtl_drawer_cache_put(eng, src_hash, payload)` **and** `xuat_cache.record_external_cache(self, eng, src_hash, prov)`.
   - `Apply All`, `Refresh All`, `Translate All`, `F8`, legacy dialogs, and `MTLEngine.translate()` remain 100% fail-closed and never consume `manual_override`.

4. **P0-4 — Zero-`.pyc` Syntax Check (`py_compile` Forbidden):**
   - `py -3.12 -B -m py_compile` still writes `__pycache__/*.pyc` by design and violates CI Step B (`zero .pyc`).
   - **Binding rule:** Replace `py_compile` with CI Step A's in-memory UTF-8-SIG `compile(src, path, "exec")` under `py -3.12 -B -W error::SyntaxWarning` (zero bytecode files written).

---

## 2. Accepted P1 / P2 Hardening Items (Mandatory in Scope)

1. **P1-1 — Fail-Closed Offline Readiness Preflight (`ui/mixins/mtl_drawer.py::_check_offline_engine_readiness`):**
   - For recognized `OFFLINE_ENGINES`, if `_mtl_plugin_runtime` or `mtl_config` is `None`, return `("Consent required", ...)` instead of `None` (ready), preventing worker thread startup when runtime/config is missing. Preserve secret scrubbing on errors.
2. **P1-2 — Read-Only `Review` Opens on Zero-Hit Boxes When Scan Is Incomplete (`ui/xuat_cache.py`):**
   - In `review_matches()`, include `(inspect and (m.rows or m.problem))` so clicking the `"Scan incomplete"` pill opens read-only `Review` with exact failing-source diagnostics even when the active box has 0 XUAT matches.
   - In `Review.move()`, guard `len(rows) == 0` (`max(0, (len(rows) - 1) // self.PAGE * self.PAGE)`) and display `Rows 0 of 0` safely.
   - In `sync_card()`, set `pill` cursor to `"hand2"` when `match and (match.rows or match.problem)`.
3. **P1-3 — Clear Highlights on Search Dock Tab Switch (`misora.py::_switch_dock_tab`):**
   - When switching away from `"search"` (e.g., to `"files"`), invoke `on_clear_search_highlights(silent=True)` so all three Search-hide paths (`_hide_search_bar`, `_set_left_panel_visible(False)`, `_switch_dock_tab("files")`) clear highlights consistently.
4. **P2-1 — BOM-Aware Decode Line/Byte Offset (`core/xuat_index.py::_scan`):**
   - Compute line number and absolute byte offset encoding-aware across UTF-8, CP932, UTF-16 LE (`b"\n\x00"`), and UTF-16 BE (`b"\x00\n"`), accounting for BOM length when present.
5. **P2-2 — Consistent Failure Counting (`core/xuat_index.py::CacheSnapshot`):**
   - Count `len(idx.skipped_files)` plus `1` for any incomplete enabled category with empty `skipped_files`; use `"failure(s)"` wording when category-level fallbacks are included, matching `first_failure_summary()` and `diagnostic_lines()`.
6. **P2-3 — Accurate Non-Success Card Status (`ui/xuat_cache.py::refresh_engines`):**
   - Label cards `"Blocked (XUAT)"` only when the snapshot is incomplete/unusable; use `"Cancelled"` / `"Refresh required"` for `status in ("cancelled", "superseded")`, and `"XUAT error"` for unexpected refresh errors.

---

## 3. Reconciled / Non-Blocking Notes from Qwen Critique

- **XUAT Fail-Closed & `test_pa05a:671`:** Already satisfied in `e676de2c`. `ScanHealth.ERROR` stays fail-closed (`complete=False`), `xuat_cache.refresh_engines()` stays cache-first for `Refresh All` (keeping `test_pa05a:671` green without amendment), and per-card `_on_mtl_drawer_refresh_engine(eng)` for non-XUAT engines dispatches directly without invoking `_refresh_xuat_index_async` or `_publish_xuat -> invalidate_external()`.
- **Document-Close Cache Hygiene:** `misora.py::_prune_document_caches()` already prunes `_mtl_all_results`, `_mtl_all_statuses`, `_mtl_all_errors`, `_mtl_all_provenance`, and `_xuat_choices` on close/reload; Dialogue cards reset on box/doc change.
- **AST / Mixin Locks (`test_mod_06/07/10/12/13`):** Smart Agent must preserve exact callable counts (`16/13/55/26/20`), exact `after()` counts (`MtlDrawerMixin`: 3 × `50`; `SearchReplaceMixin`: 2 × `100`; `AllScriptViewMixin`: 0), exact `tk.*Var` counts, zero unused runtime imports, `xuat_cache.is_manual_override_provenance` attribute access (symtable clean), and legacy seam resolvers (`best_contrast_fg`, `NGUI_TAG_RE`, `_hash_mtl_source`, `_get_box_uid`).
- **Deferred Live ATLAS QA Gate:** Live `ATLAS V14` supervised worker verification (`DEC-25`) remains a local Windows manual QA gate after configuring 32-bit Python + ATLAS dir + S1 consent in `MTL Settings`; do not weaken S1 consent in code.
