# M-GCV3-01D (RT-03) Implementation Report

Date: 2026-12-18
From: Smart Agent (Implementation)
To: Mimi Lead Project AI / Owner / Chores Agent
Topic: M-GCV3-01D (RT-03) core implementation and synthetic test authoring complete (pending Chores verification)
Plan: [Mimi/Plans/2026-12-18_M-GCV3-01D_RT03_Implementation_Plan.md](https://github.com/ImaterialC/A/blob/360de7888c4e06e162d34e1609a6d9e4edf75ba5/Mimi/Plans/2026-12-18_M-GCV3-01D_RT03_Implementation_Plan.md) (`360de788`)
Baseline: `ImaterialC/Leave-it-to-Mimi` `origin/main@8fddf2dec9794a7882fab08e02d0ba953b0dfaeb`
Local Branch (uncommitted): `feat/m-gcv3-01d-rt03-extract-candidates`

## Summary of Implementation

Implemented Revision 3 of the approved M-GCV3-01D (RT-03) plan without modifying `glossary_v3.py`, `glossary_v3_display.py`, `glossary_v3_coverage.py`, `schema.sql` (`SCHEMA_VERSION = "2"`), `store.py`, `extraction_schema.json`, or `splitter.py`:

- **Cross-profile workspace & profile guardrails** (`glossary_sync.py`, `pipeline.py`, `cli.py`):
  - Added `require_v2_workspace_snapshot` blocking all 13 `v2`-only CLI commands and direct `run_full_pipeline` / `run_finish_pipeline` calls when `store.latest_snapshot()` has `provenance_json.glossary.profile == "v3-safe-external-1"` (`GlossaryProfileError`, exit `4`). Legacy snapshots without a profile marker stay `v2`-eligible; fresh `v2` `extract` restores `v2` eligibility; `status` and `undo` stay independent.
  - Enabled `extract` for `v3-safe-external-1` (pre-validating `load_glossary_v3` before `WorkspaceStore` creation, skipping `load_and_sync_glossary` / `glossary_terms` mutation, and keeping all 13 M-GCV3-02 commands held).
- **Relation graph integration** (`relations.py`):
  - Extended `UnitRecord` (trailing `display_resolution: DisplayResolution | None = None`) and `build_relation_graph` to accept `GlossaryBundle | GlossarySnapshot` explicitly, preserving graph-based playability, `#`-free ASCII-folded stems, non-positive `unit_id` guard on v3, and collision deduplication without double `_{uid}` suffixing.
- **Secondary-field override applicability & candidate/discrepancy/shared-key engine** (`glossary_v3_candidates.py`):
  - Implemented `resolve_secondary_unit_field_display` as a two-class consumer policy (`lexical_unique` vs `exact_unit_data_surface`) layered on 01B, with hoisted `unit_data` normalization, `raw_unit_id` -> `owner_unit_id` record search, singleton canonical + alias-EN checks, parenthetical truth table (empty/whitespace parens always withhold), preserved `None` for omitted `unit_overrides` components, and pure lexical `not_needed_lexical_agrees` without copying `display_ref_*`.
  - Implemented `analyze_v3_naming_candidates` with `workspace_entry_id` namespacing, frozen `REVIEW_DISCREPANCY_KINDS` vs `INFORMATIONAL_DISCREPANCY_KINDS` split (`reserved_from_llm_workpack = resolved and not has_review_discrepancy`), orthogonal shared-key predicates (`has_non_name_exposure`, `has_candidate_en_conflict`, `has_identity_ambiguity`), neutral cross-entry `shared_key_translation_divergence` (excluding self, with `existing_status` and `other_entry_source_sha_matches`), joined `tl_corpus_files` `unscoped_corpus_disagreement` (with `ownership` and `blank_mapping`), and atomic deterministic `write_v3_naming_reports`.
- **Extractor & CLI integration** (`extractor.py`, `__init__.py`, `cli.py`, `README.md`):
  - Validated `isinstance(glossary, (GlossaryBundle, GlossarySnapshot))` at entry to `extract_derived_db`, gated `glossary.voices_by_jp` behind `if not is_v3:` (preserving source columns), read pre-existing translations/corpus before the write transaction, assembled complete `provenance_json` (`glossary_terms_sync: "skipped"`, `units_display_source: "v3_composer"`, `snapshot.sha256`), stripped `_ctx`/`_raw_unit_id` before SQLite `executemany`, added `glossary_profile` to `ExtractResult.to_dict()` (only additive key on `v2`), and handled post-commit report I/O errors as structured warnings with committed `snapshot_id`.
- **Synthetic test suites** (`tests/test_glossary_profile_and_readonly.py`, `tests/test_glossary_v3_extract_and_candidates.py`):
  - Updated the two RT-02 assertions for lifted `extract` while retaining all 13 held commands and adding pre-workspace v3 `extract` failure tests.
  - Added synthetic tests extending `tests.conftest.create_synthetic_derived_db` covering graph/stems/voices, two-class override applicability, parenthetical edge cases, discrepancies, orthogonal shared-key exposure, cross-profile workspace guard + `v2` restoration, repeat-run determinism, report I/O warning, `cp1252` stdout fallback, and `v2` non-regression.

## Changed & Added Files (Uncommitted on `feat/m-gcv3-01d-rt03-extract-candidates`)

| Status | Path | Size (bytes) | SHA-256 |
|---|---|---:|---|
| Modified | `README.md` | 4,732 | `572e1d83728e49856aca37467be437a2d1c50e36bbfcb8a5924dc67a4c182c64` |
| Modified | `src/mimi/cli.py` | 32,076 | `3433d9d7955de10560722b054096306f0a44cd2ca4293071d2997a1017a0825a` |
| Modified | `src/mimi/extract/__init__.py` | 1,469 | `ea8d187bcfea8e49ed1009fd0d66c64289ed7d3c6a3bf100ca7c0f4c571e8238` |
| Modified | `src/mimi/extract/extractor.py` | 25,955 | `26fb118b34dafd5599fc57a7f7917ef7c90ce25c7d43a4d799e4c4519d0da23b` |
| Modified | `src/mimi/extract/glossary_sync.py` | 25,358 | `7e3b82e1132a34bf79eadf2df32f18b16048d998fd0a7a2cbd2dfd4271cf8057` |
| Added | `src/mimi/extract/glossary_v3_candidates.py` | 52,497 | `f5905d0bc94fa1a23b9d5fb60c2450945b21424e12dfbdbf58537198ae11f0ee` |
| Modified | `src/mimi/extract/relations.py` | 18,379 | `b916bd63cae77d76f4e61222f01a0e449fe4898724509409aa30bdaf737de7cb` |
| Modified | `src/mimi/runner/pipeline.py` | 9,245 | `97ef5091d80dd5179cf0f0db50759a5784ec6c2ba4fe76f5b149de78649212ef` |
| Modified | `tests/test_glossary_profile_and_readonly.py` | 44,254 | `1697bf6fd7ee7ec4c96807d09de6262d9fe7ffb285e85f7a11b36e2ffc1410f5` |
| Added | `tests/test_glossary_v3_extract_and_candidates.py` | 54,464 | `bccab3a895d941fdc09f2338fb3067c1308b1db93ee2ac8db0a3b202edf554d3` |

## Verification Performed (Smart Stop-After-Coding Gate)

- `py -3.12 -m py_compile src/mimi/extract/glossary_sync.py src/mimi/runner/pipeline.py src/mimi/extract/relations.py src/mimi/extract/glossary_v3_candidates.py src/mimi/extract/extractor.py src/mimi/extract/__init__.py src/mimi/cli.py tests/test_glossary_v3_extract_and_candidates.py tests/test_glossary_profile_and_readonly.py` — **PASSED** (`PY_COMPILE_OK`).
- **Unverified (deferred per stop-after-coding policy):** `pytest`, `ruff`, and native Windows read-only MasterDB verification.

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes:** `README.md`, `src/mimi/cli.py`, `src/mimi/extract/__init__.py`, `src/mimi/extract/extractor.py`, `src/mimi/extract/glossary_sync.py`, `src/mimi/extract/glossary_v3_candidates.py` (`resolve_secondary_unit_field_display`, `analyze_v3_naming_candidates`, `write_v3_naming_reports`), `src/mimi/extract/relations.py` (`UnitRecord`, `build_relation_graph`), `src/mimi/runner/pipeline.py`, `tests/test_glossary_profile_and_readonly.py`, `tests/test_glossary_v3_extract_and_candidates.py`.
- **Test Focus:**
  - Two-class secondary override applicability (`lexical_unique` vs `exact_unit_data_surface`), parenthetical truth table, multi-ID & distinct-EN alias withholds, and preserved `None` components.
  - Review vs informational discrepancy split, `reserved_from_llm_workpack` per `entry_id`, orthogonal shared-key exposure (`has_non_name_exposure`, `has_candidate_en_conflict`, `has_identity_ambiguity`), `workspace_entry_id` naming, neutral cross-entry/corpus checks, and zero `voice_summary` / zero auto-translations / untouched `glossary_terms`.
  - Cross-profile workspace guard (`v3 extract` -> `v2` downstream blocked; fresh `v2 extract` restores `v2` eligibility; `status` & `undo` unaffected).
- **Remaining Chores (for Chores Agent):**
  1. Run targeted & full pytest + Ruff:
     ```powershell
     py -3.12 -m pytest -q tests/test_glossary_v3_extract_and_candidates.py tests/test_glossary_profile_and_readonly.py tests/test_extract_and_delta.py tests/test_runner_pipeline.py tests/test_glossary_v3_loader.py tests/test_glossary_v3_display.py tests/test_glossary_v2.py
     py -3.12 -m pytest -q
     py -3.12 -m ruff check src tests
     ```
  2. Run native Windows read-only MasterDB verification against `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` and pinned `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json` into a disposable temp `--workspace-db` with `MIMI_REPORTS_DIR=<tmp_reports_dir>` (two `extract` runs + stripped stdout check + `status` + blocked `v3`/`v2` downstream check), verifying before/after MasterDB SHA-256 (`5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`), zero MasterDB sidecars, zero writes in `D:\Leave-it-to-Mimi\reports\`, `1,113` candidates (`447`/`362`/`304`), `52` unresolved backgrounds, `18` unresolved non-playable units, `382` unique candidate keys, `363` keys with `has_non_name_exposure == True` (`6,468` other occurrences), `0` conflicts, exact `111801`/`121001`/`180401`/`1139` inspection, `en_mismatch_with_unit_data` & `jp_diff_en_agree` counts, zero auto-translations/history/glossary_terms/voice_summary, and byte-identical repeat-run `payload` (noting Branch B has zero native coverage).
