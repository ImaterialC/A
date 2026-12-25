# Implementation Plan — Rotation-Resilient MasterDB De-Obfuscation & `master_tables.json` Overlay

- **Date:** 2026-12-25
- **Target Repo:** `ImaterialC/Eris` (`main` @ `98eeddefe2bc4de9022504d8267b488aedfb2a1a`)
- **Triggering Run:** Pack CI `51815039567` (`hashed=0, plain=0, total_sqlite_tables=2025`)
- **Prior Report:** [`2026-12-25_Smoke327-Green-and-MasterDB-Hash-Finding.md`](https://github.com/ImaterialC/A/blob/2faadf6e88eea78774bb8943a78d414158fb39ab/Eris/Reports/2026-12-25_Smoke327-Green-and-MasterDB-Hash-Finding.md)

---

## 1. Root-Cause Findings (Verified Empirically)

Direct inspection of `Expugn/priconne-database` commits (`efdb77b0`, `bf142690`, `6203db99`, `7e7640cb`) and `esterTion/redive_master_db_diff` confirms four coupled causes:

1. **2-Generation Rolling Hash Rotation (~30–45 Days):**
   - `2026-11-05` (`efdb77b0`) & `2026-11-13` (`bf142690`, `2,023` tables): `Gen N-1` (`v1_72eed142…`) + `Gen N` (`v1_bbc4b012…`) — `compiler/data/master_queries.json` matched **`1,000 / 1,000`**.
   - `2026-11-16` (`6203db99`, `1,012` tables, `55.8 MB`): `Gen N` only (`Gen N-1` retired) — `master_queries.json` dropped to **`0 / 1,000`**.
   - `2026-12-24` (`7e7640cb`, `105.5 MB`, `2,025` tables = `1,012 × 2` `v1_*` + `sqlite_stat1`): `Gen N` (`v1_bbc4b012…`, `12.9.x` incl. `327`) + `Gen N+1` (`v1_1e83e7e5…`, `v12.10.0`) — `master_queries.json` matches **`0 / 1,000`**.
2. **Physical Column Order Is Randomly Permuted Per Generation:**
   - Example (`unit_data`, row `105801`): runtime `MasterDataManager` `SELECT` projects `(unit_id, unit_name, kana, comment)` to logical indices `(0, 1, 2, 20)`, whereas physical SQLite columns sit at `(6, 18, 17, 21)` in `Gen N` and `(6, 8, 19, 12)` in `Gen N+1`. Any de-obfuscator **must** recover exact logical column indices (not `SELECT *`) so `master.json` indices and `unit_data` col `2` (`kana`) exclusion stay accurate.
3. **Single-Hash Bottleneck in `compiler/eris_compiler/builders/master.py`:**
   - Currently emits `translations/master_tables.json` from `queries[tbl_name]["hash"]` (max 1 hash per logical table), so it cannot emit both `Gen N` and `Gen N+1` hashes during 2-generation overlap windows.
4. **Runtime Impact (`runtime/src/il2cpp/master_tables.inl` & `db_hook.cpp`):**
   - `master_tables.inl` embeds the same retired `Gen N-1` hashes, so stock `12.9.7` (`327`) and `12.10.0` (`328`) match `0` tables without `translations/master_tables.json`.
   - Verified in `runtime/src/android/entry.cpp:89-93`: `TranslationStore::WaitForLoad()` finishes before `hooks::db::Install()`, so existing `smoke-327` `liberis.so` immediately works on both `12.9.7` and `12.10.0` once Pack CI emits multi-generation `master_tables.json`.

---

## 2. Alternatives Evaluated & Critique

| Approach | Verdict | Evidence / Critique |
| :--- | :--- | :--- |
| **A. Periodically refresh `master_queries.json` & `master_tables.inl` from APK `dump.cs`** | Rejected as primary | Breaks every ~30–45 days; stock JP APK encrypts metadata inside `assets/1b40/data1.dat` (no plaintext `global-metadata.dat`), forcing manual Senbei/PC extraction per cycle. |
| **B. Switch upstream DB to `wthee.xyz/db/redive_jp.db.br` or `esterTion`** | Rejected | Verified live: `esterTion` is still `v1_*` obfuscated (`2,030` `.sql` files). `wthee.xyz` only has `80` tables (missing ~296 JP-bearing tables), keeps **shuffled physical column order** (`unit_data`: `unit_id=6, unit_name=8, kana=19`), and lacks `v1_*` hashes for `master_tables.json`. |
| **C. Parse `global-metadata.dat` in Pack CI (`pcr-masterdb-dehash` pattern)** | Offline maintainer helper only | Unavailable in Pack CI (JP APK metadata is encrypted in `assets/1b40/data1.dat`; proprietary APKs are not in Pack CI). |
| **D. Twin-Grouped Anchor-Fingerprint De-Obfuscation + Multi-Gen `master_tables.json`** | **Recommended** | Pure Python stdlib `sqlite3`, zero external dependencies beyond `Expugn` `master_jp.db`, compact `~370 KB` packaged `compiler/data/master_anchors.json`, survives multi-rotation jumps, works on both 1-gen and 2-gen DBs, and emits all active `v1_*` hashes into `master_tables.json`. |

### Prototype Benchmark Against Live `master_jp.db` (`7e7640cb`)

Anchors derived from `bf142690` (`master_queries.json`) tested against live `7e7640cb` (2 rotations later, `0` hash overlap with `Gen N+1`):
- **Table recall:** **`376 / 376` (`100.0%`)** JP-bearing logical tables, **`{2: 376}`** (`752` twin hashes covering both `Gen N` & `Gen N+1`).
- **Independent Gen N ground-truth precision:** **`372 / 372` (`100.0%`, `0` wrong)**.
- **Exact logical column recovery (incl. all 8 non-PK `col0`/`col1` tables):** **`376 / 376` (`100.0%`)**.
- **Speed & size:** **`1.30s`** on `105.5 MB` DB (faster with twin pre-grouping); `~370 KB` compact JSON.
- **Live yield vs `ImaterialC/PriconneRe-TL`:** **`337` tables / `122,416` translated cells**.
- **Known limitation:** `20` live JP-bearing `v1_*` tables (`~10` logical tables added post-Nov 2026 / absent from the original `1,000`-table `master_queries.json`, e.g., `unique_equipment_data2`) remain unmatched until refreshed via `refresh-master-anchors` or `--extra-master-queries`; tracked explicitly in `build-report.json`.

---

## 3. Proposed Changes

### 3.1 Compiler (`compiler/`)
1. **`compiler/data/master_anchors.json` [NEW]:** Compact (~370 KB) schema + anchor fingerprint catalog for all 376 JP-bearing tables (including `phys_ncols`, `pk_arity`, `pk_logical`, `jp_cols`, per-JP-column anchor `(pk_vals, jp_str)` probes, `key_anchors` for the 8 non-PK `col0`/`col1` tables, and compact corroboration `sample_rows`). Keep `compiler/data/master_queries.json` intact so `baseline_hashes` continues matching `runtime/src/il2cpp/master_tables.inl` (`1,000` baseline entries) verbatim.
2. **`compiler/eris_compiler/master_deobfuscator.py` [NEW]:**
   - `is_obfuscated_table_name()` matching `^[A-Za-z][A-Za-z0-9]*_[0-9a-f]{64}$` (`v1_`, `v2_`, `t_`).
   - `group_twin_tables()` pre-grouping exact-data twin tables via column-order-independent signatures — prevents twin-stealing on 1-gen DBs (`1,012` tables) and propagates a single 1-to-1 logical match to all active generations (`1..N`).
   - `match_obfuscated_tables()` running one streaming TEXT scan for IDF-weighted votes (`1 / sharing_tables`), schema filtering (`pk_arity`, `phys_ncols` growth tolerance `[-2, +12]`, `len(text_cols) >= len(jp_cols)`), SQLite PK B-tree probes, majority-vote logical column recovery (`col0`/`col1` + `jp_cols`), and strict 1-to-1 greedy assignment.
   - `generate_master_anchors()` deterministic generator backing `eris-compile refresh-master-anchors`.
3. **`compiler/eris_compiler/extractors.py` [MODIFY]:**
   - Add `MasterExtractionResult` (`dumped_master`, `resolved_hashes`, `hashed_matches`, `anchor_matches`, `plain_matches`, `total_sqlite_tables`, `unmatched_live_jp_tables`) and 3-tier resolution:
     - **Tier 1:** Exact hash match (`--extra-master-queries` / `master_queries.json`).
     - **Tier 2:** Twin-grouped anchor-fingerprint de-obfuscation (`master_anchors.json` + optional `--extra-master-anchors`), emitting logical column indices, excluding `unit_data` logical col `2`, and collecting all active twin hashes into `resolved_hashes`.
     - **Tier 3:** Plaintext fallback with warning (un-obfuscated DBs only).
4. **`compiler/eris_compiler/builders/master.py` [MODIFY]:**
   - Accept `resolved_hashes: Optional[dict[str, dict[str, Any]]]` and emit every active hash not in `baseline_hashes` into `translations/master_tables.json` (sorted keys for deterministic ZIP SHA-256).
5. **`compiler/eris_compiler/packager.py`, `config.py`, `cli.py` [MODIFY]:**
   - Wire `--extra-master-anchors`, propagate `resolved_hashes` to `build_master()`, add `master_extraction` metrics (`anchor_matches`, `resolved_table_hashes`, `unmatched_live_jp_tables`) to `build-report.json`, and add `eris-compile refresh-master-anchors`.

### 3.2 Runtime Companion Hardening (`runtime/` — Optional / Recommended)
- **`runtime/src/hooks/db_hook.cpp` [MODIFY]:**
  1. Replace hardcoded `sqlStr.find("v1_")` + length `67` in `RegisterQueryFromSql()` with a pure-C++ `ExtractTableNameFromSql()` scanning the identifier after `FROM` (survives `v2_`/`t_` prefix rotations and avoids literal false positives).
  2. Add bounded `Warn` logging for the first 8 unique unmapped obfuscated hashes so future rotation drift is immediately visible in `eris.log`.
- **Defer** dynamic IL2CPP `Master*.TABLE_NAME` reflection (`il2cpp_field_static_get_value` on `FIELD_ATTRIBUTE_LITERAL`) to Phase 4 hardware validation (untested on Unity `6000.0.75f1`; `master_tables.json` gives zero-crash-risk coverage today).

### 3.3 Docs & Tests
- **`docs/specs/translation-pack-format.md` [MODIFY]:** Document multi-generation rolling hashes in `master_tables.json`.
- **`compiler/tests/test_master_db_extractor.py` & `runtime/tests/test_translation_store.cpp` [MODIFY]:** Cover 1-gen & 2-gen rotated DBs with permuted + appended columns, `unit_data` col `2` exclusion, non-PK `col0`/`col1` tables, `v2_`/`t_` prefixes, anchor generator round-trip, and `ExtractTableNameFromSql()`.

---

## 4. Verification Plan

1. Branch from `ImaterialC/Eris` `main` (`98eeddefe2bc4de9022504d8267b488aedfb2a1a`).
2. Local/PR CI: `pytest compiler/tests -v`, `python3 -m eris_compiler.contract_fixture`, and CMake `test_translation_store` + `ctest`.
3. Live Pack CI (`workflow_dispatch`): verify against live `Expugn/priconne-database` `master_jp.db` (`2,025` tables) that `counts.master_tables > 300`, `counts.master_entries > 100,000`, `delta_master_tables >= 700`, `translations/master_tables.json` maps both `v1_bbc4b012…` and `v1_1e83e7e5…` to `unit_data`, and `eris-compile validate-pack --verify-font-objects` passes.

---

## 5. Open Decisions for Owner

1. Should the low-risk `runtime/src/hooks/db_hook.cpp` hardening (`FROM` parser + unmapped-hash logging) ship in the same PR as the `compiler/` change, or in a separate PR so `liberis.so` stays untouched for the `smoke-327` Pack CI rollout?
