# Misora Installation Integrity & Global Repair UX Redesign — Implementation Handoff Report (v1.6.11)

- **Date:** 2027-01-02
- **Plan Reference:** [Rev 7 Blueprint](https://github.com/ImaterialC/A/blob/fec1a98ca6c99e5dc104bce54cab4f85c6da685b/Misora/Plans/2027-01-02_Integrity_And_Global_Repair_UX_Redesign_Plan.md)
- **Target Repo:** `D:\Misora-Editor` (uncommitted working tree on top of `703bd858`, bumped to `v1.6.11` per owner approval)
- **Owner Decisions Applied:** Build on `703bd858` · `v1.6.11` · CLI Option 7 `auto=False` (open HTML on `[R]`) · Conditional `(Recommended)` on clean `Auto/Misora` duplicates.

---

## Summary of Implemented Changes (BUG-01..BUG-29)

1. **4-Way Provenance, Benign Quirk Filtering & Single-Pass Integrity (`core/`):**
   - `__init__.py`: bumped `__version__` to `"1.6.11"`.
   - `core/global_reference.py`: added `PROVENANCE_*` constants, `is_legacy_global_path()`, `classify_provenance()`, and fixed `protect()` to unlock `Auto/Misora` JP-layout overlaps (`BUG-05`) and non-Global translated LipSync bundles (`BUG-21`).
   - `core/installed_bundles.py`: added `is_benign_cygames_quirk()` & `structural_warnings()` (`BUG-07`).
   - `core/regional_integrity.py`: provenance-first `compare()` & `variants()`; skips `global_reference.baseline()` for `JP_TRANSLATION` & `UNCATALOGUED` (`BUG-26`); stops flagging untouched `OFFICIAL_GLOBAL` as `review=True` on benign Cygames quirks, repeated cues, JP nameplates, or `audio_unverified` (`BUG-07`).
   - `core/bundle_integrity.py`: added `provenance` on `Health`, fixed `GLOBAL_OK`/`REGIONAL_DIFFERENCE` evaluation order before `_adv_health_metrics()` (`BUG-06`), fixed `_guard()` call-site trap passing `view` & `original` to `protect()`, and added single-pass `check_integrity_with_views()`.
   - `core/translation_inspector.py`: updated `classify()` and `_inspect()` to pass `view`/`original` to `protect()`, recompute `regional` post-load, and ignore benign quirks (`BUG-05`, `BUG-19`, `BUG-21`).

2. **Planner, Transactional Duplicates, State, Story & `youagain` Guard (`core/`):**
   - `core/repair_plan.py`: refined `language()` & `_select_parts()` for exact CDN JP copies with ASCII loanwords, 1-word English, accented Latin, and neutral symbols (`BUG-08`); added `assess_from_views()` short-circuiting healthy `OFFICIAL_GLOBAL` without `preview_merge()` (`BUG-09`), routing `JP_TRANSLATION`/`UNCATALOGUED` without `baseline()` (`BUG-26`), and surfacing JP-origin `UNTRANSLATED_JP` (`BUG-27`); filters `d.review` strictly to review-resolvable blockers (`BUG-09`).
   - `core/repair_duplicates.py` *(NEW)*: grouped duplicate classifier (`BYTE_IDENTICAL`, `AUTO_MISORA_VS_LEGACY_GLOBAL`, `AMBIGUOUS`), locked SHA-verified `resolve_duplicate_group()` with `.bak` & checksummed receipt, `list_duplicate_receipts()`, and `undo_duplicate_resolution()` (`BUG-01`, `BUG-15`).
   - `core/regional_merge.py`: added Wave 0 `story_qc.glued_adv_boundaries` spacing guard inside `stage_values()` for patched ADV boxes (`BUG-04`).
   - `core/repair_state.py`: normalized Windows root matching, fail-soft `records(..., strict=False)` in `exclusions()`, `<50 ms` `summarize_jobs()` (`BUG-02`), `{family}_{sid}.json` naming with legacy `{sid}.json` fallback (`BUG-24`), normalized catalog check `(catalog.get(...) or "") != (r["G"] or "")` (`BUG-27`), relaxed whole-slot break check (`BUG-18`), and `requeue_qc_blocked()` (`BUG-22`).
   - `core/repair_story.py` & `core/story_packet.py`: human-readable packet filenames, `dispatch._batch_prompts` paste-ready `PROMPT.txt` + clipboard copy, dual ZIP inbox collection (`.results.zip` + `work_dir/inbox/`), `dashboard_views()` adapter (`BUG-03`, `BUG-29`), read-only Box 0 `context_meta` (`BUG-18`), full-box QC context (`BUG-23`), and recoverable `"QC Blocked"` phase (`BUG-22`).

3. **Dispatch, Reset, Unified Session, CLI Hub & Desktop GUI (`core/`, `ui/`):**
   - `core/story_dispatch.py`: initialized `kind, note = "missing", ""` before loop (`BUG-20`).
   - `core/story_reset.py`: added rollback-safe handling for `RepairJobs/`, `IntegrityReports/`, `repair_reviews/`, `global_repair/`, `duplicate_resolutions/`, and `verified_no_text` across `work` and `all` scopes (`BUG-03`).
   - `core/repair_session.py`: canonical-path `TriageEntry` keying & deterministic 8-bucket precedence (`BUG-01`, `BUG-28`), conditional `IMPORT` & overwrite-safe `EXPORT` (`BUG-09`), 0-scan `refresh_metadata()` & `<1 s` `refresh_sids()` (`BUG-25`), CSP-nonce `<500 KB` `integrity_report.html` (lazy `Healthy` JSON table, zero `<pre>` JSON dumps) + `integrity_log.html` (`BUG-16`), and `<50 ms` `manage_active_jobs_cli()` (`BUG-03`, `BUG-17`).
   - `core/story_launcher.py`: Main Menu active repair summary, Dashboard `repair_story.dashboard_views()`, Option 7 `<50 ms` fast-path entry, and single flat English hub (`auto=False`, 1-flow `Replace -> Queue -> Dispatch`, grouped duplicates, grouped review, targeted refresh) (`BUG-03`, `BUG-13`, `BUG-15`, `BUG-25`).
   - `ui/kernels/bundle_tools_kernel.py`, `ui/dialogs/bundle_integrity_dialog.py`, `ui/dialogs/bundle_audit_common.py`: added `reserve_paths()` for detached/duplicate open-tab safety, restored `HEALTH_ISSUE` & `boxes missing spaces` counters (`BUG-11`), single-pass scan with `auto=False` & worker-side session cloning (`BUG-10`), `Actionable` default filter & triage presets, `Open HTML Report` button, and themed `acquire_modal()` dialogs for Global Repair & Duplicate Resolution (`BUG-10`, `BUG-15`).

---

## Verification Status

- **Executed:** `python -B -W error::SyntaxWarning -m py_compile ...` across all 19 modified/new `.py` files -> **`PY_COMPILE_OK`** (0 `.pyc` files created).
- **Unverified (deferred per Core Coding Defaults hard stop):** Unit tests, Tier 1/Tier 2 suites, live Windows Tk/CLI/Chrome QA, source docs sync, and N-4 symbol index refresh.

---

[HANDOFF: READY FOR TESTING & CHORES]
- Changes: `__init__.py` (`1.6.11`), `core/global_reference.py` (`classify_provenance`, `protect`), `core/installed_bundles.py` (`is_benign_cygames_quirk`, `structural_warnings`), `core/regional_integrity.py` (`compare`, `variants`), `core/bundle_integrity.py` (`check_integrity_with_views`, `_inspect_one`, `_guard`), `core/translation_inspector.py` (`classify`, `_inspect`), `core/repair_plan.py` (`language`, `_select_parts`, `assess_from_views`), `core/repair_duplicates.py` *(NEW: `group_duplicates`, `resolve_duplicate_group`, `undo_duplicate_resolution`)*, `core/regional_merge.py` (`stage_values` `youagain` guard), `core/repair_state.py` (`records`, `summarize_jobs`, `exclusions`, `verify`, `stage`, `requeue_qc_blocked`), `core/repair_story.py` (`send`, `_answers`, `_full_box_qc_inputs`, `collect`, `dashboard_views`), `core/story_packet.py` (`context_meta`), `core/story_dispatch.py` (`kind, note` init), `core/story_reset.py` (repair artifact matrix), `core/repair_session.py` (`TriageEntry`, `classify_triage_entry`, `Session`, `refresh_metadata`, `refresh_sids`, CSP HTML, `manage_active_jobs_cli`), `core/story_launcher.py` (`_show_runs`, `_collect_active_views`, `_resolve_duplicates_cli`, `_review_unresolved_cli`, `_integrity_hub_cli`, `installed_tools`), `ui/kernels/bundle_tools_kernel.py` (`reserve_paths`), `ui/dialogs/bundle_integrity_dialog.py` (`counts`, `values`), `ui/dialogs/bundle_audit_common.py` (`_clone_session_for_worker`, `_execute`, `_filter`, `_resolve_duplicates`, `_global_repair`, `_style_child_modal`, `acquire_modal`).
- Test Focus: (1) 4-way provenance & post-dedup `Auto/Misora` overlap without `MISORA_GLOBAL_*` (`BUG-05`, `BUG-21`, `BUG-26`); (2) `_guard()` mutation on unlocked `Auto/Misora` overlap & non-Global LipSync; (3) `OFFICIAL_GLOBAL` with `cmd 35`/repeated cues/different wraps resolving cleanly to `HEALTHY` without calling `preview_merge()` (`BUG-06`, `BUG-07`, `BUG-09`); (4) `language()` & `_select_parts()` loanwords/short EN/neutral symbols (`BUG-08`) + JP-origin `UNTRANSLATED_JP` + `repair_state.verify()` non-Global catalog check (`BUG-27`); (5) `records(strict=False)` mixed-case Windows roots & corrupt journal resilience (`BUG-02`); (6) `stage_values()` `youagain` spacing guard & full-box QC `QC Blocked` recovery (`BUG-04`, `BUG-22`, `BUG-23`); (7) grouped `DUPLICATE_PAIR` archive + Undo receipt round-trip (`BUG-01`, `BUG-15`); (8) `story_reset.py` `work` vs `all` rollback journal preservation (`BUG-03`); (9) CSP-nonce HTML report size/escaping/lazy `Healthy` table (`BUG-16`) & Desktop `auto=False` / `acquire_modal` / `reserve_paths` (`BUG-10`, `BUG-11`); (10) `test_v162_integrity_and_translation_inspection.py` backward-compatibility lock (22/22) and English-only string guard (`BUG-12`).
- Remaining Chores: Write & run `tests/test_integrity_global_repair_redesign.py`; run `python -B -W error::SyntaxWarning -m tests.run_tier --tier 1` and `--tier 2`; run live Windows CLI/Tk/Chrome QA (read-only 3,019-file scan + disposable copy E2E); update `docs/architecture/ARCHITECTURE.md` & `PROJECT_STATE.md`; regenerate & check `docs/architecture/MISORA_SYMBOL_INDEX.md` (N-4); lint/Rule 22/0-`.pyc` checks.
