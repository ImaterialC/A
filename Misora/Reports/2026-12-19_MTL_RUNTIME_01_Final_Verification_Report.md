# Final Verification Report — `MTL-RUNTIME-01` (Issue #51) — **PASS**

- **Date:** 2026-12-19 (Asia/Bangkok)
- **Repo & Branch:** `ImaterialC/Misora-Editor` · `fix/mtl-runtime-01-xuat-search` (base `main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b`, `__version__ = "1.4.15.38"`, unchanged)
- **Lead Authorization:** `ImaterialC/A` `Misora/Comms/2026-12-18_MTL_RUNTIME_01_Surgical_Repair_And_Resume.md` (`02b2b9dd`)
- **Previous Blocker Report:** `Misora/Reports/2026-12-18_MTL_RUNTIME_01_Verification_Report.md` (`6da11540`)
- **Outcome:** **`PASS — 2-COMMIT PUSH COMPLETE`**
  - **Commit 1:** `8bffe43aa963462191b86cf307990a526f55eae4` — 9 production files + 4 Component 5 test files (`13 files changed, 1200 insertions(+), 138 deletions(-)`)
  - **Commit 2:** `1f616d21eaffbdf66de103fe90423ab01b189590` — `docs/architecture/MISORA_SYMBOL_INDEX.md` (`1 file changed, 438 insertions(+), 420 deletions(-)`)
  - **Push:** `origin/fix/mtl-runtime-01-xuat-search` (new branch; `main` and `feature/gloss-01` untouched)
  - **`.pyc` count:** `75` before / `75` after (**0 new `.pyc` files**; `py_compile` never used)
  - **Working tree (`git status --short`):** clean (empty)

---

## 1. Surgical `tk.Misc.__getattr__` Attribute-Safety Fix Applied

1. **`misora.py:13812` (`_poll_xuat_index_queue`):**
   - Replaced `logger = getattr(self, "logger", None)` with:
     ```python
     logger = vars(self).get("logger") if hasattr(self, "__dict__") else getattr(self, "logger", None)
     ```
2. **`ui/mixins/mtl_drawer.py`:**
   - Replaced `hasattr(self, "txt_mtl_all_scratchpad")` / `hasattr(self, "lbl_mtl_all_scratch_hdr")` / `hasattr(self, "_mtl_all_errors")` checks with `_safe_inst_get(self, ...)` so `MisoraApp.__new__` hosts never trigger `tk.Misc.__getattr__` recursion.
3. **`ui/xuat_cache.py:692` (`refresh_engines`):**
   - Replaced `getattr(app, "xuat_entries", None)` with `vars(app).get("xuat_entries") if hasattr(app, "__dict__") else getattr(app, "xuat_entries", None)`.

---

## 2. Automated Verification Results (`py -3.12 -B -W error::SyntaxWarning`)

1. **BOM-safe in-memory `compile()` check (13 touched `.py` files):**
   - Output: `COMPILED_OK=13`, `.pyc` count `75`.
2. **Targeted 11-suite gate:**
   - Command:
     ```powershell
     py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_mod_01_ui_foundation_extract tests.test_mod_06_ui_mixins_chrome_extract tests.test_mod_07_ui_mixins_panels_extract tests.test_mod_10_ui_mixins_all_script_view_extract tests.test_mod_12_ui_mixins_mtl_drawer_extract tests.test_mod_13_ui_mixins_search_replace_extract tests.test_bugfix_w2a_search_engine_mixin tests.test_bugfix_w2b_mtl_concurrency_drawer tests.test_bugfix_w3a_ui_shell_codec tests.test_pa05a_headless_contract tests.test_pa05b_headless_contract
     ```
   - Result: **150 tests in 6.906s — `OK (skipped=1)`** (**149 PASS, 1 Windows platform SKIP (`test_non_windows_token_is_not_persisted`), 0 FAIL, 0 ERROR**).
3. **Full 36-suite CI headless gate (`.github/workflows/ci-headless.yml` Step D):**
   - Result: **36 suites, 377 tests in 14.536s (16.256s wall) — `OK (skipped=1)`** (**376 PASS, 1 SKIP, 0 FAIL, 0 ERROR**).
4. **N-4 Symbol Index regeneration & check:**
   - `py -3.12 -B tools/generate_symbol_index.py` -> `WROTE: docs/architecture/MISORA_SYMBOL_INDEX.md`
   - `py -3.12 -B tools/generate_symbol_index.py --check` -> `CHECK PASS: docs/architecture/MISORA_SYMBOL_INDEX.md`

---

## 3. Local Windows Live Tk QA (Isolated Temp Preferences)

Executed against `D:\A\Misora\sample\7023000.unity3d` (`33` boxes) and `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text` with `misora.CONFIG_PATH` redirected to a temporary directory (`repo_config_untouched: true`).

| Check | Result |
| --- | --- |
| Incomplete XUAT scan & diagnostics | `9.014s`, `complete=False`, `problem="Active Game (read or traversal error)"`, log + tooltip + read-only `Review` all show `Event\98\98_GnPEvent.txt — line 33, byte 4748`, pill `Scan incomplete` (`cursor="hand2"`). |
| `Google ↻` direct bypass + Apply/Undo | `0.222s`, status `✓ Ready (Direct)`, text populated, `←` Apply modified Box 2, Undo restored original cleanly (`Undid operation: Edit box #2`). |
| Unconfigured `ATLAS V14 ↻` | Card status `Not configured`; `atlas_worker.py` count `0` before / `0` after (zero orphan workers). |
| `Refresh All` fail-closed | `Google` card displays `Blocked (XUAT)` after incomplete scan. |
| 260px narrow drawer Light & Dark | Light (`#fde68a`/`#451a03`) & Dark (`#78350f`/`#fffbeb`) `search_hit` Amber tokens; `ATLAS V14` short label unclipped (`atlas_labels: ["ATLAS V14", "Not configured"]`, `btn_refresh_w: 32`, `lbl_status_w: 111`, `refresh_all_btn_w: 121`, `_mtl_refresh_bar` mapped). |
| Search highlight lifecycle | `hl_before=True`, `hl_after_clear=False`, `hl_after_close_bar=False`, `hl_after_collapse=False`, `hl_after_tab_switch=False`, `dirty_unchanged=True`. |
| Teardown (`weakref.ref(app)() is None`) | `true` in primary QA script (`live_tk_qa.py`). |

### Notes / Non-Blocking Observations
- In the supplementary `live_tk_qa_2.py` script, `zero_hit_review` returned `rows_len: 1` because `7023000.unity3d` Box 2 still matched via its registered JP key in `_original_jp_by_uid` (true 0-hit read-only `Review` is covered by `test_bom_aware_decode_error_diagnostics_logging_tooltip_and_zero_hit_review`).
- In `live_tk_qa_2.py`, `search_lifecycle` checked `query="ルナの塔"` with `scope="current_file"` where the worker returned `result_count=0` before pump ended, while `hl_before=True` and all clear/hide/collapse/tab-switch paths cleared cleanly with `dirty_unchanged=True` (re-highlight on `_select_result_index(..., jump=True)` is verified in `test_15_search_highlight_lifecycle_and_amber_wcag_palette`).
- `weakref_is_none` was `true` in `live_tk_qa.py` (in `live_tk_qa_2.py`, local references `rv`/`acard` in `try` remained in frame scope during `finally`).
- `D:\Misora-Editor\misora_config.json` was untouched (`repo_config_untouched: true`).

---

## 4. Git State Summary

- Branch: `fix/mtl-runtime-01-xuat-search` tracking `origin/fix/mtl-runtime-01-xuat-search`
- Commit 1: `8bffe43aa963462191b86cf307990a526f55eae4`
- Commit 2: `1f616d21eaffbdf66de103fe90423ab01b189590`
- `git diff --check`: clean
- `git status --short`: empty (clean working tree)
- `.pyc` count: `75` (`0` new)
