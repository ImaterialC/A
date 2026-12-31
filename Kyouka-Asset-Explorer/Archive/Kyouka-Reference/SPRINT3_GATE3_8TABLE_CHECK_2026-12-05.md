# Sprint 3 — Issue #100 Gate 3 8-Table Float-Precision Verification & Beta Sync

**Date:** 2026-12-05  
**Executor:** Antigravity  
**Lead Developer:** Gemini Neon  
**Mode:** Strictly read-only on data (`master_0003_decoded.sqlite` opened with `?mode=ro&immutable=1` + `PRAGMA query_only = ON`; no tracked files modified in `D:\Kyouka-Reference`; CDB Phase C remains **NOT AUTHORIZED**).

---

## Verdict

**`ALL_8_TABLES_FLOAT_PRECISION_ONLY`**

All `262` unmatched rows (`262` differing non-lossy cells) across all `8` `GENUINE_DATA_OR_PLATFORM_DIFF` (`value_mismatch`) tables from Run 4 (`D:\kyouka_sprint3_gate3\reports_run4\gate3_report.json`) differ exclusively by IEEE-754 `REAL` vs PHP 14-significant-digit float serialization (`float(f"{val:.14g}") == export_val`), with `0` non-float cell differences and `max_abs_diff = 5.018208e-14` (`max_rel_diff = 4.778786e-14`).

Combined with the `2,016` tables already reconciled in Run 4 (`1,616` `EXACT_TYPE_AND_MULTISET_MATCH` + `400` `LOSSY_EXPORTER_COMPATIBLE_ONLY`), **all `2,024 / 2,024` (100%)** matched tables between Windows-decoded `0003.cdb` SQLite and the iOS-derived `redive_master_db_diff` SQL exports are logically reconciled up to exporter loss and PHP 14-sig-fig float formatting.

---

## 1. Exhaustive 8-Table Float-Precision Check

Each table was loaded directly from `D:\kyouka_sprint2_tmp\cdb_gate2\master_0003_decoded.sqlite` and `D:\kyouka_sprint3_gate3\redive_master_db_diff\`, column-aligned to SQLite column order (matching Run 4), stripped of exact and lossy-compatible rows via Run 4's Dinic max-flow residual, and unambiguously paired by primary key (`0` ambiguous keys).

| Table | Total Rows | Unmatched Rows | Float-Only Cell Diffs | Non-Float Cell Diffs | Max Abs Diff | PHP 14-sig-fig Match? |
|---|---:|---:|---:|---:|---:|---|
| `v1_505a4a3fb9d5fecd0ef8456c31700cb7e9c814867f4878df68da9a72260480a1` | 300 | 5 | 5 | 0 | `9.992007e-15` | Yes (`5/5`, `100%`) |
| `v1_557aaa0e754428962b5b6428a63c0c52c6af8bd89f30cc461dedaa6128913496` | 151 | 87 | 87 | 0 | `5.018208e-14` | Yes (`87/87`, `100%`) |
| `v1_7487ccd7fb87713a3a628b73f3564f014f08614dcd33a103c276f45abdbb2ed5` | 300 | 5 | 5 | 0 | `9.992007e-15` | Yes (`5/5`, `100%`) |
| `v1_a29b0ce450b28d4ac31b44ad816210ef3611ccda8ba8e910db4f7e4af50c4555` | 151 | 87 | 87 | 0 | `5.018208e-14` | Yes (`87/87`, `100%`) |
| `v1_a325d015c14c5ff4bdd6f847f5edeed43f1d49b2c8c84462c1970fe07c28da59` | 427 | 5 | 5 | 0 | `3.996803e-14` | Yes (`5/5`, `100%`) |
| `v1_acad1c6d02bf11aaf1f9965296bb12dbe45d972248b72e343e5729be3bff258e` | 54 | 34 | 34 | 0 | `4.996004e-14` | Yes (`34/34`, `100%`) |
| `v1_e4160e99d4a82db9b8490fb16416630bf74582feb99e5e2fb7e7f7e537e95079` | 54 | 34 | 34 | 0 | `4.996004e-14` | Yes (`34/34`, `100%`) |
| `v1_f73e81f96d7509c06e1645874ed8c3ef0256e9c18f60db2d87656ffc1939fdae` | 427 | 5 | 5 | 0 | `3.996803e-14` | Yes (`5/5`, `100%`) |

- **Storage class pairs across all `262` differing cells:** `('REAL', 'REAL')` only.
- **Max relative difference across all 8 tables:** `4.778786e-14` (`v1_acad1c6d...` / `v1_e4160e99...`).
- **Worst-case examples (SQLite `REAL` vs export `REAL` vs `f"{val:.14g}"`):**
  - `v1_505a4a3f...` / `v1_7487ccd7...` (key `1011613546`): `1.83600000000001` vs `1.836` (`'1.836'`)
  - `v1_557aaa0e...` / `v1_a29b0ce4...` (key `1170012`): `2.10194805194805` vs `2.1019480519481` (`'2.1019480519481'`)
  - `v1_a325d015...` / `v1_f73e81f9...` (key `1140005`): `3.60714285714286` vs `3.6071428571429` (`'3.6071428571429'`)
  - `v1_acad1c6d...` / `v1_e4160e99...` (key `1010013`): `1.04545454545455` vs `1.0454545454546` (`'1.0454545454546'`)
- **Temporary verification script:** created and executed in `D:\kyouka_sprint3_gate3\_tmp_check_8tables.py`, then deleted cleanly.

---

## 2. Integrity & Local Beta Sync Confirmation

- **`D:\kyouka_sprint2_tmp\cdb_gate2\master_0003_decoded.sqlite` SHA-256:**
  - Pre-check: `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d`
  - Post-check: `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d` (**unchanged**)
- **`D:\Kyouka-Asset-Explorer-Beta`:**
  - Switched cleanly to `main` and fast-forwarded via `git pull origin main`.
  - `git rev-parse HEAD`: `f50f46387db6501afbb4da62b8e4e5aeed92a02e` (`1.0.90`).
  - `git status -sb`: `## main...origin/main` (clean working tree).
  - Deleted already-merged local branch `feat/source-map-story-movie-handlers-1.0.90` (`git branch -d`, was `34ce352`).
- **`D:\Kyouka-Reference`:**
  - No tracked files modified; only this new untracked report `SPRINT3_GATE3_8TABLE_CHECK_2026-12-05.md` added.
