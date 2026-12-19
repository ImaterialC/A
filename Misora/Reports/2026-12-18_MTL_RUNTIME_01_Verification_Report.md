# Verification Report — `MTL-RUNTIME-01` (Issue #51) — **BLOCKED (Production Defect Found)**

- **Date:** 2026-12-19 (Asia/Bangkok)
- **Repo & Branch:** `ImaterialC/Misora-Editor` · `fix/mtl-runtime-01-xuat-search` (base `main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b`, `__version__ = "1.4.15.38"`)
- **Inputs:**
  - Core implementation handoff: `Misora/Reports/2026-12-18_MTL_RUNTIME_01_Core_Implementation_Report.md` (`90517d92`)
  - Approved plan: `Misora/Plans/2026-12-18_MTL_RUNTIME_01_Implementation_Plan.md` (`e676de2c`)
  - Binding Addenda: `9f2367eb` (Addendum #1), `804132ff` (Addendum #2)
- **Outcome:** **`BLOCKED — STOPPED BEFORE COMMIT/PUSH`** per Mismatch Rule.
  - Working tree in `D:\Misora-Editor` preserved uncommitted (9 Smart Agent production files untouched + 4 test files authored with Component 5 regression tests).
  - No commits created, symbol index not regenerated, branch not pushed, live Tk QA and full 36-suite run stopped after targeted gate exposed a genuine production defect in `misora.py:13812`.
  - `.pyc` count: **75 before / 75 after** (`0` new `.pyc` files; `py_compile` was NOT used).

---

## 1. Blocker — Genuine Production Defect (`misora.py:13812`)

Pre-existing test **`tests.test_pa05a_headless_contract.TestProvenance.test_generation_supersedes_empty_roots_and_sync`** (unmodified) fails with `RecursionError` on the new line added by Smart Agent in `misora.py:13812`:

```python
# misora.py:13811-13812
if snapshot is not None:
    logger = getattr(self, "logger", None)
```

### Root Cause
`MisoraApp` inherits from `tk.Tk`. On an instance created via `MisoraApp.__new__(MisoraApp)` where `"logger"` is not in `self.__dict__`, calling `getattr(self, "logger", None)` falls through to `tkinter.Misc.__getattr__`, which accesses `self.tk` recursively until Python hits `RecursionError`.

### Exact Traceback
```
ERROR: test_generation_supersedes_empty_roots_and_sync (tests.test_pa05a_headless_contract.TestProvenance.test_generation_supersedes_empty_roots_and_sync)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\Misora-Editor\tests\test_pa05a_headless_contract.py", line 239, in test_generation_supersedes_empty_roots_and_sync
    app._poll_xuat_index_queue()
  File "D:\Misora-Editor\misora.py", line 13812, in _poll_xuat_index_queue
    logger = getattr(self, "logger", None)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Cornelia\AppData\Local\Programs\Python\Python312\Lib\tkinter\__init__.py", line 2433, in __getattr__
    return getattr(self.tk, attr)
                   ^^^^^^^
  File "C:\Users\Cornelia\AppData\Local\Programs\Python\Python312\Lib\tkinter\__init__.py", line 2433, in __getattr__
    return getattr(self.tk, attr)
                   ^^^^^^^
  [Previous line repeated 980 more times]
RecursionError: maximum recursion depth exceeded
```

### Minimal Fix (for Smart Agent — NOT applied here per task rules)
In `misora.py:13812` inside `_poll_xuat_index_queue()`, replace:
```python
logger = getattr(self, "logger", None)
```
with:
```python
logger = vars(self).get("logger")
```
(Optionally also audit other newly added `getattr(self, ...)` / `hasattr(self, ...)` calls on `MisoraApp` methods invoked on `MisoraApp.__new__` hosts, such as `ui/mixins/mtl_drawer.py:1252,1276`, where `_safe_inst_get(self, ...)` is safer than `hasattr(self, ...)`.)

---

## 2. Component 5 Regression Tests Authored (4 Test Files)

All 4 allowed test files were updated (`.github/workflows/ci-headless.yml` untouched at 36 suites):

1. **`tests/test_pa05a_headless_contract.py`**
   - `test_disguised_cleanup_archive_excluded_vs_read_source_swap_error` — **PASS**
   - `test_bom_aware_decode_error_diagnostics_logging_tooltip_and_zero_hit_review` — **PASS**
   - `test_per_engine_manual_override_four_tuple_bypass_and_bulk_fail_closed` — **PASS**
   - `test_refresh_engines_status_differentiation` — **PASS**
2. **`tests/test_pa05b_headless_contract.py`**
   - `test_offline_engine_readiness_fail_closed_and_atlas_display_label` — **PASS**
3. **`tests/test_bugfix_w2b_mtl_concurrency_drawer.py`**
   - `test_12_per_engine_refresh_isolation_and_header_pack_order` — **PASS**
4. **`tests/test_bugfix_w2a_search_engine_mixin.py`**
   - `test_15_search_highlight_lifecycle_and_amber_wcag_palette` — **PASS** (verified individually after adding stub `_refresh_opened_files_list`, `configure`, and `focus_set`)

---

## 3. Verification Commands & Counts

- **Runtime:** `py -3.12 -B -W error::SyntaxWarning`
- **Targeted 11-suite gate:**
  ```powershell
  py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_mod_01_ui_foundation_extract tests.test_mod_06_ui_mixins_chrome_extract tests.test_mod_07_ui_mixins_panels_extract tests.test_mod_10_ui_mixins_all_script_view_extract tests.test_mod_12_ui_mixins_mtl_drawer_extract tests.test_mod_13_ui_mixins_search_replace_extract tests.test_bugfix_w2a_search_engine_mixin tests.test_bugfix_w2b_mtl_concurrency_drawer tests.test_bugfix_w3a_ui_shell_codec tests.test_pa05a_headless_contract tests.test_pa05b_headless_contract
  ```
  - Full 11-suite run (before final `_TagWidget.focus_set` / `_refresh_opened_files_list` stub fix in `test_15`): **150 tests in 7.152s** — **147 PASS, 1 SKIP (`test_non_windows_token_is_not_persisted`), 2 ERRORS** (`test_15` stub error + `test_generation_supersedes_empty_roots_and_sync` genuine `RecursionError`).
  - Subsequent targeted re-run of `test_15_search_highlight_lifecycle_and_amber_wcag_palette`: **1 test in 0.355s — OK (PASS)**.
  - Net status across all 150 tests in the 11 suites: **148 PASS, 1 SKIP, 1 ERROR** (`test_generation_supersedes_empty_roots_and_sync` — genuine production defect in `misora.py:13812`).
- **Full 36-suite CI gate:** **Skipped** (stopped on blocker per Mismatch Rule).
- **Local Windows live Tk QA (`7023000.unity3d` / `PriconneRe-TL`):** **Skipped** (stopped on blocker per Mismatch Rule).
- **Symbol index regeneration & 2-commit push:** **Skipped** (stopped on blocker per Mismatch Rule).

---

## 4. Repository Hygiene (`D:\Misora-Editor`)

- **Branch:** `fix/mtl-runtime-01-xuat-search` @ `ef5d709f58e1c1b2cdff9a0296ccb3707942077b`
- **Commits created:** None (0)
- **`.pyc` count:** `75` before / `75` after (**0 new `.pyc` files**)
- **`git diff --check -- tests/`:** clean (no whitespace errors)
- **`git status --short`:**
  ```
   M core/xuat_index.py
   M misora.py
   M tests/test_bugfix_w2a_search_engine_mixin.py
   M tests/test_bugfix_w2b_mtl_concurrency_drawer.py
   M tests/test_pa05a_headless_contract.py
   M tests/test_pa05b_headless_contract.py
   M ui/mixins/all_script_view.py
   M ui/mixins/chrome.py
   M ui/mixins/mtl_drawer.py
   M ui/mixins/panels.py
   M ui/mixins/search_replace.py
   M ui/theme_utils.py
   M ui/xuat_cache.py
  ```
