# M-GCV3-02A (RT-04) Native Windows Verification Completion Report (Final)

- **Date:** 2026-12-19 (UTC+7)
- **Result:** **PASS** — Both remaining unverified read-only native Windows checks (`A`: MasterDB batching/sanitization/rendering probe at caps `60` and `15`; `B`: 13 held downstream CLI commands) passed on the unchanged 8-file ledger.
- **Source Repo (read-only):** `D:\Leave-it-to-Mimi`
  - **Branch:** `feat/m-gcv3-02a-rt04-matcher-batching`
  - **HEAD:** `e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4`
- **Upstream Glossary Blob (read-only):** `C:\[Gacha]\PriconneRe-TL` commit `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json`
  - **SHA-256:** `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`
- **Native MasterDB (read-only):** `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`
  - **SHA-256 (before & after):** `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`
- **Python:** `3.12.10 (tags/v3.12.10:0cc8128, Apr  8 2025, 12:21:36) [MSC v.1943 64 bit (AMD64)]` (`PYTHONDONTWRITEBYTECODE=1`)
- **Total Probe Elapsed Time:** `17.705s`

## Reused Prior PASS Gates (Not Re-run)

Per task scope, pytest, Ruff, and `conformance_vectors.json` projections were **not** re-run; they remain PASS on this exact 8-file SHA-256 ledger in:
- `ImaterialC/A@9365bf5f`
- `ImaterialC/A@ff77733e`

## Unchanged 8-File SHA-256 Ledger (Precheck == Postcheck)

| Status | Path | SHA-256 |
|---|---|---|
| `M` | `config/default_config.json` | `6a5edb591f0ea7d60982cb444ccc7d4a268e5747a1d2eed25b3389395c877774` |
| `M` | `src/mimi/config.py` | `f996ccb1ffa43486950b877a01b9d4ac69436143d030d0bcc16983cc357aa149` |
| `??` | `src/mimi/extract/glossary_v3_matcher.py` | `f32ca34708cbecd862ac715ed7c97e0f4467612f8a9e892f8b5cbd54edcee539` |
| `M` | `src/mimi/extract/__init__.py` | `1d07cdbe38e46901eb00dc2406d418eecb88f9ef5c09086671719968db802017` |
| `??` | `src/mimi/workpack/v3_batching.py` | `f67319a9d4f0420750517a955d48bd759538b19359ab54f7a759d606efb4f66c` |
| `M` | `src/mimi/workpack/__init__.py` | `a21ca8e400f95cf8a36fc0438ab638b09fda318f87a1ad46d0e6b1fdf0436343` |
| `??` | `tests/test_glossary_v3_matcher.py` | `110952a96802f40d00e5cff2469c04e745e6af543fbbf91f19ef6a9316592481` |
| `??` | `tests/test_workpack_v3_batching.py` | `3f9c9b6ca8c1d1fecb6726aa9ba601235ead3c74b999c004c70eb557145b3f92` |

## (A) Disposable Native v3 Extract + RT-04 Batching / Sanitization / Rendering Probe

### 1. Disposable `extract`
- **Command:** `py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --glossary-path <tmp_dir>\glossary.json --derived-db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db --workspace-db <tmp_dir>\ws\mimi.db extract` (`MIMI_REPORTS_DIR=<tmp_dir>\reports`)
- **Exit code:** `0` (`8.823s`)
- **Snapshot ID:** `1`
- **`glossary_profile`:** `v3-safe-external-1`
- **`glossary_sha256`:** `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756` (exact match)
- **`naming_summary.reserved_from_llm_workpack_total`:** `1112` (exact match)
- **`naming_summary.exposure_class_counts`:** `NAME_FIELDS_ONLY_SHARED: 5`, `SHARED_EXPOSED: 363`, `UNIQUE: 14`, `UNRESOLVED: 65`
- **`naming_summary.shared_other_field_occurrences_total`:** `6469`

### 2. Pre-dedup Preparation (`prepare_v3_workpack_items`, `query_only = ON`)
- **Elapsed:** `5.112s`
- **Active entries queried:** `74,649`
- **Accounting identity:** `10,931` (`skipped_skill_action_regex`) + `1,112` (`skipped_reserved_name_entries`) + `62,606` (`linked_occurrence_ids`) = `74,649` (exact)
- **Deduplicated items:** `44,111`
- **Reservation parity:** `skipped_reserved_name_entries == len(reserved_in_db) == 1112`, `set(prepared.reserved_entry_ids) == reserved_in_db` (`True`), reserved IDs leaked into `linked_occurrences`: `0`
- **Shared-key non-name rows:** `6,469` active non-reserved literal rows across all `363` `SHARED_EXPOSED` `key_collapsed_sha` keys remained packed and unlinked to reserved IDs
- **Exceptions / `[[G_` sentinel hits / work-limit errors:** `0`
- **Abstentions (`context_gated` without authority):** `1,016` (> 0)
- **Stutter skips:** `4`
- **Runtime conflicts:** `0`
- **Context sanitization (`sanitize_v3_entry_context`):** checked all `44,111` representative rows; remaining `glossary_v3_name`, `voice_summary`, or `speaker_profile` keys: `0`

### 3. Batching & Prompt Rendering Probe (Sibling-bundle Grouping Matching `splitter.py`)

Grouping: `(category, primary_unit_id, grp_label, record_group_key)` ordered by `(cat, grp_label)` and `_group_sort_key(rgk)` and `(field_order, entry_id)`. `max_entries_per_batch=80`, `max_jp_chars_per_batch=6000`.

| Metric | Cap `60` (default) | Cap `15` (stress) |
|---|---|---|
| Elapsed | `0.208s` | `0.210s` |
| Total groups | `1,753` | `1,753` |
| Total batches | `2,100` | `2,176` |
| Total items packed | `44,111` | `44,111` |
| Unique items packed | `44,111` | `44,111` |
| Max terms in any batch | `45` | `15` |
| Max entries in any batch | `80` | `80` |
| Max JP chars in any batch | `5,996` | `5,996` |
| Warnings / kinds | `0` (`{}`) | `0` (`{}`) |
| Contiguous 1-based `batch_index` per group | PASS | PASS |
| Term-set equality (`relevant_glossary == union(item.term_ids)`) | PASS (0 drops) | PASS (0 drops) |
| Multi-entry cap violations (`len(terms) > cap`) | `0` | `0` |
| `context_gated` leaks in `relevant_glossary` | `0` | `0` |
| `variant` / `scoped` leaks in `relevant_glossary` | `0` | `0` |
| Rendered blocks checked (`render_v3_glossary_prompt_block`) | `2,100` | `2,176` |
| Rendered terms verified (parseable JSON, 0 fence breakouts, 0 drops) | `4,775` | `4,808` |

## (B) Held Downstream CLI Checks (13 / 13 PASS)

All 13 commands were invoked with `--json --glossary-profile v3-safe-external-1 --glossary-path <tmp_dir>\glossary.json --derived-db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db --workspace-db <tmp_dir>\ws\mimi.db` and `MIMI_REPORTS_DIR=<tmp_dir>\reports`:

| # | Command | Exit Code | JSON `error` | Status |
|---|---|---|---|---|
| 1 | `index-tl` | `4` | `GLOSSARY_PROFILE_ERROR` | PASS |
| 2 | `sync-edits` | `4` | `GLOSSARY_PROFILE_ERROR` | PASS |
| 3 | `seed` | `4` | `GLOSSARY_PROFILE_ERROR` | PASS |
| 4 | `split` | `4` | `GLOSSARY_PROFILE_ERROR` | PASS |
| 5 | `env-init` | `4` | `GLOSSARY_PROFILE_ERROR` | PASS |
| 6 | `import` | `4` | `GLOSSARY_PROFILE_ERROR` | PASS |
| 7 | `validate` | `4` | `GLOSSARY_PROFILE_ERROR` | PASS |
| 8 | `approve` | `4` | `GLOSSARY_PROFILE_ERROR` | PASS |
| 9 | `export --dry-run` | `4` | `GLOSSARY_PROFILE_ERROR` | PASS |
| 10 | `effective-map` | `4` | `GLOSSARY_PROFILE_ERROR` | PASS |
| 11 | `audit` | `4` | `GLOSSARY_PROFILE_ERROR` | PASS |
| 12 | `run --backend prepare` | `4` | `GLOSSARY_PROFILE_ERROR` | PASS |
| 13 | `finish` | `4` | `GLOSSARY_PROFILE_ERROR` | PASS |

## Postchecks & Cleanup

- **Temp dir deleted:** `C:\Users\Cornelia\AppData\Local\Temp\mimi_rt04_probe_20261219` (`exists: False`)
- **MasterDB SHA-256 after:** `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c` (unchanged)
- **MasterDB sidecars (`-wal`, `-shm`, `-journal`):** all absent (`False`)
- **`D:\Leave-it-to-Mimi\reports\` snapshot unchanged (4 files):**
  - `audit_report.json`: `1e6853535d44aed9f419144887113ecad7d8f3ee3fac59b5af1d16a8824b713c`
  - `audit_report.md`: `bf9c04564fac456148246ad2e51e209705af61680bfc56c9624ce4cfe8e8448e`
  - `quarantined_non_jp.json`: `b1ab46966dd1d934f7882303af9b83db15d248c82736ebf7210a09bc83749ce`
  - `quarantined_non_jp.md`: `3515e4ece396ed9ae2c60a0d8fac81803fc0219e981e2d60539193468d997597`
- **`D:\Leave-it-to-Mimi` branch, HEAD, status, and all 8 SHA-256 digests:** unchanged.
