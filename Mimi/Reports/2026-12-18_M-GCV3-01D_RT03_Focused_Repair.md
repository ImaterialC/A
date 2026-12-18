# M-GCV3-01D RT-03 Focused Repair

Date: 2026-12-19  
Repo: `ImaterialC/Leave-it-to-Mimi` (`D:\Leave-it-to-Mimi`)  
Branch: `feat/m-gcv3-01d-rt03-extract-candidates`  
HEAD: `8fddf2dec9794a7882fab08e02d0ba953b0dfaeb` (all 8 modified + 2 untracked files left uncommitted)  
Plan: `ImaterialC/A@360de788` (`Mimi/Plans/2026-12-18_M-GCV3-01D_RT03_Implementation_Plan.md`)  
Prior failure report: `ImaterialC/A@3388ca6c` (`Mimi/Reports/2026-12-18_M-GCV3-01D_RT03_Verification_Continuation.md`)

## Result

PASS for the 3 affected tests (`3 passed in 1.04s`, exit code `0`).

All failures were **test fixture/assertion defects** in `tests/test_glossary_v3_extract_and_candidates.py`. No defect against Plan Revision 3 (`360de788`) was found in `src/mimi/extract/glossary_v3_candidates.py` or any other source file; zero source files were modified.

## Root Cause Analysis

1. **`test_secondary_override_applicability_and_evidence_hierarchy` (truncated failure — line 684): TEST FIXTURE DEFECT (no spec defect)**
   - Exact observed failure before fix (`--tb=short`):
     ```text
     tests\test_glossary_v3_extract_and_candidates.py:684: in test_secondary_override_applicability_and_evidence_hierarchy
         assert r_npc_lex.override_applicability == "not_needed_lexical_agrees"
     E   AssertionError: assert 'withheld_no_lexical_evidence' == 'not_needed_lexical_agrees'
     ```
   - Cause: In `_make_rt03_v3_glossary_dict()`, entry `1004` had `"jp": "\u30b9\u30ab\u30eb\u30d5\u30a1\u30fc\u30b6\u30fc"` (`スカルファーザー`) instead of `"\u30c9\u30af\u30ed\u89aa\u7236"` (`ドクロ親父`). Every `427101` row and assertion in the test (including Plan Rev 3 Component 3.2 line 397 example) uses `ドクロ親父`.
   - `resolve_lexical_display(snapshot, "ドクロ親父")` therefore returned unresolved (`matched_base_entry_ids=()`), and Branch C of `resolve_secondary_unit_field_display` correctly evaluated `base_status == "empty"`, `surface_exact == False`, `_lexical_is_unambiguous_match == False`, returning `withheld_no_lexical_evidence` per Plan Revision 3 Component 3.2 step 8.
2. **`test_v3_relation_graph_playability_stems_and_guards` (line 512): TEST FIXTURE/ASSERTION DEFECT**
   - `906802` has a `unit_background` row in `_build_rt03_derived_db()` (line 438), and `collect_playable_evidence()` in `src/mimi/extract/relations.py` treats `unit_background` as graph-playability evidence.
3. **`test_v3_extract_full_report_idempotency_corpus_and_cross_profile_guards` (line 956): TEST FIXTURE/ASSERTION DEFECT**
   - Same cause as #2: `906802` is graph-playable via its `unit_background` row, so its `unit_data` entry has `owner_scope == "SINGLE_UNIT"` and `primary_unit_id == 906802`.
4. **`test_v3_extract_full_report_idempotency_corpus_and_cross_profile_guards` (newly unmasked line 1136): TEST ASSERTION DEFECT**
   - After fixing #1–#3, the first 2 tests passed and test #3 failed at `assert rc_v2_export == 0` with exit code `5` (`EXPORT_CONFLICT`):
     `Export blocked: 1 divergent translation conflict(s) detected. [literal] 'キョウカ' -> 2 variants (['EmblemKyoka', 'WrongKyouka'])`.
   - `src/mimi/cli.py` line 330 executes `require_v2_workspace_snapshot(store, operation=cmd)` before entering `export` at line 528. Exit `5` confirms the fresh `v2 extract` restored v2 eligibility (no longer exit `4` / `GLOSSARY_PROFILE_ERROR`) and reached conflict detection for the two deliberately seeded conflicting human translations (`unit_data 103601 = 'WrongKyouka'` and `emblem_data 1 = 'EmblemKyoka'`).

## Changes Applied

Only `tests/test_glossary_v3_extract_and_candidates.py` was modified:

- Entry `1004` in `_make_rt03_v3_glossary_dict()`: changed `"jp"` from `"\u30b9\u30ab\u30eb\u30d5\u30a1\u30fc\u30b6\u30fc"` to `"\u30c9\u30af\u30ed\u89aa\u7236"`.
- `_build_rt03_derived_db()`: added dedicated non-graph-playable NPC `900001` (already present in `non_playable_units` referencing `1006`, `display_en="Protagonist"`) to `unit_data` only, with zero rows in `unit_profile`, `unit_comments`, `room_unit_comments`, `unit_background`, and `unit_skill_data`. Preserved existing `427101` and `906802` rows.
- `test_v3_relation_graph_playability_stems_and_guards`: preserved `427101 in graph.playable_unit_ids`, updated `906802 in graph.playable_unit_ids` (`unit_background` evidence), and added `900001 not in graph.playable_unit_ids`.
- `test_v3_extract_full_report_idempotency_corpus_and_cross_profile_guards`: verified `900001` has `owner_scope == "SHARED"`, `primary_unit_id is None`, `resolved is True`, `candidate_en == "Protagonist"`, `reserved_from_llm_workpack is True`; also verified `906802` retains `owner_scope == "SINGLE_UNIT"`, `primary_unit_id == 906802`, `resolved is True`, `candidate_en == "Akira"`, `reserved_from_llm_workpack is True`.
- `test_v3_extract_full_report_idempotency_corpus_and_cross_profile_guards` (`rc_v2_export`): asserted `rc_v2_export == 5`, `export_out["error"] == "EXPORT_CONFLICT"`, and `export_out["conflicts"][0]["distinct_en"] == ["EmblemKyoka", "WrongKyouka"]`.

## SHA-256 Ledger (All 10 Uncommitted Files in `D:\Leave-it-to-Mimi`)

| Path | Status | SHA-256 |
| --- | --- | --- |
| `README.md` | M | `572e1d83728e49856aca37467be437a2d1c50e36bbfcb8a5924dc67a4c182c64` |
| `src/mimi/cli.py` | M | `3433d9d7955de10560722b054096306f0a44cd2ca4293071d2997a1017a0825a` |
| `src/mimi/extract/__init__.py` | M | `ea8d187bcfea8e49ed1009fd0d66c64289ed7d3c6a3bf100ca7c0f4c571e8238` |
| `src/mimi/extract/extractor.py` | M | `26fb118b34dafd5599fc57a7f7917ef7c90ce25c7d43a4d799e4c4519d0da23b` |
| `src/mimi/extract/glossary_sync.py` | M | `7e3b82e1132a34bf79eadf2df32f18b16048d998fd0a7a2cbd2dfd4271cf8057` |
| `src/mimi/extract/glossary_v3_candidates.py` | ?? | `f5905d0bc94fa1a23b9d5fb60c2450945b21424e12dfbdbf58537198ae11f0ee` |
| `src/mimi/extract/relations.py` | M | `b916bd63cae77d76f4e61222f01a0e449fe4898724509409aa30bdaf737de7cb` |
| `src/mimi/runner/pipeline.py` | M | `97ef5091d80dd5179cf0f0db50759a5784ec6c2ba4fe76f5b149de78649212ef` |
| `tests/test_glossary_profile_and_readonly.py` | M | `1697bf6fd7ee7ec4c96807d09de6262d9fe7ffb285e85f7a11b36e2ffc1410f5` |
| `tests/test_glossary_v3_extract_and_candidates.py` | ?? | `36d293a79602ac1bf5bd44e2d6842017c72c345c01dd0325ff2f296b45e160c1` |

`tests/test_glossary_v3_extract_and_candidates.py` changed from `f6b1b30cf7f8c11f6de5536da53939a7511d420d46063693510360e76f96034d` to `36d293a79602ac1bf5bd44e2d6842017c72c345c01dd0325ff2f296b45e160c1`. All other 9 files are unchanged.

## Verification Output (3-Test Rerun Only)

Environment: `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_ADDOPTS="-p no:cacheprovider"`.

Command:
```text
py -3.12 -m pytest -q --tb=short tests/test_glossary_v3_extract_and_candidates.py::test_v3_relation_graph_playability_stems_and_guards tests/test_glossary_v3_extract_and_candidates.py::test_secondary_override_applicability_and_evidence_hierarchy tests/test_glossary_v3_extract_and_candidates.py::test_v3_extract_full_report_idempotency_corpus_and_cross_profile_guards
```

Exit code: `0`

```text
...                                                                      [100%]
3 passed in 1.04s
```

## Handoff

```text
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: tests/test_glossary_v3_extract_and_candidates.py only (entry 1004 JP typo fix; dedicated non-graph-playable NPC 900001; preserved 427101/906802 graph-evidence cases; updated rc_v2_export assertion to exit 5 / EXPORT_CONFLICT). Zero source files modified.
- Test Focus: Verify the updated RT-03 fixture against full targeted and repo-wide test gates plus native read-only MasterDB behavior.
- Remaining Chores: 7-file targeted pytest, full pytest suite, Ruff lint/check, and native MasterDB read-only verification (disposable temp workspace, before/after MasterDB SHA-256, census/discrepancy checks for 111801, 121001, 180401, and glossary 1139).
```
