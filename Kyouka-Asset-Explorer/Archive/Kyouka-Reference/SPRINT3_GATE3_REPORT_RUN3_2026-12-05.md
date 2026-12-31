# Sprint 3 — Issue #100 Gate 3 Full SQL Reconciliation Report (Run 3)

**Date:** 2026-12-05  
**Executor:** Antigravity  
**Lead Developer:** Gemini Neon  
**Mode:** Strictly read-only on Kyouka repositories (no tracked files modified in `D:\Kyouka-Asset-Explorer-Beta` or `D:\Kyouka-Reference`; only `D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py` patched for `_candidates()`; CDB Phase C remains **NOT AUTHORIZED**)

---

## 1. `_candidates()` Patch & Synthetic Self-Test Pass (`20/20`)

### Patch Applied
- **File edited:** `D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py` (lines 535–566 in `_candidates()`).
- **Change:** Replaced all 15 occurrences of `s |= <dict>.get(<key>, ())` with `s.update(<dict>.get(<key>, ()))`.
- **Constraint check:** No comparison logic, loss rules, or max-flow (`_Dinic`) behavior were modified.

### Unit Test Verification
- **Command:**
  ```powershell
  Set-Location "D:\kyouka_sprint3_gate3"
  python -m unittest -v test_gate3_sql_reconcile
  ```
- **Result:** **20/20 PASSED** (`Ran 20 tests in 0.478s`, `OK`, `0` failures, `0` errors, exit code `0`).
- **Passing tests:**
  - `test_atomic_reports_and_label` ... ok
  - `test_blob_text_loss_decode_and_hex` ... ok
  - `test_case1_exact_match_with_duplicates` ... ok
  - `test_case1_multiset_sensitivity_AAB_vs_ABB` ... ok
  - `test_case2_null_vs_empty_string_is_lossy_not_exact` ... ok
  - `test_case2_reverse_empty_string_vs_null` ... ok
  - `test_case3_integral_real_vs_integer_is_lossy_not_exact` ... ok
  - `test_case3_non_integral_real_vs_integer_is_genuine` ... ok
  - `test_case4_non_numeric_text_vs_number_is_genuine` ... ok
  - `test_case4_numeric_text_00123_and_42` ... ok
  - `test_case4_numeric_text_fraction_vs_real` ... ok
  - `test_case5_missing_row_is_genuine` ... ok
  - `test_case5_null_vs_zero_is_genuine` ... ok
  - `test_case5_value_difference_is_genuine_with_bounded_samples` ... ok
  - `test_case6_unescaped_quote_parse_error_does_not_abort_run` ... ok
  - `test_inventory_internal_named_and_sqlite_only` ... ok
  - `test_lossy_multiplicity_prefers_exact_pairs` ... ok
  - `test_nontransitive_loss_chain_null_empty_blob` ... ok
  - `test_readonly_uri_and_sha_and_quick_check` ... ok
  - `test_schema_mismatch_is_genuine` ... ok

---

## 2. Pinned `esterTion/redive_master_db_diff` Checkout & `.sql` Count

- **Directory:** `D:\kyouka_sprint3_gate3\redive_master_db_diff`
- **Verified `git rev-parse HEAD`:** `3253b6b85f1cbccc61602fba174b51f1c05b7c3f` (detached `FETCH_HEAD`, commit subject `10071800`)
- **`.sql` file inventory (top-level & recursive count identical):**
  - **Total `.sql` files:** `2,030`
  - **Hashed `v1_*.sql` files:** `2,024`
  - **Named `.sql` files:** `6` (`visual_customize.sql`, `voice_group.sql`, `voice_group_chara.sql`, `vote_data.sql`, `vote_info.sql`, `vote_unit.sql`)

---

## 3. Full Gate 3 Reconciliation Summary (`gate3_summary.md`)

### Execution Telemetry
- **Command:**
  ```powershell
  cd D:\kyouka_sprint3_gate3
  python gate3_sql_reconcile.py --sqlite D:\kyouka_sprint2_tmp\cdb_gate2\master_0003_decoded.sqlite --export-dir D:\kyouka_sprint3_gate3\redive_master_db_diff --out-dir D:\kyouka_sprint3_gate3\reports
  ```
- **Generated (UTC):** `2026-12-04T23:41:34+00:00`
- **Runtime duration:** `111.508s`
- **CLI exit code:** `1` (expected per `gate3_sql_reconcile.py` `main()`: returns `1` when `GENUINE_DATA_OR_PLATFORM_DIFF + SQL_PARSE_ERROR > 0`)
- **Output files:**
  - `D:\kyouka_sprint3_gate3\reports\gate3_summary.md`
  - `D:\kyouka_sprint3_gate3\reports\gate3_report.json` (`8,182,836` bytes)
- **Export commit verification:** expected `3253b6b85f1cbccc61602fba174b51f1c05b7c3f` / actual `3253b6b85f1cbccc61602fba174b51f1c05b7c3f` (`match: True`)

### Inventory
| Item | Count |
|---|---:|
| SQLite tables (non-internal) | 2024 |
| Export `.sql` files (`v1_<64hex>` / named) | 2030 (2024 / 6) |
| `matched_tables` | 2024 |
| `sqlite_only_tables` | 0 |
| `export_only_sql_files` | 6 |

- **Internal SQLite tables (logged, excluded):** `sqlite_stat1`
- **`sqlite_only_tables`:** `(none)`
- **`export_only_sql_files` (all 6 named files):** `visual_customize.sql`, `voice_group.sql`, `voice_group_chara.sql`, `vote_data.sql`, `vote_info.sql`, `vote_unit.sql`

### Classification (All 4 Buckets)
| Bucket | Tables |
|---|---:|
| `EXACT_TYPE_AND_MULTISET_MATCH` | 122 |
| `LOSSY_EXPORTER_COMPATIBLE_ONLY` | 6 |
| `GENUINE_DATA_OR_PLATFORM_DIFF` | 1896 |
| `SQL_PARSE_ERROR` | 0 |

### Exporter Loss Totals (Cell-Level Applications)
| Loss category | Count |
|---|---:|
| `null_empty_string` | 0 |
| `integral_real_integer` | 330 |
| `numeric_text_numeric` | 23 |
| `blob_text` | 0 |

### Non-Exact Tables & Key Diagnostic Notes (`1,902` non-exact tables)

1. **`LOSSY_EXPORTER_COMPATIBLE_ONLY` (`6` tables, `353` total loss cells):**
   | Table | SQLite rows | Export rows | Loss cells | Breakdown |
   |---|---:|---:|---:|---|
   | `v1_2c2df9329cac36acae92376126d9f8b160fd4461a30ef97d29ae98ce603a397e` | 5 | 5 | 1 | `numeric_text_numeric: 1` |
   | `v1_2dc2b7e95226211c3bdd225b97dbfaebdf4720b4d9c11f975de57058b8635367` | 13 | 13 | 11 | `numeric_text_numeric: 11` |
   | `v1_5a3013d134f0429a5dd1c749e1b92e90d57c7647809d6974fd941df7b8930929` | 64 | 64 | 64 | `integral_real_integer: 64` |
   | `v1_a7981f77a08f7698197b56ea976803351601a1f7084110dd11d784f6bfc5bf3b` | 1 | 1 | 1 | `integral_real_integer: 1` |
   | `v1_d714ac93694a7e927e16737bc0b3b9ef412325b5c0f540aa4f8e23a8dda678be` | 13 | 13 | 11 | `numeric_text_numeric: 11` |
   | `v1_de09ec7a224c85e69b3530b3ad7b83b1371597337033627eadaba2f152cee710` | 272 | 272 | 265 | `integral_real_integer: 265` |

2. **`GENUINE_DATA_OR_PLATFORM_DIFF` (`1,896` tables — all `reason: schema_mismatch`):**
   - **All `1,896 / 1,896` tables** in this bucket failed early at the positional column-list check (`compare_table` lines 813–836) with `reason: schema_mismatch` and `first_mismatch_index: 0` (the top 50 in `gate3_summary.md`, starting with `v1_0018cafa...` through `v1_06f88cbf...`, all report `schema_mismatch` and `0` loss cells because row comparison never ran).
   - **Observed root cause in `gate3_report.json`:** Across **all `1,896 / 1,896`** `schema_mismatch` tables:
     - `len(sqlite_columns) == len(export_columns)` (`1896 / 1896`),
     - `set(c.casefold() for c in sqlite_columns) == set(c.casefold() for c in export_columns)` (`1896 / 1896`, `different_column_set = 0`),
     - `sqlite_row_count == export_row_count` (`1896 / 1896`).
   - Thus, every `schema_mismatch` in Run 3 is a **column-ordering permutation** between Windows decoded `0003.cdb` SQLite `PRAGMA table_info` column order and `redive_master_db_diff` `CREATE TABLE` / `INSERT` column order (positional `a != b` comparison did not align columns by name before multiset comparison).

3. **`SQL_PARSE_ERROR` (`0` tables):** No SQL parser failures across all `2,030` `.sql` files.

---

## 4. Integrity & Repository Cleanliness Verification

- **`D:\kyouka_sprint2_tmp\cdb_gate2\master_0003_decoded.sqlite`:**
  - Pre-run SHA-256: `E953AFDB6397498226D1AACC4B8F8E22E09FCA8F5661CA3BE0250E901C2A2C8D`
  - Post-run SHA-256: `E953AFDB6397498226D1AACC4B8F8E22E09FCA8F5661CA3BE0250E901C2A2C8D` (unchanged)
  - `PRAGMA quick_check`: `ok`
- **`D:\Kyouka-Asset-Explorer-Beta`:**
  - Branch/HEAD: `feat/source-map-story-movie-handlers-1.0.90...origin/feat/source-map-story-movie-handlers-1.0.90` at `34ce3524f17521c56c3b8a6ada4fdc2bf9628038`
  - Status: clean (`nothing to commit, working tree clean`).
- **`D:\Kyouka-Reference`:**
  - Branch/HEAD: `main...origin/main` at `ceb660cb6ad6fea183a8176bcbf4f081a3a7d8f7`
  - Status: no tracked files modified; contains only existing untracked files plus this report (`SPRINT3_GATE3_REPORT_RUN3_2026-12-05.md`).
