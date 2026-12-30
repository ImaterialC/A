# Misora Editor — Test Suite Audit, Risk-Tiered Testing (Tier 0–3) & Pruning Plan

**Date:** 2026-12-30  
**Target Repo:** `D:\Misora-Editor` (`v1.6.4`)  
**Benchmark Model:** Kyouka Asset Explorer tiered test runner (`tests/run_tier.py` + `quality.yml`, 2026-12-30)

---

## Goal Description

Audit all **136 test files** (**1,337 unittest cases**, **59,962 lines**) in `tests/`, introduce a **Kyouka-aligned risk-tiered test runner** (`tests/run_tier.py`) with an explicit **Tier 0 (smoke-only)** lane for low-risk changes (`config`, `icon/assets`, `docs`, version bumps, `.bat` wrappers), and prune redundant, stale, fixture-blocked, and Tkinter-flaky test suites without weakening Misora's core binary/AST/XUAT/Undo/security safety guarantees.

### Current Audit Baseline (`v1.6.4`)

| Metric | Current State | Proposed Target (Option A — Recommended) | Delta |
|---|---:|---:|---:|
| Total `tests/test_*.py` files | **136** | **37** *(36 kept + 1 consolidated `test_architecture_guard.py`)* | **-99 files (-72.8%)** |
| Total unittest cases (discovery) | **1,337** | **~608** *(Tier 1: ~173 · Tier 2: +435)* | **-729 cases (-54.5%)** |
| Total test LOC | **59,962** | **~21,320** *(+ ~210L `tests/run_tier.py`)* | **-38,642 lines (-64.4%)** |
| Live Tkinter widget test files in `tests/` | **83** *(all Non-CI)* | **0** *(live GUI/DPI remains in `MANUAL_QA.md`)* | **-83 files (-100%)** |
| Proprietary bundle (`storydata_1001005.unity3d`) gated files | **8** *(all Non-CI)* | **0** | **-8 files (-100%)** |
| Unit tests run on **Tier 0** change (config/icon/doc) | **687** *(always runs full CI)* | **0** *(compile + JSON/asset import smoke only)* | **-687 cases (-100%)** |
| Unit tests run on **Tier 1** change (core safety) | **687** | **~173** *(14 suites)* | **-514 cases (-74.8%)** |
| Unit tests run on **Tier 2** change (subsystems/CLI/parsers) | **687** | **~608** *(37 suites = Tier 1 + Tier 2)* | **-79 cases (-11.5%)** |

### Key Audit Findings

1. **58% of all test lines (`34,781 / 59,962`) sit in 86 Non-CI files that suffer from test rot:**
   - **83 / 86** instantiate live `tk.Tk()` / `MisoraApp()` windows (subject to `Tcl_AsyncDelete` cross-test teardown aborts and order-dependent flakes documented in `docs/project/TEST_DEBT.md`).
   - **8 / 86** require the missing proprietary `storydata_1001005.unity3d` fixture (`test_misora_core`, `test_misora_ui_integration`, `test_phase1_manual_verification`, `test_phase2_required`, `test_s1_open_file_safety`, `test_s2_dirty_contract`, `test_s8b2_memory_guards`, `test_s9b_replace_all_bundle_safety`).
   - **58 / 86** are chronological sprint/phase files (`22 test_p3_s*` + `16 test_v15_s*` + `15 test_s1..s9*` + `5 test_phase1..5*` = `22,787` lines).
   - **Zero core safety loss proof:** Out of **58** `core/*.py` production modules, **55** are already exercised by the surviving headless suites. Only **1** module (`core/font_manager.py`) was referenced exclusively by Non-CI suites (`test_v15_s02_fonts_ruler_metrics.py`, `test_v15_s11_xuat_archiving_progress.py`), and **1** pure-headless Non-CI suite (`test_stab_w1_09_jpkey_provenance_xuat_clear.py`, 7 cases) is valuable enough to **promote into Tier 1**.
2. **15 of the 50 current CI files are heavy AST/extraction scaffolding:**
   - `test_mod_01_ui_foundation_extract.py` through `test_mod_13_ui_mixins_search_replace_extract.py` (**13 files, 66 cases, 3,392 lines**) spawn 13 redundant subprocesses to verify the `DEF-10` UI decomposition. Their durable architectural invariants (zero module-scope `import misora` across `ui/**`, 9-mixin `MisoraApp` MRO lock, `ui/ruby_layout.py` zero-`tkinter`, `core/story_worker.py` zero-`core.*`, `tools/generate_symbol_index.py` coverage) can be consolidated cleanly into **1 compact file** (`tests/test_architecture_guard.py`, ~4 cases, ~80 lines).
   - `test_pa01_layout_contract.py` (6 cases, 282L) and `test_pa02b_headless_contract.py` (18 cases, 839L) are largely static UI/widget source-text policing suites.
3. **Hidden CI-lock trap caught by audit:**
   - **6 surviving Tier 2 files** currently read `.github/workflows/ci-headless.yml` and assert hardcoded module names inside it:
     - `tests/test_mecab_ruby_headless_contract.py:1230`
     - `tests/test_pa02a_headless_contract.py:582`
     - `tests/test_pa03_headless_contract.py:402`
     - `tests/test_pa04_headless_contract.py:707`
     - `tests/test_pa05a_headless_contract.py:753`
     - `tests/test_pa05b_headless_contract.py:787`
   - Replacing the hardcoded 50-suite list in `ci-headless.yml` with `python -B -W error::SyntaxWarning -m tests.run_tier -v` requires updating those 6 assertions to inspect `tests/run_tier.py` (while retaining any `permissions: contents: read` security check on `ci-headless.yml`).

---

## Tier Architecture (Tier 0 – Tier 3)

```mermaid
flowchart TD
    A["Changed files from git diff (or explicit --tier / $TEST_TIER)"] --> B{"All changed files in Tier 0?"}
    B -- "Yes (config, icons/assets, docs, *.md, *.bat, __init__.py)" --> T0["Tier 0: Smoke-Only (0 unit tests)<br/>Compile all .py + JSON config valid + asset import smoke + hygiene"]
    B -- "No" --> C{"Any file matches Tier 2 subsystem/CLI/parser/CI paths?"}
    C -- "No (core safety, undo, AST, XUAT, codec, release, requirements)" --> T1["Tier 1: Core Safety (14 suites, ~173 tests)<br/>Fast pure-Python data-safety, binary/AST/XUAT/Undo/security/arch guard"]
    C -- "Yes (story_*, glossary_*, subtitle_*, lipsync_*, mtl/mecab/ruler/integrity/ui-mixins/CI)" --> T2["Tier 2: Full Headless Contracts (37 suites, ~608 tests)<br/>Tier 1 + Story CLI, Glossary v4, Subtitles, LipSync, MTL/MeCab, Integrity, Ruler"]
    T2 -. "Pre-release / On-demand only (Never in GitHub CI)" .-> T3["Tier 3: Manual & Hardware QA (docs/project/MANUAL_QA.md)<br/>Native Windows 125% DPI, ATLAS 32-bit, local MeCab dict, live game client"]
```

### Exact Path Classification Rules for `tests/run_tier.py`

| Tier | Trigger Paths | What Runs in CI | Unit Tests |
|---|---|---|---:|
| **Tier 0** *(Smoke-Only)* | `docs/**`, `assets/**` *(icons, splash, fonts, `assets/*.py`)*, `*.md`, `*.txt` *(excluding `requirements.txt`)*, `*.png`, `*.jpg`, `*.jpeg`, `*.gif`, `*.webp`, `*.ico`, `*.svg`, `*.ttf`, `*.otf`, `misora_config.default.json`, `*.bat`, `__init__.py`, `LICENSE`, `.gitignore`, `.gitattributes`, `.gdrive-sync-filter`, `.agents/**`, `.github/FUNDING.yml`, `.github/copilot-instructions.md` | Step A (BOM-safe compile) + Step B (hygiene + `misora_config.default.json` JSON validity + `assets` import smoke) + Step C (N-4 parity, no-op for non-`.py`) + Step E (`0 .pyc`) | **0** |
| **Tier 1** *(Core Safety)* | Default fallback for core/editor safety code: `core/story_ast.py`, `core/bundle_*.py` *(non-audit)*, `core/undo_journal.py`, `core/xunity_sync.py`, `core/xuat_*.py`, `core/script_codec.py`, `core/search_engine.py`, `core/security.py`, `core/inject_workflow.py`, `core/win_clipboard.py`, `core/win_chrome.py`, `tools/release/**`, `requirements.txt`, `misora.py` *(unless Tier 2 files also touched)*, and Tier 1 test files | Tier 0 checks + **14 Tier 1 suites** | **~173** |
| **Tier 2** *(Subsystems, Parsers, CLI & UI Mixins)* | `core/story_*` *(CLI/workflow/worker/family)*, `core/glossary_*`, `core/subtitle_*`, `core/lipsync_*`, `core/bundle_integrity.py`, `core/translation_inspector.py`, `core/installed_bundles.py`, `core/mtl_*`, `core/atlas_*`, `core/mecab_*`, `core/ruler_tiers.py`, `core/adv_*`, `core/original_snapshot.py`, `core/tier2_backup.py`, `core/ai_prompt_presets.py`, `ui/**` *(see Open Question #2)*, `.github/workflows/ci-headless.yml`, `tests/run_tier.py`, Tier 2 test files | Tier 0 checks + **Tier 1 + 23 Tier 2 suites (37 suites total)** | **~608** |
| **Tier 3** *(Manual / External QA)* | Native Windows 125% OS DPI, licensed ATLAS 32-bit DLL, local MeCab dictionary, proprietary `storydata_1001005.unity3d`, live *Princess Connect! Re:Dive* client | Manual checklist in `docs/project/MANUAL_QA.md` (excluded from CI) | **Manual** |

> [!NOTE]
> `requirements.txt` is explicitly excluded from Tier 0's `*.txt` suffix match and routed to **Tier 1** so dependency changes are never skipped.

---

## User Review Required

> [!IMPORTANT]
> **Two irreversible / policy decisions require your explicit sign-off before execution begins:**
> 1. **Pruning depth (Option A vs Option B vs Option C)** — whether to delete all 85 obsolete/Tkinter/fixture Non-CI files (Option A, Kyouka parity: 0 Tkinter tests), keep 5 lean local live-Tk smoke suites (Option B), or cut even deeper into Tier 2 (Option C).
> 2. **`ui/**` classification in `tests/run_tier.py`** — whether edits to `ui/**` stay in **Tier 2** (conservative for Misora's UI mixins/kernels) or move to **Tier 0** (exact Kyouka parity: smoke-only compile + import).

---

## Open Questions

> [!IMPORTANT]
> Please confirm your preference on these 3 choices before I execute any file deletions or edits:
>
> 1. **Pruning Depth:**
>    - **Option A (Recommended — Balanced Kyouka-Style, 0 Tkinter tests):** Delete 100 files (all 85 Non-CI Tkinter/fixture/sprint suites + 13 `test_mod_01..13` replaced by 1 `test_architecture_guard.py` + 2 static layout policing suites `test_pa01_layout_contract` & `test_pa02b_headless_contract`). Result: **37 files (~608 tests)** split into Tier 0 (`0`), Tier 1 (`~173`), Tier 2 (`~608`).
>    - **Option B (Keep 5 Local Live-Tk Smoke Files as Opt-In `--tier live-tk`):** Same as Option A, except keep `test_v162_dialogs_live_tk.py`, `test_v161_theme_live_tk.py`, `test_v154_adv_live_tk.py`, `test_pa02b_live_tk.py`, `test_v15_track5_live_tk.py` (5 files, 26 tests) for manual local Windows Tk runs (never run in CI). Result: **42 files**.
>    - **Option C (Ultra-Lean Kyouka-Extreme, ~22 files / ~300 tests):** Same as Option A, plus also prune UI-mixin/feature mock suites (`test_bugfix_w2a`, `test_bugfix_w2b`, `test_bugfix_w3a`, `test_pa01_layout_helpers`, `test_pa02a`, `test_pa03`, `test_pa04`, `test_pa05a`, `test_pa05b`) keeping only pure binary/AST/XUAT/Undo/Story/Glossary/Sub/LipSync/Integrity/MeCab/Release tests.
>
> 2. **How should `ui/**` edits be classified by `--tier auto`?**
>    - **Choice 1 (Recommended for Misora):** Keep `ui/kernels/**`, `ui/mixins/**`, `ui/ruby_layout.py`, `ui/adv_inspector.py` in **Tier 2** (since they hold business/routing logic); keep `assets/**`, `misora_config.default.json`, `docs/**`, `*.md`, `*.ico/*.png`, `*.bat`, `__init__.py` in **Tier 0**. *(Optionally put pure theme/visual files like `ui/dark_menubar.py`, `ui/theme*` in Tier 0.)*
>    - **Choice 2 (Exact Kyouka Parity):** Put **all `ui/**`** in **Tier 0** (compile + import smoke only, 0 unit tests).
>
> 3. **Should we also add 1 tiny headless unit test for `core/font_manager.py`?**
>    - `core/font_manager.py` is the only `core/*.py` module currently covered solely by Non-CI suites being deleted (`test_v15_s02_fonts_ruler_metrics.py`). Adding 2–3 pure-headless fallback tests (~40 lines) guarantees **100% non-zero `core/*.py` coverage** — or we can skip it if you consider font metrics UI/cosmetic.

---

## Proposed Changes

*(Detailed below assuming **Option A + Choice 1**, adjustable immediately based on your answers above.)*

---

### Component 1: Risk-Tiered Test Runner & Architecture Guard

#### [NEW] [run_tier.py](file:///d:/Misora-Editor/tests/run_tier.py)

Add a stdlib-only risk-tiered unittest runner modeled directly on Kyouka's `tests/run_tier.py`:
- `TIER1_MODULES` (**14 suites**, ~173 cases):
  1. `tests.test_architecture_guard` *(new consolidated replacement for `test_mod_01..13`)*
  2. `tests.test_bugfix_w1a_core_data_safety`
  3. `tests.test_bugfix_w1b_replace_undo_save_kernel`
  4. `tests.test_bugfix_w3b_audit_hardening`
  5. `tests.test_stab_w1_04_v2_empty_and_inject_contract`
  6. `tests.test_stab_w1_05_ast_voice_span`
  7. `tests.test_stab_w1_06_xuat_mixed_eol_safety`
  8. `tests.test_stab_w1_07_xuat_norm_escape_index`
  9. `tests.test_stab_w1_09_jpkey_provenance_xuat_clear` *(promoted from Non-CI — pure headless)*
  10. `tests.test_stab_w1_10_batch_rawbytes_mock_deepcopy`
  11. `tests.test_stab_w1_11_bundle_external_fingerprint`
  12. `tests.test_script_codec`
  13. `tests.test_s9a_search_unicode`
  14. `tests.test_release`
- `TIER2_MODULES` (**23 suites**, 435 cases — runs on top of Tier 1):
  1. `tests.test_story_family`
  2. `tests.test_story_workflow_headless_contract`
  3. `tests.test_story_cli_resilience_and_ui`
  4. `tests.test_glossary_v4_core`
  5. `tests.test_glossary_desktop`
  6. `tests.test_glossary_desktop_preferences`
  7. `tests.test_sub01_subtitle_model_and_codecs`
  8. `tests.test_sub01_subtitle_io_and_search`
  9. `tests.test_sub02_subtitle_workspace_ui`
  10. `tests.test_lipsync_others_io`
  11. `tests.test_lipsync_editor_integration`
  12. `tests.test_v162_integrity_and_translation_inspection`
  13. `tests.test_v161_headless_contract`
  14. `tests.test_pa01_layout_helpers`
  15. `tests.test_pa02a_headless_contract`
  16. `tests.test_pa03_headless_contract`
  17. `tests.test_pa04_headless_contract`
  18. `tests.test_pa05a_headless_contract`
  19. `tests.test_pa05b_headless_contract`
  20. `tests.test_mecab_ruby_headless_contract`
  21. `tests.test_bugfix_w2a_search_engine_mixin`
  22. `tests.test_bugfix_w2b_mtl_concurrency_drawer`
  23. `tests.test_bugfix_w3a_ui_shell_codec`
- `classify_path(raw_path: str) -> int`:
  - Checks `requirements.txt` first (`return 1`).
  - Matches Tier 0 (`_TIER0_EXACT`, `_TIER0_PREFIXES`, `_TIER0_SUFFIXES`) → `return 0`.
  - Matches Tier 2 (`_TIER2_EXACT`, `_TIER2_PREFIXES`) → `return 2`.
  - Otherwise defaults safely to `return 1`.
- `detect_changed_files(base: str | None)` → `git diff --name-only <base>...HEAD`, falling back to `git diff --name-only <base> HEAD`, then `HEAD~1 HEAD`; if unavailable (e.g. shallow/initial push), safely defaults to Tier `1`.
- CLI interface: `python -B -W error::SyntaxWarning -m tests.run_tier [--tier auto|0|1|2|all] [--base REF] [-v]`.

#### [NEW] [test_architecture_guard.py](file:///d:/Misora-Editor/tests/test_architecture_guard.py)

Replaces all 13 `test_mod_01..13` extraction suites (3,392 lines → ~80 lines) with 4 fast in-process AST/structural checks:
1. `test_ui_package_zero_module_scope_import_misora`: AST scan of every `ui/**/*.py` file confirming zero top-level `import misora` / `from misora ...`.
2. `test_pure_modules_boundary_guards`: `ui/ruby_layout.py` has zero `tkinter` imports; `core/story_worker.py` has zero `core.*` imports.
3. `test_misora_app_mixin_mro_lock`: verifies `MisoraApp` inherits the 9 established mixins in recorded MRO order without instantiating `tk.Tk()`.
4. `test_symbol_indexer_includes_ui_and_core`: verifies `tools.generate_symbol_index.INDEXED_PATHSPECS` covers `misora.py`, `core/*.py`, `assets/*.py`, and `ui/**/*.py`.

---

### Component 2: Update Self-Referential CI-Lock Assertions in Surviving Suites

#### [MODIFY] 6 surviving Tier 2 test files

Update the hardcoded `.github/workflows/ci-headless.yml` module-registration assertions in these 6 files so they verify registration in `tests/run_tier.py` instead (keeping any workflow security check such as `permissions: contents: read` on `ci-headless.yml`):

| File | Line | Change |
|---|---:|---|
| [test_mecab_ruby_headless_contract.py](file:///d:/Misora-Editor/tests/test_mecab_ruby_headless_contract.py#L1230-L1235) | ~1230 | Keep `permissions: contents: read` check on `ci-headless.yml`; verify `tests.test_mecab_ruby_headless_contract` in `tests/run_tier.py` |
| [test_pa02a_headless_contract.py](file:///d:/Misora-Editor/tests/test_pa02a_headless_contract.py#L580-L595) | ~582 | Verify `tests.test_pa02a_headless_contract` in `tests/run_tier.py` and `tests.run_tier` invoked by `ci-headless.yml` |
| [test_pa03_headless_contract.py](file:///d:/Misora-Editor/tests/test_pa03_headless_contract.py#L400-L415) | ~402 | Verify `tests.test_pa03_headless_contract` in `tests/run_tier.py` |
| [test_pa04_headless_contract.py](file:///d:/Misora-Editor/tests/test_pa04_headless_contract.py#L705-L720) | ~707 | Verify `tests.test_pa04_headless_contract` in `tests/run_tier.py` |
| [test_pa05a_headless_contract.py](file:///d:/Misora-Editor/tests/test_pa05a_headless_contract.py#L750-L765) | ~753 | Verify `tests.test_pa05a_headless_contract` in `tests/run_tier.py` |
| [test_pa05b_headless_contract.py](file:///d:/Misora-Editor/tests/test_pa05b_headless_contract.py#L785-L800) | ~787 | Verify `tests.test_pa05b_headless_contract` in `tests/run_tier.py` |

---

### Component 3: Prune Redundant, Stale, Fixture-Gated & Tkinter Test Files (100 Files)

#### [DELETE] 15 Consolidated / Static-Policing CI Files (`90 cases`, `4,513 lines`)

- **Consolidated into `test_architecture_guard.py` (13 files):**
  - `tests/test_mod_01_ui_foundation_extract.py`
  - `tests/test_mod_02_ui_widgets_extract.py`
  - `tests/test_mod_03_ui_dialogs_common_extract.py`
  - `tests/test_mod_04_ui_dialogs_mtl_extract.py`
  - `tests/test_mod_05_ui_dialogs_xuat_extract.py`
  - `tests/test_mod_06_ui_mixins_chrome_extract.py`
  - `tests/test_mod_07_ui_mixins_panels_extract.py`
  - `tests/test_mod_08_ui_mixins_side_drawer_extract.py`
  - `tests/test_mod_09_ui_mixins_speaker_autocomplete_extract.py`
  - `tests/test_mod_10_ui_mixins_all_script_view_extract.py`
  - `tests/test_mod_11_ui_mixins_shell_integration_extract.py`
  - `tests/test_mod_12_ui_mixins_mtl_drawer_extract.py`
  - `tests/test_mod_13_ui_mixins_search_replace_extract.py`
- **Static UI/layout source-text policing (2 files):**
  - `tests/test_pa01_layout_contract.py`
  - `tests/test_pa02b_headless_contract.py`

#### [DELETE] 85 Non-CI Tkinter / Fixture-Gated / Chronological Sprint Files (`643 cases`, `34,213 lines`)

*(If Option B is chosen, the 5 highlighted live-Tk smoke suites are retained instead of deleted.)*

| Group | Count | Files | Reason |
|---|---:|---|---|
| **Phase 3 Sprint Probes** | 22 | `test_p3_s02_hygiene.py` … `test_p3_s23_dead_code_cleanup.py` | Historical Phase 2.5/3 sprint TDD suites; 21/22 spawn live Tk roots, superseded by Tier 1/2 domain contracts. |
| **v1.5 Sprint Probes** | 16 | `test_v15_s01_stability_remediation.py` … `test_v15_s11e_polish_splash_menu_tooltips.py` | Historical v1.4/v1.5 live-Tk sprint suites; includes known stale debt (`s01::test_probe_2`, `s09::test_probe_2`). |
| **Early Stabilization S1–S9** | 14 | `test_s1_open_file_safety.py`, `test_s2_dirty_contract.py`, `test_s3_document_close.py`, `test_s4_view_model_sync.py`, `test_s5_bulk_replace_safety.py`, `test_s6_threading_decoupling.py`, `test_s7_undo_speaker_safety.py`, `test_s8a_dialog_grab_safety.py`, `test_s8b1_notification_manager.py`, `test_s8b2_memory_guards.py`, `test_s8b3_encoding_detection.py`, `test_s8b4_ui_polishing.py`, `test_s9b_replace_all_bundle_safety.py`, `test_s9c_workspace_safety.py` | Live-Tk + proprietary `storydata_1001005.unity3d` fixture dependency; core invariants already in Tier 1 (`bugfix_w1a/w1b`, `stab_w1_*`). |
| **Stabilization Wave Live-Tk** | 10 | `test_stab_w0_02_teardown_lifecycle.py`, `test_stab_w0_03_timer_dialog_hygiene.py`, `test_stab_w1_01_multifile_replace_safety.py`, `test_stab_w1_02_singlefile_replace_undo.py`, `test_stab_w1_03_speaker_paste_undo.py`, `test_stab_w1_08_state_undo_lifecycle_safety.py`, `test_stab_w2_01_t03_all_script_highlight.py`, `test_stab_w2_02_t08a_geometry_win64.py`, `test_stab_w2_03_t08b1_narrow_reachability.py`, `test_stab_w2_04_t15_cross_file_clipboard_meta.py` | Live-Tk + stale AST count contract (`w2_03::test_06`); pure-headless `test_stab_w1_09` is promoted to Tier 1. |
| **Early Phase 1–5 Suites** | 5 | `test_phase1_manual_verification.py`, `test_phase2_required.py`, `test_phase3_performance_config.py`, `test_phase4_import_export_preview.py`, `test_phase5_mtl_security_preview.py` | Early prototype verification; live-Tk + proprietary bundle fixture. |
| **Package A Live-Tk** | 5 | `test_pa02a_live_tk.py`, `test_pa02b_live_tk.py` *(Opt B keep)*, `test_pa03_live_tk.py`, `test_pa04_live_tk.py`, `test_pa05a_live_tk.py` | Headless behavioral contracts already preserved in Tier 2; live DPI QA lives in `MANUAL_QA.md`. |
| **Recent Track / Release Live-Tk** | 6 | `test_v15_track1_core_bugfixes.py`, `test_v15_track4_live_tk.py`, `test_v15_track5_live_tk.py` *(Opt B keep)*, `test_v154_adv_live_tk.py` *(Opt B keep)*, `test_v161_theme_live_tk.py` *(Opt B keep)*, `test_v162_dialogs_live_tk.py` *(Opt B keep)* | Live Windows Tk UI tests; non-CI. |
| **Ticket Regressions (Live-Tk)** | 4 | `test_t01_empty_state_overlay.py`, `test_t02_next_tooltip.py`, `test_t04_overflow_line4_numerator.py`, `test_t08a_tooltip_clamping.py` | Cosmetic/tooltip live-Tk widget tests. |
| **Legacy Core/UI/Preview** | 3 | `test_misora_core.py`, `test_misora_ui_integration.py`, `test_preview_2mode_live_tk.py` | Proprietary `storydata_1001005.unity3d` fixture + live-Tk integration flakes (`TEST_DEBT.md` E.4 #4). |

---

### Component 4: CI Workflow & Governance Documentation

#### [MODIFY] [ci-headless.yml](file:///d:/Misora-Editor/.github/workflows/ci-headless.yml)

1. Add `workflow_dispatch` `inputs.test_tier` (`choice`: `auto`, `0`, `1`, `2`, `all`; default `auto`).
2. Enhance **Step B** (Tier 0 smoke guards) to also validate:
   - `misora_config.default.json` parses cleanly as a JSON object (`dict`).
   - `import assets; import assets.icon` succeeds headless without error.
3. Replace the hardcoded 50-module list in **Step D** with:
   ```yaml
      - name: Step D — risk-tiered headless unittest suites
        shell: bash
        env:
          PYTHONDONTWRITEBYTECODE: "1"
          TMPDIR: ${{ runner.temp }}/td04-temp
          TEMP: ${{ runner.temp }}/td04-temp
          TMP: ${{ runner.temp }}/td04-temp
          TEST_TIER: ${{ github.event_name == 'workflow_dispatch' && inputs.test_tier || 'auto' }}
          BASE_SHA: ${{ github.event_name == 'pull_request' && github.event.pull_request.base.sha || (github.event_name == 'push' && github.event.before || '') }}
        run: python -B -W error::SyntaxWarning -m tests.run_tier -v
   ```
   - Keep **Step A** (BOM-safe compile), **Step C** (N-4 symbol index parity), and **Step E** (post-run zero-bytecode guard) intact so `release.yml` continues gating cleanly on `Pure-Python Headless CI`.

#### [MODIFY] [AGENTS.md](file:///d:/Misora-Editor/AGENTS.md), [PROJECT_STATE.md](file:///d:/Misora-Editor/PROJECT_STATE.md), [TEST_DEBT.md](file:///d:/Misora-Editor/docs/project/TEST_DEBT.md)

- **`AGENTS.md`** *(stay strictly within the 6,144-byte hygiene limit)*: Add concise Tier 0/1/2/3 verification policy (`python -B -W error::SyntaxWarning -m tests.run_tier`), clarify that Tier 0 changes (config, icons/assets, docs, version bumps) skip unit tests, and prohibit adding Tkinter widget tests or brittle AST-policing tests.
- **`PROJECT_STATE.md`** *(stay strictly within the 15,360-byte hygiene limit)*: Update latest verification snapshot to reflect the new 37-suite tiered headless gate.
- **`docs/project/TEST_DEBT.md`**: Reconcile retired live-Tk / fixture-gated debt entries whose obsolete test files were pruned, keeping `MANUAL_QA.md` as the canonical owner for native Windows DPI, ATLAS, MeCab, and live game-client QA.

---

## Verification Plan

### Automated Tests

*(Run locally with `-B -W error::SyntaxWarning` so zero `.pyc` files are written.)*

1. **Tier classification & smoke check (Tier 0):**
   ```powershell
   python -B -W error::SyntaxWarning -c "from tests.run_tier import classify_path; assert classify_path('misora_config.default.json') == 0; assert classify_path('assets/misora.ico') == 0; assert classify_path('docs/release.md') == 0; assert classify_path('__init__.py') == 0; assert classify_path('requirements.txt') == 1; assert classify_path('core/story_ast.py') == 1; assert classify_path('core/story_workflow.py') == 2; print('CLASSIFY PASS')"
   python -B -W error::SyntaxWarning -m tests.run_tier --tier 0 -v
   ```
2. **Tier 1 (Core Safety) execution:**
   ```powershell
   python -B -W error::SyntaxWarning -m tests.run_tier --tier 1 -v
   ```
3. **Tier 2 (Full Headless Contracts) & `--tier all` parity check:**
   ```powershell
   python -B -W error::SyntaxWarning -m tests.run_tier --tier 2 -v
   python -B -W error::SyntaxWarning -m tests.run_tier --tier all -v
   ```
4. **CI Step A / B / C / E local parity checks:**
   - BOM-safe compile across all tracked `.py` files.
   - `PROJECT_STATE.md <= 15,360` bytes, `AGENTS.md <= 6,144` bytes, `misora_config.default.json` valid JSON, `import assets; import assets.icon`, `0` new `.pyc` files.
   - `python -B -W error::SyntaxWarning tools/generate_symbol_index.py --check` *(note: since `tests/` is outside `INDEXED_PATHSPECS`, N-4 stays clean unless source files are also modified)*.

### Manual Verification

1. Trigger `.github/workflows/ci-headless.yml` via `workflow_dispatch` with `test_tier=0`, `1`, and `2` on GitHub Actions (Ubuntu + Windows) after PR creation, confirming Tier 0 skips unit tests and completes in seconds while Tier 2 passes cleanly.
2. Confirm a real PR touching only `docs/` or `assets/misora.ico` or `misora_config.default.json` auto-detects `Tier 0` in CI and does not block on 600+ unit tests.
