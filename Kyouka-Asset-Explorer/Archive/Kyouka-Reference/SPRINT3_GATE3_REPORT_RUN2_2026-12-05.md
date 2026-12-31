# Sprint 3 — Issue #100 Gate 3 Full SQL Reconciliation Report (Run 2)

**Date:** 2026-12-05  
**Executor:** Antigravity  
**Lead Developer:** Gemini Neon  
**Mode:** Strictly read-only analysis (no tracked files modified in `D:\Kyouka-Asset-Explorer-Beta` or `D:\Kyouka-Reference`; all staged Gate 3 scripts kept under `D:\kyouka_sprint3_gate3\`; CDB Phase C remains **NOT AUTHORIZED**)

---

## Status Summary

- **Step 1 (Stage Qwen's Gate 3 scripts):** **COMPLETED**
  - `D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py` copied from `D:\Kyouka-Reference\Qwen_python_20261205_ghlut65gp.py` (`45,874` bytes, `1,075` lines).
  - `D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py` extracted from the `## test_gate3_sql_reconcile.py` block in `D:\Kyouka-Reference\download.md` (`14,099` bytes, `278` lines).
- **Step 2 (Synthetic self-tests):** **FAILED — STOPPED AS INSTRUCTED** (`Ran 20 tests in 0.637s`, **7 ok, 0 failures, 13 errors**, exit code `1`).
- **Step 3 (`redive_master_db_diff` shallow fetch):** **SKIPPED** (stopped at Step 2 test failure gate before proceeding to Steps 3–4).
- **Step 4 (Full Gate 3 reconciliation):** **NOT RUN** (blocked by Step 2 failure; `master_0003_decoded.sqlite` was not opened by `gate3_sql_reconcile.py`).

---

## 1. Synthetic Self-Test Results (`test_gate3_sql_reconcile`)

**Command:**
```powershell
Set-Location "D:\kyouka_sprint3_gate3"
python --version
python -m unittest -v test_gate3_sql_reconcile
```

**Environment & Summary:**
- **Python:** `Python 3.12.10`
- **Total tests run:** `20` (`0.637s`)
- **Passed (`ok`):** `7`
  - `test_atomic_reports_and_label`
  - `test_case1_exact_match_with_duplicates`
  - `test_case5_missing_row_is_genuine`
  - `test_case6_unescaped_quote_parse_error_does_not_abort_run`
  - `test_inventory_internal_named_and_sqlite_only`
  - `test_readonly_uri_and_sha_and_quick_check`
  - `test_schema_mismatch_is_genuine`
- **Failures:** `0`
- **Errors:** `13`
  - `test_blob_text_loss_decode_and_hex` (line 554)
  - `test_case1_multiset_sensitivity_AAB_vs_ABB` (line 554)
  - `test_case2_null_vs_empty_string_is_lossy_not_exact` (line 554)
  - `test_case2_reverse_empty_string_vs_null` (line 554)
  - `test_case3_integral_real_vs_integer_is_lossy_not_exact` (line 554)
  - `test_case3_non_integral_real_vs_integer_is_genuine` (line 554)
  - `test_case4_non_numeric_text_vs_number_is_genuine` (line 554)
  - `test_case4_numeric_text_00123_and_42` (line 554)
  - `test_case4_numeric_text_fraction_vs_real` (line 554)
  - `test_case5_null_vs_zero_is_genuine` (line 554)
  - `test_case5_value_difference_is_genuine_with_bounded_samples` (line 554)
  - `test_lossy_multiplicity_prefers_exact_pairs` (line 539)
  - `test_nontransitive_loss_chain_null_empty_blob` (line 539)

### Root Cause Observed

In `D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py`, `_candidates()` initializes `s` as a `set` (`set(ex.get(cell, ()))`) and then applies `s |= dict.get(key, ())`. Whenever `key` is absent from the `defaultdict(set)`, `.get(...)` returns the empty tuple `()`, raising:

```text
TypeError: unsupported operand type(s) for |=: 'set' and 'tuple'
```

By inspection of `_candidates()` (lines 536–565), all 15 `s |= ...get(..., ())` statements share this pattern (`() ` fallback instead of `set()` or `s.update(...)`).

### Exact `unittest` Output & Tracebacks

```text
Python 3.12.10
test_atomic_reports_and_label (test_gate3_sql_reconcile.Gate3Tests.test_atomic_reports_and_label) ... ok
test_blob_text_loss_decode_and_hex (test_gate3_sql_reconcile.Gate3Tests.test_blob_text_loss_decode_and_hex) ... ERROR
test_case1_exact_match_with_duplicates (test_gate3_sql_reconcile.Gate3Tests.test_case1_exact_match_with_duplicates) ... ok
test_case1_multiset_sensitivity_AAB_vs_ABB (test_gate3_sql_reconcile.Gate3Tests.test_case1_multiset_sensitivity_AAB_vs_ABB) ... ERROR
test_case2_null_vs_empty_string_is_lossy_not_exact (test_gate3_sql_reconcile.Gate3Tests.test_case2_null_vs_empty_string_is_lossy_not_exact) ... ERROR
test_case2_reverse_empty_string_vs_null (test_gate3_sql_reconcile.Gate3Tests.test_case2_reverse_empty_string_vs_null) ... ERROR
test_case3_integral_real_vs_integer_is_lossy_not_exact (test_gate3_sql_reconcile.Gate3Tests.test_case3_integral_real_vs_integer_is_lossy_not_exact) ... ERROR
test_case3_non_integral_real_vs_integer_is_genuine (test_gate3_sql_reconcile.Gate3Tests.test_case3_non_integral_real_vs_integer_is_genuine) ... ERROR
test_case4_non_numeric_text_vs_number_is_genuine (test_gate3_sql_reconcile.Gate3Tests.test_case4_non_numeric_text_vs_number_is_genuine) ... ERROR
test_case4_numeric_text_00123_and_42 (test_gate3_sql_reconcile.Gate3Tests.test_case4_numeric_text_00123_and_42) ... ERROR
test_case4_numeric_text_fraction_vs_real (test_gate3_sql_reconcile.Gate3Tests.test_case4_numeric_text_fraction_vs_real) ... ERROR
test_case5_missing_row_is_genuine (test_gate3_sql_reconcile.Gate3Tests.test_case5_missing_row_is_genuine) ... ok
test_case5_null_vs_zero_is_genuine (test_gate3_sql_reconcile.Gate3Tests.test_case5_null_vs_zero_is_genuine) ... ERROR
test_case5_value_difference_is_genuine_with_bounded_samples (test_gate3_sql_reconcile.Gate3Tests.test_case5_value_difference_is_genuine_with_bounded_samples) ... ERROR
test_case6_unescaped_quote_parse_error_does_not_abort_run (test_gate3_sql_reconcile.Gate3Tests.test_case6_unescaped_quote_parse_error_does_not_abort_run) ... ok
test_inventory_internal_named_and_sqlite_only (test_gate3_sql_reconcile.Gate3Tests.test_inventory_internal_named_and_sqlite_only) ... ok
test_lossy_multiplicity_prefers_exact_pairs (test_gate3_sql_reconcile.Gate3Tests.test_lossy_multiplicity_prefers_exact_pairs) ... ERROR
test_nontransitive_loss_chain_null_empty_blob (test_gate3_sql_reconcile.Gate3Tests.test_nontransitive_loss_chain_null_empty_blob) ... ERROR
test_readonly_uri_and_sha_and_quick_check (test_gate3_sql_reconcile.Gate3Tests.test_readonly_uri_and_sha_and_quick_check) ... ok
test_schema_mismatch_is_genuine (test_gate3_sql_reconcile.Gate3Tests.test_schema_mismatch_is_genuine) ... ok

======================================================================
ERROR: test_blob_text_loss_decode_and_hex (test_gate3_sql_reconcile.Gate3Tests.test_blob_text_loss_decode_and_hex)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 189, in test_blob_text_loss_decode_and_hex
    e = self.table_entry(self.run_reconcile(db), "t")
                         ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 54, in run_reconcile
    return g3.reconcile(db, self.export_dir)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 934, in reconcile
    entries.append(compare_table(name, tables[name], infos[0]["res"], infos[0]))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 857, in compare_table
    ok, loss, samples, lossy_rows, matched = _lossy_reconcile(S, E)
                                             ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 659, in _lossy_reconcile
    for j in sorted(_candidates(r, idx)):
                    ^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 554, in _candidates
    if math.isfinite(f) and int(f) == v: s |= ex.get(("REAL", f), ())
                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: unsupported operand type(s) for |=: 'set' and 'tuple'

======================================================================
ERROR: test_case1_multiset_sensitivity_AAB_vs_ABB (test_gate3_sql_reconcile.Gate3Tests.test_case1_multiset_sensitivity_AAB_vs_ABB)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 75, in test_case1_multiset_sensitivity_AAB_vs_ABB
    rep = self.run_reconcile(db)
          ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 54, in run_reconcile
    return g3.reconcile(db, self.export_dir)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 934, in reconcile
    entries.append(compare_table(name, tables[name], infos[0]["res"], infos[0]))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 857, in compare_table
    ok, loss, samples, lossy_rows, matched = _lossy_reconcile(S, E)
                                             ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 659, in _lossy_reconcile
    for j in sorted(_candidates(r, idx)):
                    ^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 554, in _candidates
    if math.isfinite(f) and int(f) == v: s |= ex.get(("REAL", f), ())
                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: unsupported operand type(s) for |=: 'set' and 'tuple'

======================================================================
ERROR: test_case2_null_vs_empty_string_is_lossy_not_exact (test_gate3_sql_reconcile.Gate3Tests.test_case2_null_vs_empty_string_is_lossy_not_exact)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 86, in test_case2_null_vs_empty_string_is_lossy_not_exact
    e = self.table_entry(self.run_reconcile(db), "t")
                         ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 54, in run_reconcile
    return g3.reconcile(db, self.export_dir)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 934, in reconcile
    entries.append(compare_table(name, tables[name], infos[0]["res"], infos[0]))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 857, in compare_table
    ok, loss, samples, lossy_rows, matched = _lossy_reconcile(S, E)
                                             ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 659, in _lossy_reconcile
    for j in sorted(_candidates(r, idx)):
                    ^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 554, in _candidates
    if math.isfinite(f) and int(f) == v: s |= ex.get(("REAL", f), ())
                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: unsupported operand type(s) for |=: 'set' and 'tuple'

======================================================================
ERROR: test_case2_reverse_empty_string_vs_null (test_gate3_sql_reconcile.Gate3Tests.test_case2_reverse_empty_string_vs_null)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 94, in test_case2_reverse_empty_string_vs_null
    e = self.table_entry(self.run_reconcile(db), "t")
                         ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 54, in run_reconcile
    return g3.reconcile(db, self.export_dir)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 934, in reconcile
    entries.append(compare_table(name, tables[name], infos[0]["res"], infos[0]))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 857, in compare_table
    ok, loss, samples, lossy_rows, matched = _lossy_reconcile(S, E)
                                             ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 659, in _lossy_reconcile
    for j in sorted(_candidates(r, idx)):
                    ^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 554, in _candidates
    if math.isfinite(f) and int(f) == v: s |= ex.get(("REAL", f), ())
                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: unsupported operand type(s) for |=: 'set' and 'tuple'

======================================================================
ERROR: test_case3_integral_real_vs_integer_is_lossy_not_exact (test_gate3_sql_reconcile.Gate3Tests.test_case3_integral_real_vs_integer_is_lossy_not_exact)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 102, in test_case3_integral_real_vs_integer_is_lossy_not_exact
    e = self.table_entry(self.run_reconcile(db), "t")
                         ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 54, in run_reconcile
    return g3.reconcile(db, self.export_dir)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 934, in reconcile
    entries.append(compare_table(name, tables[name], infos[0]["res"], infos[0]))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 857, in compare_table
    ok, loss, samples, lossy_rows, matched = _lossy_reconcile(S, E)
                                             ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 659, in _lossy_reconcile
    for j in sorted(_candidates(r, idx)):
                    ^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 554, in _candidates
    if math.isfinite(f) and int(f) == v: s |= ex.get(("REAL", f), ())
                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: unsupported operand type(s) for |=: 'set' and 'tuple'

======================================================================
ERROR: test_case3_non_integral_real_vs_integer_is_genuine (test_gate3_sql_reconcile.Gate3Tests.test_case3_non_integral_real_vs_integer_is_genuine)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 110, in test_case3_non_integral_real_vs_integer_is_genuine
    e = self.table_entry(self.run_reconcile(db), "t")
                         ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 54, in run_reconcile
    return g3.reconcile(db, self.export_dir)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 934, in reconcile
    entries.append(compare_table(name, tables[name], infos[0]["res"], infos[0]))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 857, in compare_table
    ok, loss, samples, lossy_rows, matched = _lossy_reconcile(S, E)
                                             ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 659, in _lossy_reconcile
    for j in sorted(_candidates(r, idx)):
                    ^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 554, in _candidates
    if math.isfinite(f) and int(f) == v: s |= ex.get(("REAL", f), ())
                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: unsupported operand type(s) for |=: 'set' and 'tuple'

======================================================================
ERROR: test_case4_non_numeric_text_vs_number_is_genuine (test_gate3_sql_reconcile.Gate3Tests.test_case4_non_numeric_text_vs_number_is_genuine)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 132, in test_case4_non_numeric_text_vs_number_is_genuine
    e = self.table_entry(self.run_reconcile(db), "t")
                         ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 54, in run_reconcile
    return g3.reconcile(db, self.export_dir)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 934, in reconcile
    entries.append(compare_table(name, tables[name], infos[0]["res"], infos[0]))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 857, in compare_table
    ok, loss, samples, lossy_rows, matched = _lossy_reconcile(S, E)
                                             ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 659, in _lossy_reconcile
    for j in sorted(_candidates(r, idx)):
                    ^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 554, in _candidates
    if math.isfinite(f) and int(f) == v: s |= ex.get(("REAL", f), ())
                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: unsupported operand type(s) for |=: 'set' and 'tuple'

======================================================================
ERROR: test_case4_numeric_text_00123_and_42 (test_gate3_sql_reconcile.Gate3Tests.test_case4_numeric_text_00123_and_42)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 118, in test_case4_numeric_text_00123_and_42
    e = self.table_entry(self.run_reconcile(db), "t")
                         ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 54, in run_reconcile
    return g3.reconcile(db, self.export_dir)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 934, in reconcile
    entries.append(compare_table(name, tables[name], infos[0]["res"], infos[0]))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 857, in compare_table
    ok, loss, samples, lossy_rows, matched = _lossy_reconcile(S, E)
                                             ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 659, in _lossy_reconcile
    for j in sorted(_candidates(r, idx)):
                    ^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 554, in _candidates
    if math.isfinite(f) and int(f) == v: s |= ex.get(("REAL", f), ())
                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: unsupported operand type(s) for |=: 'set' and 'tuple'

======================================================================
ERROR: test_case4_numeric_text_fraction_vs_real (test_gate3_sql_reconcile.Gate3Tests.test_case4_numeric_text_fraction_vs_real)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 125, in test_case4_numeric_text_fraction_vs_real
    e = self.table_entry(self.run_reconcile(db), "t")
                         ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 54, in run_reconcile
    return g3.reconcile(db, self.export_dir)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 934, in reconcile
    entries.append(compare_table(name, tables[name], infos[0]["res"], infos[0]))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 857, in compare_table
    ok, loss, samples, lossy_rows, matched = _lossy_reconcile(S, E)
                                             ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 659, in _lossy_reconcile
    for j in sorted(_candidates(r, idx)):
                    ^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 554, in _candidates
    if math.isfinite(f) and int(f) == v: s |= ex.get(("REAL", f), ())
                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: unsupported operand type(s) for |=: 'set' and 'tuple'

======================================================================
ERROR: test_case5_null_vs_zero_is_genuine (test_gate3_sql_reconcile.Gate3Tests.test_case5_null_vs_zero_is_genuine)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 157, in test_case5_null_vs_zero_is_genuine
    e = self.table_entry(self.run_reconcile(db), "t")
                         ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 54, in run_reconcile
    return g3.reconcile(db, self.export_dir)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 934, in reconcile
    entries.append(compare_table(name, tables[name], infos[0]["res"], infos[0]))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 857, in compare_table
    ok, loss, samples, lossy_rows, matched = _lossy_reconcile(S, E)
                                             ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 659, in _lossy_reconcile
    for j in sorted(_candidates(r, idx)):
                    ^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 554, in _candidates
    if math.isfinite(f) and int(f) == v: s |= ex.get(("REAL", f), ())
                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: unsupported operand type(s) for |=: 'set' and 'tuple'

======================================================================
ERROR: test_case5_value_difference_is_genuine_with_bounded_samples (test_gate3_sql_reconcile.Gate3Tests.test_case5_value_difference_is_genuine_with_bounded_samples)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 149, in test_case5_value_difference_is_genuine_with_bounded_samples
    e = self.table_entry(self.run_reconcile(db), "t")
                         ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 54, in run_reconcile
    return g3.reconcile(db, self.export_dir)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 934, in reconcile
    entries.append(compare_table(name, tables[name], infos[0]["res"], infos[0]))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 857, in compare_table
    ok, loss, samples, lossy_rows, matched = _lossy_reconcile(S, E)
                                             ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 659, in _lossy_reconcile
    for j in sorted(_candidates(r, idx)):
                    ^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 554, in _candidates
    if math.isfinite(f) and int(f) == v: s |= ex.get(("REAL", f), ())
                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: unsupported operand type(s) for |=: 'set' and 'tuple'

======================================================================
ERROR: test_lossy_multiplicity_prefers_exact_pairs (test_gate3_sql_reconcile.Gate3Tests.test_lossy_multiplicity_prefers_exact_pairs)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 232, in test_lossy_multiplicity_prefers_exact_pairs
    e = self.table_entry(self.run_reconcile(db), "t")
                         ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 54, in run_reconcile
    return g3.reconcile(db, self.export_dir)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 934, in reconcile
    entries.append(compare_table(name, tables[name], infos[0]["res"], infos[0]))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 857, in compare_table
    ok, loss, samples, lossy_rows, matched = _lossy_reconcile(S, E)
                                             ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 659, in _lossy_reconcile
    for j in sorted(_candidates(r, idx)):
                    ^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 539, in _candidates
    s |= ex.get(("BLOB", v.encode("utf-8", "surrogateescape")), ())
TypeError: unsupported operand type(s) for |=: 'set' and 'tuple'

======================================================================
ERROR: test_nontransitive_loss_chain_null_empty_blob (test_gate3_sql_reconcile.Gate3Tests.test_nontransitive_loss_chain_null_empty_blob)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 241, in test_nontransitive_loss_chain_null_empty_blob
    e = self.table_entry(self.run_reconcile(db), "t")
                         ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py", line 54, in run_reconcile
    return g3.reconcile(db, self.export_dir)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 934, in reconcile
    entries.append(compare_table(name, tables[name], infos[0]["res"], infos[0]))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 857, in compare_table
    ok, loss, samples, lossy_rows, matched = _lossy_reconcile(S, E)
                                             ^^^^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 659, in _lossy_reconcile
    for j in sorted(_candidates(r, idx)):
                    ^^^^^^^^^^^^^^^^^^^
  File "D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py", line 539, in _candidates
    s |= ex.get(("BLOB", v.encode("utf-8", "surrogateescape")), ())
TypeError: unsupported operand type(s) for |=: 'set' and 'tuple'

----------------------------------------------------------------------
Ran 20 tests in 0.637s

FAILED (errors=13)
```

---

## 2. `redive_master_db_diff` Checkout & `.sql` Count

- **Not executed** — stopped at Step 2 as instructed (`If any test fails, STOP and report the exact traceback before running Step 4`).

---

## 3. Gate 3 Reconciliation Summary (`gate3_summary.md`)

- **Not executed** — blocked by Step 2 synthetic test failure (`13` errors in `gate3_sql_reconcile.py`).

---

## 4. Integrity & Repository Cleanliness Verification

- `D:\kyouka_sprint2_tmp\cdb_gate2\master_0003_decoded.sqlite` SHA-256 unchanged:
  `E953AFDB6397498226D1AACC4B8F8E22E09FCA8F5661CA3BE0250E901C2A2C8D`
- `D:\Kyouka-Asset-Explorer-Beta` (`feat/source-map-story-movie-handlers-1.0.90`, HEAD `34ce3524f17521c56c3b8a6ada4fdc2bf9628038`): clean (`nothing to commit, working tree clean`).
- `D:\Kyouka-Reference` (`main`, HEAD `ceb660cb6ad6fea183a8176bcbf4f081a3a7d8f7`, `Merge PR #9: Reorganize Kyouka Reference`): no tracked files modified; only existing untracked files plus this report `SPRINT3_GATE3_REPORT_RUN2_2026-12-05.md`.
