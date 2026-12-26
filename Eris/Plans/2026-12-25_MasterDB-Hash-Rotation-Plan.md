# Implementation Plan — Track A: Rotation-Resilient MasterDB De-Obfuscation & `master_tables.json` Overlay

- **Revision:** **Rev 2 (Lead-Audited Baseline)** (2026-12-26 — Builds on empirical Rev 1 `76940844`, resolving 5 structural/architectural blind spots found during Lead audit and framing open trade-offs for Senior AI critique & refinement before implementation)
- **Target Repository / Baseline:** `ImaterialC/Eris` (`main` @ `98eeddefe2bc4de9022504d8267b488aedfb2a1a`)
- **Prior Draft:** Rev 1 @ `ImaterialC/A` `76940844836c1f603ee8b9fe385a31cde32a104c`
- **Triggering Run:** Pack CI `51815039567` (`hashed=0, plain=0, total_sqlite_tables=2025`)
- **Prior Report:** [`2026-12-25_Smoke327-Green-and-MasterDB-Hash-Finding.md`](https://github.com/ImaterialC/A/blob/2faadf6e88eea78774bb8943a78d414158fb39ab/Eris/Reports/2026-12-25_Smoke327-Green-and-MasterDB-Hash-Finding.md)

---

## 1. Goal & Scope

Make Project Eris's MasterDB localization pipeline (`compiler/` + `translations/master_tables.json` + `runtime/` SQL parser) **resilient to Cygames' ~30–45 day `v1_<sha256>` table/column hash rotations** and **2-generation rolling overlap windows** without requiring manual `dump.cs` / `global-metadata.dat` extraction or NDK recompilation on every rotation:

1. **Rotation-Resilient Compiler De-Obfuscation (`compiler/`):** Recover logical table names, exact logical column indices (including `unit_data` col `2` kana exclusion and non-PK `col0`/`col1` tables), and **all active generation hashes** (`Gen N` + `Gen N+1`) from live obfuscated `Expugn/priconne-database` `master_jp.db`.
2. **Multi-Generation `translations/master_tables.json` Overlay & Strict Validation:** Emit every active rotated table hash outside `liberis.so`'s 1,000-table baseline into `translations/master_tables.json` and validate it in `eris-compile validate-pack` + `contract_fixture.py` 3-way CI parity.
3. **Host-Testable Runtime SQL Parser Hardening (`runtime/`):** Move SQL table-name extraction into `eris_core` (`text_utils.{h,cpp}` -> consumed by `db_hook.cpp`) so `liberis.so` survives prefix rotations (`v1_`/`v2_`/`t_`) and logs bounded warnings for unmapped obfuscated hashes, while remaining 100% testable in host ASan/UBSan CTest.

---

## 2. Verified Root-Cause Findings (Empirical Baseline from Rev 1)

Directly verified against `Expugn/priconne-database` (`efdb77b0`, `bf142690`, `6203db99`, `7e7640cb`) and `ImaterialC/Eris@98eeddef`:

1. **2-Generation Rolling Hash Rotation (~30–45 Days):**
   - `2026-11-05` (`efdb77b0`) & `2026-11-13` (`bf142690`, `2,023` tables): `Gen N-1` (`v1_72eed142…`) + `Gen N` (`v1_bbc4b012…`) — `master_queries.json` matched `1,000 / 1,000`.
   - `2026-11-16` (`6203db99`, `1,012` tables, `55.8 MB`): `Gen N` only (`Gen N-1` retired) — `master_queries.json` dropped to `0 / 1,000`.
   - `2026-12-24` (`7e7640cb`, `105.5 MB`, `2,025` tables = `1,012 × 2` `v1_*` + `sqlite_stat1`): `Gen N` (`v1_bbc4b012…`, `12.9.x` incl. `327`) + `Gen N+1` (`v1_1e83e7e5…`, `v12.10.0`) — `master_queries.json` matches `0 / 1,000`.
2. **Physical Column Order Is Randomly Permuted Per Generation:**
   - Example (`unit_data`, row `105801`): runtime `MasterDataManager` `SELECT` projects `(unit_id, unit_name, kana, comment)` to logical indices `(0, 1, 2, 20)`, whereas physical SQLite columns sit at `(6, 18, 17, 21)` in `Gen N` and `(6, 8, 19, 12)` in `Gen N+1`. De-obfuscation **must** recover exact logical column indices (never `SELECT *`).
3. **Single-Hash Bottleneck in `compiler/eris_compiler/builders/master.py`:**
   - Currently emits `translations/master_tables.json` solely from `queries[tbl_name]["hash"]` (at most 1 hash per logical table), preventing simultaneous `Gen N` + `Gen N+1` coverage during 2-generation overlap windows.
4. **Runtime Impact (`runtime/src/il2cpp/master_tables.inl` & `db_hook.cpp`):**
   - `master_tables.inl` embeds the retired `Gen N-1` hashes, so `12.9.7` (`327`) and `12.10.0` (`328`) match `0` MasterDB tables without `translations/master_tables.json`.
   - Verified in `runtime/src/android/entry.cpp`: `TranslationStore::WaitForLoad()` completes before `hooks::db::Install()`, so even the already-built `smoke-327` `liberis.so` immediately restores MasterDB translation once `translations/master_tables.json` emits active `v1_*` hashes.

### Prototype Benchmark Summary (Rev 1 Against Live `7e7640cb`)
- **Strategy Chosen:** Twin-grouped anchor-fingerprint de-obfuscation + multi-generation `master_tables.json` (pure Python stdlib `sqlite3`, zero external dependencies beyond `master_jp.db`).
- **Observed Results (2 rotations later, `0` hash overlap with `Gen N+1`):**
  - Table recall: `376 / 376` (`100.0%`) JP-bearing logical tables (`752` twin hashes covering both `Gen N` & `Gen N+1`).
  - Independent `Gen N` precision: `372 / 372` (`100.0%`, `0` misclassifications).
  - Exact logical column recovery (incl. all 8 non-PK `col0`/`col1` tables): `376 / 376` (`100.0%`).
  - Runtime: `~1.30s` on `105.5 MB` DB; live yield vs `ImaterialC/PriconneRe-TL`: `337` tables / `122,416` translated cells.
  - Known gap: `~10` new logical tables (`20` live `v1_*` tables) added post-Nov 2026 remain unmatched until refreshed via `refresh-master-anchors` or `--extra-master-queries` (explicitly reported in `build-report.json`).

---

## 3. Lead Audit Findings & Architectural Refinements (Rev 1 -> Rev 2)

Auditing Rev 1 directly against `runtime/CMakeLists.txt`, `runtime/src/hooks/db_hook.cpp`, `compiler/eris_compiler/validator.py`, and `compiler/eris_compiler/contract_fixture.py` surfaced **five structural gaps** that Rev 2 addresses:

| # | Area | Gap in Rev 1 (`76940844`) | Rev 2 Refinement / Direction |
| :--- | :--- | :--- | :--- |
| **1** | **Host CTest Linking Trap (`runtime/CMakeLists.txt`)** | Rev 1 placed `ExtractTableNameFromSql()` in `runtime/src/hooks/db_hook.cpp` while proposing to unit-test it in host `runtime/tests/test_translation_store.cpp`. However, `db_hook.cpp` is compiled **only** inside `if(ANDROID)` (not in `eris_core`), so host CTest cannot link it. | Place `ExtractTableNameFromSql()` in **`eris_core`** (`runtime/src/core/text_utils.{h,cpp}`), call it from `db_hook.cpp`, and test it directly in `runtime/tests/test_utf_and_text.cpp` (or `test_translation_store.cpp`) with ASan/UBSan. |
| **2** | **Copyright / Repo Cleanliness of `compiler/data/master_anchors.json`** | Rev 1 planned committing `~370 KB` of raw Japanese Cygames game text strings into `compiler/data/master_anchors.json` inside `ImaterialC/Eris` (which is designed to be releasable publicly). | **Prefer hashed fingerprints (e.g., 16-hex truncated SHA-256 of exact UTF-8 cell text)** instead of storing raw Cygames game text in Git! Since both IDF voting and PK B-tree probes use exact string equality, hashed fingerprints should preserve 100% accuracy while eliminating raw copyrighted game text from the repository and shrinking the catalog size. *(Invite Senior AI to verify whether any step actually needs raw text.)* |
| **3** | **Divergent Twin Columns Across Major Client Bumps** | During a major client bump (`12.9.x` -> `12.10.0`), `Gen N+1` can add a new column or row relative to `Gen N` inside the same 2-gen DB. If `group_twin_tables()` requires strict identical `ncols`/full-table hash to group twins, `Gen N` and `Gen N+1` split into separate groups and strict 1-to-1 greedy assignment would silently drop one generation's hash! | Design twin-grouping / post-match propagation to handle **both** exact twins AND schema-evolved sibling generations (e.g., allowing up to 2 matched candidate tables per logical table when they represent distinct generations with high anchor agreement and no conflict with another logical table). |
| **4** | **`validator.py` & 3-Way Contract Coverage for `master_tables.json`** | `compiler/eris_compiler/validator.py` does not validate `master_tables.json`, and `contract_fixture.py` only constructs a baseline-hash `unit_data` table (`delta_master_tables == 0`), so `master_tables.json` is never exercised by `validate-pack` or 3-way Pack/Patcher/C++ CI! | Add `master_tables.json` validation in `validator.py` (JSON object, non-empty identifier keys, valid `table_name` + bool `is_composite_pk`), and add a rotated synthetic table fixture to `contract_fixture.py` / `test_translation_store.cpp` so 3-way CI proves `master_tables.json` end-to-end. |
| **5** | **SQL `FROM` Parser Edge Cases & Same-PR Ship Decision** | `ExtractTableNameFromSql()` must avoid matching column names containing `from` (e.g., `valid_from`) and handle backticks/quotes/brackets/mixed-case/newlines cleanly. Also resolves Rev 1 §5 Open Decision #1. | **Ship `text_utils` + `db_hook.cpp` hardening in the same PR** (small ~35-line additive change automatically gated by `Runtime CI`, while `master_tables.json` stays 100% backward-compatible with already-built `smoke-327` `liberis.so`). |

---

## 4. Proposed Component Plan

### 4.1 Compiler (`compiler/`)
- `[NEW] compiler/data/master_anchors.json`: Compact schema + hashed-anchor fingerprint catalog for all 376 JP-bearing tables (`phys_ncols`, `pk_arity`, `pk_logical`, `jp_cols`, per-JP-column `(pk_vals, text_sha256_16)` anchors, `key_anchors` for the 8 non-PK `col0`/`col1` tables, and compact corroboration hashes). `compiler/data/master_queries.json` remains intact as the `1,000`-hash runtime baseline reference.
- `[NEW] compiler/eris_compiler/master_deobfuscator.py`:
  - `is_obfuscated_table_name()` matching `^[A-Za-z][A-Za-z0-9]*_[0-9a-f]{64}$` (`v1_`, `v2_`, `t_`).
  - `group_twin_tables()` + schema-evolved sibling handling (prevents twin-stealing on 1-gen DBs AND preserves both `Gen N` and `Gen N+1` even if `Gen N+1` appends a column/row).
  - `match_obfuscated_tables()` (streaming TEXT hash scan for IDF-weighted votes, schema filtering, PK B-tree probes, majority-vote logical column index recovery, strict conflict-free assignment).
  - `generate_master_anchors()` backing `eris-compile refresh-master-anchors`.
- `[MODIFY] compiler/eris_compiler/extractors.py`: `MasterExtractionResult` + 3-tier resolution (Tier 1 exact hash -> Tier 2 anchor-fingerprint de-obfuscation -> Tier 3 plaintext fallback with warning).
- `[MODIFY] compiler/eris_compiler/builders/master.py`: Accept `resolved_hashes` (multi-gen dict) and emit all active hashes not in `baseline_hashes` into `translations/master_tables.json` (sorted keys for deterministic ZIP SHA-256).
- `[MODIFY] compiler/eris_compiler/{packager,config,cli,validator,contract_fixture}.py`: Wire `--extra-master-anchors`, `refresh-master-anchors`, `build-report.json` `master_extraction` metrics, `master_tables.json` validation in `validator.py`, and rotated-table coverage in `contract_fixture.py`.

### 4.2 Runtime Companion Hardening (`runtime/`)
- `[MODIFY] runtime/src/core/text_utils.{h,cpp}`: Add pure-C++ `ExtractTableNameFromSql(std::string_view sql)` scanning the SQL identifier after word-bounded `FROM` (supporting unquoted, `` ` ``, `"`, and `[...]`, case-insensitive `FROM`, arbitrary whitespace/newlines).
- `[MODIFY] runtime/src/hooks/db_hook.cpp`: Replace `sqlStr.find("v1_")` + fixed length `67` with `text::ExtractTableNameFromSql(sqlStr)`, plus bounded warning logging (first 8 unique unmapped obfuscated hashes) to surface future rotation drift in `eris.log`.

### 4.3 Docs & Lean Verification
- `[MODIFY] docs/specs/translation-pack-format.md`: Document multi-generation rolling hashes in `master_tables.json`.
- `[MODIFY] compiler/tests/test_master_db_extractor.py`, `runtime/tests/test_utf_and_text.cpp`, `runtime/tests/test_translation_store.cpp`: Lean targeted unit tests covering 1-gen, 2-gen exact twins, 2-gen column-evolved twins, permuted columns, `unit_data` col `2` exclusion, non-PK `col0`/`col1` tables, `v2_`/`t_` prefixes, anchor generator round-trip, `master_tables.json` validation, and `ExtractTableNameFromSql()` edge cases.

---

## 5. Open Points Inviting Senior AI Critique & Pushback

Before finalizing Rev 3 and starting implementation, please critically evaluate and push back where you see a cleaner or safer design:

1. **Hashed vs Raw Anchors (`compiler/data/master_anchors.json`):** Confirm whether truncated SHA-256 (`16` hex chars) preserves `376 / 376` recall and `372 / 372` precision on live `7e7640cb` with zero accuracy loss (or flag any edge case where raw text is genuinely needed, e.g., normalization or substring matching).
2. **Schema-Evolved Sibling Generations (`Gen N` vs `Gen N+1`):** Check live `7e7640cb` to see whether any of the `1,012` twin pairs actually differ in column count or row count between `Gen N` and `Gen N+1`, and design the cleanest twin/multi-gen assignment rule that neither steals a different logical table nor drops an evolved `Gen N+1` sibling.
3. **`contract_fixture.py` & `three-way-pack-contract` Compatibility:** Confirm whether adding a rotated table hash to `contract_fixture.py` cleanly verifies `master_tables.json` across Pack CI and Patcher CI (`three-way-pack-contract`) without breaking existing `test_translation_store.cpp` expectations.
4. **Refresh Workflow ergonomics:** Confirm whether `refresh-master-anchors` needs any extra inputs to also capture the `~10` post-Nov-2026 JP-bearing tables later (once `dump.cs` / `extra-master-queries` is available), without complicating Track A's lean scope.
