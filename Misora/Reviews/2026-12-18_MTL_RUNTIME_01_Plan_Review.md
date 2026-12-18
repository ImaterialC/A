# Lead Plan Review & Coding Authorization — `MTL-RUNTIME-01` (Issue #51)

- **Date:** 2026-12-18 (Asia/Bangkok)
- **Reviewer:** Misora Lead Project AI (under full owner repository authority)
- **Plan Under Review:** [2026-12-18_MTL_RUNTIME_01_Implementation_Plan.md](../Plans/2026-12-18_MTL_RUNTIME_01_Implementation_Plan.md) (`e676de2c46f6d4c839a05dd5721bc34007c11407`)
- **Diagnostic Baseline:** [2026-12-18_MTL_Runtime_Local_Diagnostic.md](../Reports/2026-12-18_MTL_Runtime_Local_Diagnostic.md) (`e893af2389539a9ded8f60963bc4f000e72bd0a8`)
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` `main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b` (`__version__ = "1.4.15.38"`, unchanged)
- **Verdict:** **`READY WITH BINDING ADDENDUM` (`PROJECT-LEAD-GO` for Smart Agent Core/GUI Coding Only)**

---

## 1. Plan Audit Summary

The proposed plan is architecturally sound, evidence-backed, and preserves all hard repository invariants:
- Keeps `PA-05a` fail-closed semantics on `UnicodeDecodeError` / read / traversal errors while surfacing exact failing file paths, line/byte offsets, and reasons across logs, status bar, toast, XUAT pill tooltip, and read-only `Review`.
- Fixes `_parse_rows()` `_UnsafePath` disguised-archive handling to `ScanHealth.EXCLUDED` without weakening `_read_source()` post-discovery swap detection (`ScanHealth.ERROR`).
- Cleanly separates per-engine external refresh (`Google ↻`, `ATLAS V14 ↻`, etc. / All Script `Refresh Selected`) from batch cache-first flows (`Refresh All`, `Translate All`, `Apply All`, `F8`, legacy dialogs, `MTLEngine.translate()`).
- Preserves all mixin callable locks (`MtlDrawerMixin` 26, `SearchReplaceMixin` 20, `ChromeMixin` 16, `PanelsMixin` 13, `AllScriptViewMixin` 55), 5 `OptionsSettingsModal` categories, `THEME_PRESETS` keys, and zero CI-count conflict with Draft PR #50 (`feature/gloss-01`).

---

## 2. Binding Lead Addendum (4 Mandatory Adjustments During Coding)

1. **`_flush_mtl_all_scratchpad()` Manual-Override Fix (`ui/mixins/mtl_drawer.py`):**
   - Live source `_flush_mtl_all_scratchpad()` does **not** call `xuat_cache.all_result_valid(...)`; it calls `xuat_cache.external_miss_decision(self, found[1])` directly and returns early when `expected is None`, and overwrites provenance on write.
   - **Required fix:** Check `existing_prov` against `xuat_cache.is_manual_override_provenance(existing_prov, self, found[1])` **before** returning on `expected is None`. When a valid `manual_override` entry is being flushed, allow the flush and **preserve** `existing_prov` (do not overwrite it with `external_miss_decision(...)`).

2. **Cross-Document `manual_override` Identity (`ui/xuat_cache.py`, `ui/mixins/mtl_drawer.py`):**
   - Bind manual-override provenance as a 4-tuple `("manual_override", id(self.current_doc), b_uid, src_hash)` (verified by `is_manual_override_provenance(prov, app, box)` checking `id(app.current_doc)`, `_uid(box)`, and `_hash_source(box.clean_text)`) so it cannot collide across two different open `StoryDocument` instances sharing a `uid` and text.

3. **Complete Search-Close & Continuous Highlight Guard (`ui/mixins/panels.py`, `ui/mixins/all_script_view.py`):**
   - In addition to `_hide_search_bar()` (`ui/mixins/chrome.py`), also invoke `on_clear_search_highlights(silent=True)` (safely guarded via `getattr`) inside `PanelsMixin._set_left_panel_visible(self, visible)` when `not visible` and `getattr(self, "_left_dock_tab", "") == "search"` so collapsing the Search Results drawer also clears editor highlights immediately.
   - Guard `AllScriptViewMixin._highlight_continuous_matches()` (in addition to `_populate_as_card_body()`): when `not getattr(self, "_search_highlights_active", True)`, remove `"search_hit"` from `txt_continuous` and visible cards and return without re-applying highlights.

4. **Strict Quota Split — Smart Agent Stops After Core/GUI Coding (`GLOBAL-RULE.md`):**
   - **Smart Agent Scope (NOW):** Create branch `fix/mtl-runtime-01-xuat-search` off `main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b`, implement Components 1–4 across the production source files (`core/xuat_index.py`, `ui/xuat_cache.py`, `ui/theme_utils.py`, `ui/mixins/mtl_drawer.py`, `ui/mixins/search_replace.py`, `ui/mixins/chrome.py`, `ui/mixins/panels.py`, `ui/mixins/all_script_view.py`, `misora.py`) incorporating Addendum items 1–3 above, run at most **one** quick `py -3.12 -B -W error::SyntaxWarning -m py_compile ...` check, publish the `[HANDOFF: READY FOR TESTING & CHORES]` report to `ImaterialC/A/Misora/Reports/2026-12-18_MTL_RUNTIME_01_Core_Implementation_Report.md`, and **STOP**.
   - **Chores Agent Scope (NEXT, after Smart stops):** Author Component 5 tests in the 4 existing test suites, regenerate & `--check` `docs/architecture/MISORA_SYMBOL_INDEX.md`, run targeted + full 36-suite CI verification + local Windows Live Tk QA on `7023000.unity3d`, and publish the verification report to `ImaterialC/A`.
   - Do **not** touch PR #50 / `feature/gloss-01`, `__init__.py`, `.github/workflows/ci-headless.yml`, or sister repository `PriconneRe-TL`.
