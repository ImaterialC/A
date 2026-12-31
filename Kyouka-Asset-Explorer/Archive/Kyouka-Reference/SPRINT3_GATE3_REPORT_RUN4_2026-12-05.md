# Sprint 3 — Issue #100 Gate 3 Column-Name-Aligned Reconciliation Report (Run 4)

**Date:** 2026-12-05  
**Executor:** Antigravity  
**Lead Developer:** Gemini Neon  
**Mode:** Strictly read-only on Kyouka repositories (no tracked files modified in `D:\Kyouka-Asset-Explorer-Beta` or `D:\Kyouka-Reference`; only `D:\kyouka_sprint3_gate3\gate3_sql_reconcile.py` and `D:\kyouka_sprint3_gate3\test_gate3_sql_reconcile.py` updated; CDB Phase C remains **NOT AUTHORIZED**)

---

## 1. Column-Order Alignment & Synthetic Unit Test Pass (`22/22`)

### Changes Applied (`D:\kyouka_sprint3_gate3\`)
- **`gate3_sql_reconcile.py`:**
  - Added `schema["column_order_permutation"]` (`False` by default) in `_entry_base()` and `compare_table()`.
  - In `compare_table()`, when `a != b`:
    - Pure column-order permutations (`len(a) == len(b) and len(set(a)) == len(a) and set(a) == set(b)`) set `schema["column_order_permutation"] = True`, remap `res.rows` to SQLite's column order (`b_idx = {col: idx for idx, col in enumerate(b)}`), and proceed directly into strict row-count, exact-multiset (`S == E`), and lossy Dinic max-flow (`_lossy_reconcile`) comparison.
    - Non-permutation schema mismatches retain `BUCKET_GENUINE` + `reason = "schema_mismatch"`.
  - Added `summary["column_order_permutation_tables"]` in `reconcile()` and rendered it explicitly under `## Classification` in `render_markdown()`.
- **`test_gate3_sql_reconcile.py`:**
  - Added `test_column_order_permutation_aligns_and_reconciles_exact_and_lossy` and `test_column_order_permutation_still_catches_genuine_value_diff`.

### Unit Test Verification
- **Command:**
  ```powershell
  Set-Location "D:\kyouka_sprint3_gate3"
  python -m unittest -v test_gate3_sql_reconcile
  ```
- **Result:** **22/22 PASSED** (`Ran 22 tests in 0.536s`, `OK`, `0` failures, `0` errors, exit code `0`).

---

## 2. Full Gate 3 Run 4 Summary (`reports_run4\gate3_summary.md`)

### Execution Telemetry
- **Command:**
  ```powershell
  cd D:\kyouka_sprint3_gate3
  python gate3_sql_reconcile.py --sqlite D:\kyouka_sprint2_tmp\cdb_gate2\master_0003_decoded.sqlite --export-dir D:\kyouka_sprint3_gate3\redive_master_db_diff --out-dir D:\kyouka_sprint3_gate3\reports_run4
  ```
- **Generated (UTC):** `2026-12-05T00:15:34+00:00`
- **Runtime duration:** `416.837s`
- **CLI exit code:** `1` (expected per `main()` when `GENUINE_DATA_OR_PLATFORM_DIFF > 0`)
- **Outputs:**
  - `D:\kyouka_sprint3_gate3\reports_run4\gate3_summary.md`
  - `D:\kyouka_sprint3_gate3\reports_run4\gate3_report.json`
- **Export commit verification:** `3253b6b85f1cbccc61602fba174b51f1c05b7c3f` (`match: True`)

### Inventory
| Item | Count |
|---|---:|
| SQLite tables (non-internal) | 2024 |
| Export `.sql` files (`v1_<64hex>` / named) | 2030 (2024 / 6) |
| Matched tables | 2024 |
| SQLite-only tables | 0 |
| Export-only SQL files | 6 |

- **Internal SQLite tables (excluded):** `sqlite_stat1`
- **Export-only SQL files:** `visual_customize.sql`, `voice_group.sql`, `voice_group_chara.sql`, `vote_data.sql`, `vote_info.sql`, `vote_unit.sql`

### Classification (All 4 Buckets)
| Bucket | Tables |
|---|---:|
| `EXACT_TYPE_AND_MULTISET_MATCH` | 1616 |
| `LOSSY_EXPORTER_COMPATIBLE_ONLY` | 400 |
| `GENUINE_DATA_OR_PLATFORM_DIFF` | 8 |
| `SQL_PARSE_ERROR` | 0 |

- **`column_order_permutation_tables`:** **`1,896`** (`1,494` in `EXACT_TYPE_AND_MULTISET_MATCH`, `394` in `LOSSY_EXPORTER_COMPATIBLE_ONLY`, `8` in `GENUINE_DATA_OR_PLATFORM_DIFF`, `0` in `SQL_PARSE_ERROR`).
- **2,016 / 2,024 (99.60%)** matched tables reconcile completely (`1,616` exact + `400` lossy-exporter-compatible) after column-name alignment.

### Exporter Loss Totals (Cell-Level Applications)
| Loss category | Count |
|---|---:|
| `null_empty_string` | 330 |
| `integral_real_integer` | 1326292 |
| `numeric_text_numeric` | 490494 |
| `blob_text` | 0 |

### Breakdown of `GENUINE_DATA_OR_PLATFORM_DIFF` (`8` Tables)
- **By `reason`:**
  - `value_mismatch`: **`8`**
  - `schema_mismatch`: **`0`**
  - `row_count_mismatch`: **`0`**
  - `row_width_mismatch`: **`0`**
- **All `8` tables (each has `sqlite_row_count == export_row_count` and `column_order_permutation == True`):**

| Table | Rows (SQLite / Export) | Loss cells (`int_real` / `num_text`) | Observed sample diff note |
|---|---:|---|---|
| `v1_505a4a3fb9d5fecd0ef8456c31700cb7e9c814867f4878df68da9a72260480a1` | 300 / 300 | 337 / 506 | `value_mismatch`; key `1011611515` has SQLite `REAL 0.588999999999999` vs export `0.589` |
| `v1_557aaa0e754428962b5b6428a63c0c52c6af8bd89f30cc461dedaa6128913496` | 151 / 151 | 115 / 32 | `value_mismatch`; sample unmatched SQLite rows contain 15-digit `REAL` values (`0.848051948051948`, `1.75844155844156`) |
| `v1_7487ccd7fb87713a3a628b73f3564f014f08614dcd33a103c276f45abdbb2ed5` | 300 / 300 | 337 / 506 | `value_mismatch`; sample unmatched SQLite rows contain 15-digit `REAL` values (`0.588999999999999`, `0.965999999999999`) |
| `v1_a29b0ce450b28d4ac31b44ad816210ef3611ccda8ba8e910db4f7e4af50c4555` | 151 / 151 | 115 / 32 | `value_mismatch`; sample unmatched SQLite rows contain 15-digit `REAL` values (`2.07792207792208`, `1.24675324675325`) |
| `v1_a325d015c14c5ff4bdd6f847f5edeed43f1d49b2c8c84462c1970fe07c28da59` | 427 / 427 | 271 / 694 | `value_mismatch`; sample unmatched SQLite rows contain 15-digit `REAL` values (`1.58333333333333`, `2.83333333333333`) |
| `v1_acad1c6d02bf11aaf1f9965296bb12dbe45d972248b72e343e5729be3bff258e` | 54 / 54 | 33 / 14 | `value_mismatch`; sample unmatched SQLite rows contain 15-digit `REAL` values (`0.818181818181818`, `0.634285714285714`) |
| `v1_e4160e99d4a82db9b8490fb16416630bf74582feb99e5e2fb7e7f7e537e95079` | 54 / 54 | 33 / 14 | `value_mismatch`; sample unmatched SQLite rows contain 15-digit `REAL` values (`0.818181818181818`, `0.634285714285714`) |
| `v1_f73e81f96d7509c06e1645874ed8c3ef0256e9c18f60db2d87656ffc1939fdae` | 427 / 427 | 271 / 694 | `value_mismatch`; sample unmatched SQLite rows contain 15-digit `REAL` values (`1.58333333333333`, `2.83333333333333`) |

---

## 3. Integrity & Repository Cleanliness Verification

- **`D:\kyouka_sprint2_tmp\cdb_gate2\master_0003_decoded.sqlite`:**
  - Pre-run SHA-256: `E953AFDB6397498226D1AACC4B8F8E22E09FCA8F5661CA3BE0250E901C2A2C8D`
  - Post-run SHA-256: `E953AFDB6397498226D1AACC4B8F8E22E09FCA8F5661CA3BE0250E901C2A2C8D` (unchanged)
  - `PRAGMA quick_check`: `ok`
- **`D:\Kyouka-Asset-Explorer-Beta`:**
  - Branch/HEAD: `feat/source-map-story-movie-handlers-1.0.90...origin/feat/source-map-story-movie-handlers-1.0.90` at `34ce3524f17521c56c3b8a6ada4fdc2bf9628038`
  - Status: clean (`nothing to commit, working tree clean`).
- **`D:\Kyouka-Reference`:**
  - Branch/HEAD: `main...origin/main` at `ceb660cb6ad6fea183a8176bcbf4f081a3a7d8f7`
  - Status: no tracked files modified; contains only existing untracked files plus `SPRINT3_GATE3_REPORT_RUN4_2026-12-05.md`.
