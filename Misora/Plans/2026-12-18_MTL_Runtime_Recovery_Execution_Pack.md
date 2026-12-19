# MISORA EDITOR — MTL & SEARCH RUNTIME RECOVERY EXECUTION PACK (`MTL-RUNTIME-01`)

Date: 2026-12-18 (Asia/Bangkok)
Author: Misora Lead Project AI (under full owner repository authority)
Baselines:
- `ImaterialC/Misora-Editor` `main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b`
- `ImaterialC/Misora-Editor` `feature/gloss-01@cd6af1d1437bc516484fd7a1b48c6071513bb39e` (Draft PR #50 — keep isolated)

---

## 1. Execution Sequence (Quota-Optimal & Evidence-First)

1. **Step 1 — Bounded Local Read-Only Diagnostic Probe (Chores Agent, ~1 min, 0 Smart quota):**
   - Verify local workspace `D:\Misora-Editor` git branch/SHA and check whether a distinct local `global` branch exists.
   - Run a single read-only Python probe (`py -3.12 -B`) against:
     - Active `misora_config.json` (`mtl`, `xuat_cache_enabled`, `project_folder` / `xuat_search_roots` — redact any API keys/secrets!).
     - Real directory `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text` via `core.xuat_index.build_xuat_index(...)` to print exact `health`, `files_scanned`, `files_indexed` count, `excluded_paths`, and full `skipped_files` `(path, reason)` list.
     - Direct check on `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\Story\Tower of Luna\CheerUpHeroes.txt` (existence, readability, lstat/reparse, line 13 parse) and `D:\A\Misora\sample\7023000.unity3d` Box 1 (`box.clean_text`, `match_box` / `lookup_provenance`).
     - Independent `MTLEngine.test_connection()` / single-phrase probe with `use_xuat_cache=False` for **Google** and **ATLAS V14 (32-bit Bridge)** (using saved user config, no secret printing) to separate XUAT gating from any independent Google/ATLAS failure.
   - Write report to `ImaterialC/A/Misora/Reports/2026-12-18_MTL_Runtime_Local_Diagnostic.md`.

2. **Step 2 — Focused Implementation on Dedicated Branch off `main` (Smart Agent, after Step 1 root cause confirmed):**
   - Branch: `fix/mtl-runtime-01-xuat-search` off `main@ef5d709f`.
   - **Slice 1A (Functional MTL/XUAT Recovery):**
     - Fix verified root cause of `Active Game (read or traversal error)` from Step 1 without weakening path/reparse/handle security.
     - Distinguish `_UnsafePath` from `_parse_rows()` inside `_scan()` (`core/xuat_index.py`) so a disguised archive file records `ScanHealth.EXCLUDED` rather than poisoning the entire snapshot with `ScanHealth.ERROR` (verify against `tests/test_pa05a_headless_contract.py::TestProvenance::test_fence_and_no_reingestion`).
     - Log exact `skipped_files` (bounded summary + full list to debug log) in `misora.py:_poll_xuat_index_queue()` and expose actionable detail in XUAT tooltip / Review modal when incomplete.
     - Isolate per-engine Dialogue card Refresh (`Google`, `ATLAS`, `DeepL`, `Sugoi`, `Custom Offline HTTP`, `LLM`) from wiping unrelated cards (`invalidate_external`) and clarify Refresh All vs per-engine Refresh vs XUAT Refresh semantics across Dialogue and All Script while preserving `PA-05a` provenance invariants.
     - Address any independent Google or ATLAS runtime issue uncovered in Step 1 (if any).
   - **Slice 1B (MTL Narrow UX & Search Highlight Lifecycle):**
     - Display-only `"ATLAS V14"` card label in `ui/mixins/mtl_drawer.py` via module-level helper (preserve internal ID `"ATLAS V14 (32-bit Bridge)"`, preserve tooltips/settings, preserve **26-callable lock** on `MtlDrawerMixin`).
     - Pack right-side card buttons before left-side expanding labels and prevent top-level `Refresh All` clipping at narrow drawer widths.
     - Clear editor `search_hit` tags when Search bar closes (no text/dirty/Undo mutation), add independent `Clear Highlights` control preserving `active_search_results`, re-highlight on result selection, and apply WCAG >= 4.5 Amber Light/Dark highlight tokens (preserve **20-callable lock** on `SearchReplaceMixin`).
   - Stop after coding and provide an explicit **Remaining Tests** checklist.

3. **Step 3 — Verification & Branch Integration (Chores Agent + Hosted CI + Lead Audit):**
   - Regenerate & verify N-4 (`py -3.12 -B tools/generate_symbol_index.py --check`), zero `.pyc`, run targeted + full headless suites + live Tk verification on `7023000.unity3d`.
   - Push PR against `main`, verify Ubuntu + Windows hosted CI green, merge to `main`, then cleanly rebase/merge `main` into `feature/gloss-01` (preserving PR #50's clean GLOSS scope).

---

## 2. Hard Invariants (Must Not Break)

| Invariant | Verification Pin |
|---|---|
| `MtlDrawerMixin` callable count == 26 | `tests/test_mod_12_ui_mixins_mtl_drawer_extract.py` |
| `SearchReplaceMixin` callable count == 20 | `tests/test_mod_13_ui_mixins_search_replace_extract.py`, `tests/test_bugfix_w2a_search_engine_mixin.py` |
| `AllScriptViewMixin` == 55, `SideDrawerMixin` == 13 | `tests/test_mod_10_*`, `tests/test_mod_08_*` |
| `OptionsSettingsModal` == 5 categories | `tests/test_mecab_ruby_headless_contract.py` |
| Zero module-scope `import misora` in `ui/` & `core/` | All `test_mod_*`, `test_pa05b_*` |
| `DEC-19` `_clearable_xuat_sets()` & `resolve_xuat_text_roots()` | `tests/test_pa05a_headless_contract.py` |
| `DEC-25` supervised ATLAS worker & S1 consent | `tests/test_pa05b_headless_contract.py` |
| N-4 symbol index generated by tool only | `tools/generate_symbol_index.py --check` |
| Zero `.pyc` files & `__version__ == "1.4.15.38"` | `ci-headless.yml` Steps A–E |

---

## 3. Deferred / Separate Tracks (Do Not Mix Into `MTL-RUNTIME-01`)

- **`MECAB-02`:** Independent Wakati + optional Full Japanese Romaji Ruby (separate planning & implementation slice).
- **`PERF-01` (`T-12`):** Cold/warm scan profiling and bounded parallelism (separate slice after functional recovery).
- **`PR #50` (`GLOSS-01`):** Keep draft/hold until native Windows 125% Light/Dark QA + final review + merge integration.
