# M-GCV3-01D RT-03 Ruff and native verification

## Result

**Ruff PASS. Native verification FAIL / incomplete.** Both extracts succeeded and were idempotent. The census reported 364 keys with non-name exposure and 6,469 other occurrences. The required values were 363 and 6,468. Verification stopped at the first census mismatch. No source files were edited and pytest was not rerun.

The passed targeted and full pytest results are reused from [ImmaterialC/A at 8bc38c5aab581d5623c4cf6ceba151f24ef614cc](https://github.com/ImaterialC/A/blob/8bc38c5aab581d5623c4cf6ceba151f24ef614cc/Mimi/Reports/2026-12-19_M-GCV3-01D_RT03_Verification_Final.md). That report records 138 targeted and 167 full tests passed.

## Preconditions and protected files

Source branch `feat/m-gcv3-01d-rt03-extract-candidates` and HEAD `8fddf2dec9794a7882fab08e02d0ba953b0dfaeb` matched. The short status contained exactly eight modified and two untracked files. All ten hashes matched before and after.

| Status | Path | SHA-256 before and after |
| --- | --- | --- |
| M | `README.md` | `572e1d83728e49856aca37467be437a2d1c50e36bbfcb8a5924dc67a4c182c64` |
| M | `src/mimi/cli.py` | `3433d9d7955de10560722b054096306f0a44cd2ca4293071d2997a1017a0825a` |
| M | `src/mimi/extract/__init__.py` | `ea8d187bcfea8e49ed1009fd0d66c64289ed7d3c6a3bf100ca7c0f4c571e8238` |
| M | `src/mimi/extract/extractor.py` | `26fb118b34dafd5599fc57a7f7917ef7c90ce25c7d43a4d799e4c4519d0da23b` |
| M | `src/mimi/extract/glossary_sync.py` | `7e3b82e1132a34bf79eadf2df32f18b16048d998fd0a7a2cbd2dfd4271cf8057` |
| ?? | `src/mimi/extract/glossary_v3_candidates.py` | `f5905d0bc94fa1a23b9d5fb60c2450945b21424e12dfbdbf58537198ae11f0ee` |
| M | `src/mimi/extract/relations.py` | `b916bd63cae77d76f4e61222f01a0e449fe4898724509409aa30bdaf737de7cb` |
| M | `src/mimi/runner/pipeline.py` | `97ef5091d80dd5179cf0f0db50759a5784ec6c2ba4fe76f5b149de78649212ef` |
| M | `tests/test_glossary_profile_and_readonly.py` | `1697bf6fd7ee7ec4c96807d09de6262d9fe7ffb285e85f7a11b36e2ffc1410f5` |
| ?? | `tests/test_glossary_v3_extract_and_candidates.py` | `36d293a79602ac1bf5bd44e2d6842017c72c345c01dd0325ff2f296b45e160c1` |

The upstream blob `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json` matched SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`.

MasterDB `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` matched before and after at `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`. No MasterDB `-wal`, `-shm` or `-journal` existed at either check.

The source reports directory retained its four files and hashes.

| File | SHA-256 before and after |
| --- | --- |
| audit_report.json | 1e6853535d44aed9f419144887113ecad7d8f3ee3fac59b5af1d16a8824b713c |
| audit_report.md | bf9c04564fac456148246ad2e51e209705af61680bfc56c9624ce4cfe8e8448e |
| quarantined_non_jp.json | b1ab46966dd1d934f7882303af9b83db15d248c82736ebf7210a09bc83749ce8 |
| quarantined_non_jp.md | 3515e4ece396ed9ae2c60a0d8fac81803fc0219e981e2d60539193468d997597 |

## Ruff

**PASS, exit 0.** In the source directory, set `PYTHONDONTWRITEBYTECODE=1` and remove `RUFF_NO_CACHE` if present.

```text
py -3.12 -m ruff check --no-cache src tests
```

Full captured stdout/stderr output

```text
All checks passed!
```

## Native extraction

A disposable directory held the pinned blob, workspace database and reports. The subprocess environment set `MIMI_REPORTS_DIR` and `PYTHONDONTWRITEBYTECODE=1`. The command below used the actual disposable paths.

```text
py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --glossary-path C:\Users\Cornelia\AppData\Local\Temp\mimi_rt03_crv_h4dc\glossary.json --derived-db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db --workspace-db C:\Users\Cornelia\AppData\Local\Temp\mimi_rt03_crv_h4dc\ws\mimi.db extract
```

**Run 1 PASS, exit 0.** Valid JSON, pinned glossary SHA-256, empty warnings, 74,649 new entries. Both naming reports and both quarantine reports were created.

**Run 2 PASS, exit 0.** Same command with `PYTHONUTF8` and `PYTHONIOENCODING` removed. Child stdout encoding was `cp932`, and captured stdout was ASCII-only. Valid JSON reported zero new and 74,649 unchanged entries out of 74,649 extracted.

Canonical payload uses UTF-8 JSON with sorted keys and compact separators, taking only `payload`. Context hash uses the same serialization of ordered `(entry_id, context_json)` pairs for rows with the top-level `glossary_v3_name` key.

| SHA-256 | Run 1 and run 2 |
| --- | --- |
| Canonical payload | b7dbb96edf8c8934aa782ba85a8d140987e63062ff6e39d0c0b1a71539c3a948 |
| Ordered entry IDs and context JSON | 1ad6185c3f9782f52b15e86a84b21d47de9ab78e4023582322587ffb6ca85103 |

There were 1,183 context rows on each run. Canonical payload bytes and context hashes matched.

## Native census

| Metric | Required | Observed | Result |
| --- | ---: | ---: | --- |
| Resolved candidates | 1,113 | 1,113 | PASS |
| unit_data resolved | 447 | 447 | PASS |
| unit_profile resolved | 362 | 362 | PASS |
| unit_background resolved | 304 | 304 | PASS |
| unit_background unresolved | 52 | 52 | PASS |
| unit_data unresolved | 18 | 18 | PASS |
| Unique resolved candidate keys | 382 | 382 | PASS |
| Keys with non-name exposure | 363 | 364 | FAIL |
| Other field occurrences | 6,468 | 6,469 | FAIL |
| Candidate EN conflicts | 0 | 0 | PASS |

The summary separately reports 363 `SHARED_EXPOSED` keys. Its `shared_keys_with_non_name_exposure` value is 364. The cause of the discrepancy was not investigated after the stop condition.

The emitted summary has 7 `jp_diff_en_agree` and no `en_mismatch_with_unit_data` entry, equivalent to 0 in the summary. Individual discrepancy records were not inspected.

## Unverified after stop

The requested per-ID inspection of `unit_profile.unit_name` for 111801, 121001 and 180401, glossary entry 1139 category/JP/EN, and Branch B native coverage were not inspected. Workspace schema, translation and glossary table counts, voice-summary keys and snapshot provenance were not checked.

The status command and v3/v2 split and export dry-run commands were not run. Their exit codes and guard behavior remain unverified.

The disposable directory and verification script were removed. Protected-file postchecks passed.

## Complete captured verification output

The following is the untruncated verification harness output, including subprocess exit codes, stderr, parsed extract results and the stop traceback.

```text
{"upstream_sha256": "86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756"}
{"command": {"args": ["--json", "--glossary-profile", "v3-safe-external-1", "--glossary-path", "C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_crv_h4dc\\glossary.json", "--derived-db", "D:\\Kyouka-Asset-Explorer-Beta\\master_cdb_derived.db", "--workspace-db", "C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_crv_h4dc\\ws\\mimi.db", "extract"], "exit": 0, "stderr": "", "stdout_ascii_only": true, "stdout_encoding": "utf-8"}}
{"run1_result": {"changed_entries_marked_stale": 0, "db_sha256": "5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c", "game_version": "10071800", "glossary_profile": "v3-safe-external-1", "glossary_sha256": "86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756", "naming_report_json_path": "C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_crv_h4dc\\reports\\v3_naming_candidates.json", "naming_report_md_path": "C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_crv_h4dc\\reports\\v3_naming_candidates.md", "naming_summary": {"by_evidence_class": {"authoritative_unit_data": 14, "lexical_unique": 4, "none": 1165}, "by_override_applicability": {"applied_lexical_match": 4, "authoritative_non_playable_unit": 12, "authoritative_unit_override": 2, "not_applicable": 1164, "not_needed_lexical_agrees": 1}, "by_resolution_source": {"character": 371, "character_variant": 724, "non_playable_unit": 12, "unit_override": 6, "unresolved": 70}, "by_table": {"unit_background": {"resolved": 304, "total": 356, "unresolved": 52}, "unit_data": {"resolved": 447, "total": 465, "unresolved": 18}, "unit_profile": {"resolved": 362, "total": 362, "unresolved": 0}}, "candidates_resolved_total": 1113, "deterministic_name_entries_total": 1183, "discrepancies_by_kind": {"jp_diff_en_agree": 7, "missing_unit_data": 1, "unresolved_non_playable_unit_data": 18, "unresolved_secondary_field": 52}, "discrepancies_total": 78, "exposure_class_counts": {"NAME_FIELDS_ONLY_SHARED": 5, "SHARED_EXPOSED": 363, "UNIQUE": 14, "UNRESOLVED": 65}, "other_exposure_fields_breakdown": {"caravan_navi_comment.character_name": 47, "dear_story_detail.sub_title": 1, "emblem_data.emblem_name": 356, "event_navi_comment.character_name": 5946, "seven_navi_comment.character_name": 85, "story_detail.sub_title": 1, "story_detail.title": 1, "unit_enemy_data.unit_name": 31, "unit_profile.race": 1}, "requires_manual_review_total": 71, "reserved_from_llm_workpack_total": 1112, "shared_keys_with_candidate_en_conflict": 0, "shared_keys_with_identity_ambiguity": 0, "shared_keys_with_non_name_exposure": 364, "shared_other_field_occurrences_total": 6469, "unique_name_keys_total": 447, "unique_resolved_candidate_keys_total": 382, "unresolved_total": 70}, "new_entries": 74649, "quarantine_report_path": "C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_crv_h4dc\\reports\\quarantined_non_jp.md", "quarantined_non_jp": 1189, "removed_entries": 0, "snapshot_id": 1, "tables_processed": 31, "total_extracted": 74649, "unchanged_entries": 0, "unit_count": 465, "warnings": []}}
{"report_files": ["quarantined_non_jp.json", "quarantined_non_jp.md", "v3_naming_candidates.json", "v3_naming_candidates.md"]}
{"run1_hashes": {"canonical_payload_sha256": "b7dbb96edf8c8934aa782ba85a8d140987e63062ff6e39d0c0b1a71539c3a948", "context_rows": 1183, "ordered_entry_id_context_json_sha256": "1ad6185c3f9782f52b15e86a84b21d47de9ab78e4023582322587ffb6ca85103"}}
{"command": {"args": ["--json", "--glossary-profile", "v3-safe-external-1", "--glossary-path", "C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_crv_h4dc\\glossary.json", "--derived-db", "D:\\Kyouka-Asset-Explorer-Beta\\master_cdb_derived.db", "--workspace-db", "C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_crv_h4dc\\ws\\mimi.db", "extract"], "exit": 0, "stderr": "", "stdout_ascii_only": true, "stdout_encoding": "cp932"}}
{"run2_result": {"changed_entries_marked_stale": 0, "db_sha256": "5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c", "game_version": "10071800", "glossary_profile": "v3-safe-external-1", "glossary_sha256": "86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756", "naming_report_json_path": "C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_crv_h4dc\\reports\\v3_naming_candidates.json", "naming_report_md_path": "C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_crv_h4dc\\reports\\v3_naming_candidates.md", "naming_summary": {"by_evidence_class": {"authoritative_unit_data": 14, "lexical_unique": 4, "none": 1165}, "by_override_applicability": {"applied_lexical_match": 4, "authoritative_non_playable_unit": 12, "authoritative_unit_override": 2, "not_applicable": 1164, "not_needed_lexical_agrees": 1}, "by_resolution_source": {"character": 371, "character_variant": 724, "non_playable_unit": 12, "unit_override": 6, "unresolved": 70}, "by_table": {"unit_background": {"resolved": 304, "total": 356, "unresolved": 52}, "unit_data": {"resolved": 447, "total": 465, "unresolved": 18}, "unit_profile": {"resolved": 362, "total": 362, "unresolved": 0}}, "candidates_resolved_total": 1113, "deterministic_name_entries_total": 1183, "discrepancies_by_kind": {"jp_diff_en_agree": 7, "missing_unit_data": 1, "unresolved_non_playable_unit_data": 18, "unresolved_secondary_field": 52}, "discrepancies_total": 78, "exposure_class_counts": {"NAME_FIELDS_ONLY_SHARED": 5, "SHARED_EXPOSED": 363, "UNIQUE": 14, "UNRESOLVED": 65}, "other_exposure_fields_breakdown": {"caravan_navi_comment.character_name": 47, "dear_story_detail.sub_title": 1, "emblem_data.emblem_name": 356, "event_navi_comment.character_name": 5946, "seven_navi_comment.character_name": 85, "story_detail.sub_title": 1, "story_detail.title": 1, "unit_enemy_data.unit_name": 31, "unit_profile.race": 1}, "requires_manual_review_total": 71, "reserved_from_llm_workpack_total": 1112, "shared_keys_with_candidate_en_conflict": 0, "shared_keys_with_identity_ambiguity": 0, "shared_keys_with_non_name_exposure": 364, "shared_other_field_occurrences_total": 6469, "unique_name_keys_total": 447, "unique_resolved_candidate_keys_total": 382, "unresolved_total": 70}, "new_entries": 0, "quarantine_report_path": "C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_crv_h4dc\\reports\\quarantined_non_jp.md", "quarantined_non_jp": 1189, "removed_entries": 0, "snapshot_id": 2, "tables_processed": 31, "total_extracted": 74649, "unchanged_entries": 74649, "unit_count": 465, "warnings": []}}
{"run2_hashes": {"canonical_payload_sha256": "b7dbb96edf8c8934aa782ba85a8d140987e63062ff6e39d0c0b1a71539c3a948", "context_rows": 1183, "ordered_entry_id_context_json_sha256": "1ad6185c3f9782f52b15e86a84b21d47de9ab78e4023582322587ffb6ca85103", "stdout_encoding": "cp932"}}
{"native_summary": {"by_evidence_class": {"authoritative_unit_data": 14, "lexical_unique": 4, "none": 1165}, "by_override_applicability": {"applied_lexical_match": 4, "authoritative_non_playable_unit": 12, "authoritative_unit_override": 2, "not_applicable": 1164, "not_needed_lexical_agrees": 1}, "by_resolution_source": {"character": 371, "character_variant": 724, "non_playable_unit": 12, "unit_override": 6, "unresolved": 70}, "by_table": {"unit_background": {"resolved": 304, "total": 356, "unresolved": 52}, "unit_data": {"resolved": 447, "total": 465, "unresolved": 18}, "unit_profile": {"resolved": 362, "total": 362, "unresolved": 0}}, "candidates_resolved_total": 1113, "deterministic_name_entries_total": 1183, "discrepancies_by_kind": {"jp_diff_en_agree": 7, "missing_unit_data": 1, "unresolved_non_playable_unit_data": 18, "unresolved_secondary_field": 52}, "discrepancies_total": 78, "exposure_class_counts": {"NAME_FIELDS_ONLY_SHARED": 5, "SHARED_EXPOSED": 363, "UNIQUE": 14, "UNRESOLVED": 65}, "other_exposure_fields_breakdown": {"caravan_navi_comment.character_name": 47, "dear_story_detail.sub_title": 1, "emblem_data.emblem_name": 356, "event_navi_comment.character_name": 5946, "seven_navi_comment.character_name": 85, "story_detail.sub_title": 1, "story_detail.title": 1, "unit_enemy_data.unit_name": 31, "unit_profile.race": 1}, "requires_manual_review_total": 71, "reserved_from_llm_workpack_total": 1112, "shared_keys_with_candidate_en_conflict": 0, "shared_keys_with_identity_ambiguity": 0, "shared_keys_with_non_name_exposure": 364, "shared_other_field_occurrences_total": 6469, "unique_name_keys_total": 447, "unique_resolved_candidate_keys_total": 382, "unresolved_total": 70}}
{"failure": {"error": "census mismatch shared_keys_with_non_name_exposure", "last_command": {"args": ["--json", "--glossary-profile", "v3-safe-external-1", "--glossary-path", "C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_crv_h4dc\\glossary.json", "--derived-db", "D:\\Kyouka-Asset-Explorer-Beta\\master_cdb_derived.db", "--workspace-db", "C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_crv_h4dc\\ws\\mimi.db", "extract"], "exit": 0, "stderr": "", "stdout": "{\r\n  \"snapshot_id\": 2,\r\n  \"game_version\": \"10071800\",\r\n  \"db_sha256\": \"5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c\",\r\n  \"tables_processed\": 31,\r\n  \"total_extracted\": 74649,\r\n  \"new_entries\": 0,\r\n  \"unchanged_entries\": 74649,\r\n  \"changed_entries_marked_stale\": 0,\r\n  \"removed_entries\": 0,\r\n  \"unit_count\": 465,\r\n  \"quarantined_non_jp\": 1189,\r\n  \"quarantine_report_path\": \"C:\\\\Users\\\\Cornelia\\\\AppData\\\\Local\\\\Temp\\\\mimi_rt03_crv_h4dc\\\\reports\\\\quarantined_non_jp.md\",\r\n  \"warnings\": [],\r\n  \"glossary_profile\": \"v3-safe-external-1\",\r\n  \"glossary_sha256\": \"86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756\",\r\n  \"naming_report_json_path\": \"C:\\\\Users\\\\Cornelia\\\\AppData\\\\Local\\\\Temp\\\\mimi_rt03_crv_h4dc\\\\reports\\\\v3_naming_candidates.json\",\r\n  \"naming_report_md_path\": \"C:\\\\Users\\\\Cornelia\\\\AppData\\\\Local\\\\Temp\\\\mimi_rt03_crv_h4dc\\\\reports\\\\v3_naming_candidates.md\",\r\n  \"naming_summary\": {\r\n    \"deterministic_name_entries_total\": 1183,\r\n    \"candidates_resolved_total\": 1113,\r\n    \"unresolved_total\": 70,\r\n    \"reserved_from_llm_workpack_total\": 1112,\r\n    \"requires_manual_review_total\": 71,\r\n    \"unique_name_keys_total\": 447,\r\n    \"unique_resolved_candidate_keys_total\": 382,\r\n    \"by_table\": {\r\n      \"unit_background\": {\r\n        \"total\": 356,\r\n        \"resolved\": 304,\r\n        \"unresolved\": 52\r\n      },\r\n      \"unit_data\": {\r\n        \"total\": 465,\r\n        \"resolved\": 447,\r\n        \"unresolved\": 18\r\n      },\r\n      \"unit_profile\": {\r\n        \"total\": 362,\r\n        \"resolved\": 362,\r\n        \"unresolved\": 0\r\n      }\r\n    },\r\n    \"by_resolution_source\": {\r\n      \"character\": 371,\r\n      \"character_variant\": 724,\r\n      \"non_playable_unit\": 12,\r\n      \"unit_override\": 6,\r\n      \"unresolved\": 70\r\n    },\r\n    \"by_override_applicability\": {\r\n      \"applied_lexical_match\": 4,\r\n      \"authoritative_non_playable_unit\": 12,\r\n      \"authoritative_unit_override\": 2,\r\n      \"not_applicable\": 1164,\r\n      \"not_needed_lexical_agrees\": 1\r\n    },\r\n    \"by_evidence_class\": {\r\n      \"authoritative_unit_data\": 14,\r\n      \"lexical_unique\": 4,\r\n      \"none\": 1165\r\n    },\r\n    \"discrepancies_total\": 78,\r\n    \"discrepancies_by_kind\": {\r\n      \"jp_diff_en_agree\": 7,\r\n      \"missing_unit_data\": 1,\r\n      \"unresolved_non_playable_unit_data\": 18,\r\n      \"unresolved_secondary_field\": 52\r\n    },\r\n    \"shared_keys_with_non_name_exposure\": 364,\r\n    \"shared_other_field_occurrences_total\": 6469,\r\n    \"shared_keys_with_candidate_en_conflict\": 0,\r\n    \"shared_keys_with_identity_ambiguity\": 0,\r\n    \"exposure_class_counts\": {\r\n      \"NAME_FIELDS_ONLY_SHARED\": 5,\r\n      \"SHARED_EXPOSED\": 363,\r\n      \"UNIQUE\": 14,\r\n      \"UNRESOLVED\": 65\r\n    },\r\n    \"other_exposure_fields_breakdown\": {\r\n      \"caravan_navi_comment.character_name\": 47,\r\n      \"dear_story_detail.sub_title\": 1,\r\n      \"emblem_data.emblem_name\": 356,\r\n      \"event_navi_comment.character_name\": 5946,\r\n      \"seven_navi_comment.character_name\": 85,\r\n      \"story_detail.sub_title\": 1,\r\n      \"story_detail.title\": 1,\r\n      \"unit_enemy_data.unit_name\": 31,\r\n      \"unit_profile.race\": 1\r\n    }\r\n  }\r\n}\r\n"}, "traceback": "Traceback (most recent call last):\n  File \"C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_verify_a73f20.py\", line 53, in <module>\n    for k,v in expected_metrics.items(): require(summary[k]==v,'census mismatch '+k)\n                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_verify_a73f20.py\", line 11, in require\n    if not ok: raise RuntimeError(msg)\n               ^^^^^^^^^^^^^^^^^^^^^^^\nRuntimeError: census mismatch shared_keys_with_non_name_exposure\n"}}
```

## Postcheck output

```text
feat/m-gcv3-01d-rt03-extract-candidates
8fddf2dec9794a7882fab08e02d0ba953b0dfaeb
 M README.md
 M src/mimi/cli.py
 M src/mimi/extract/__init__.py
 M src/mimi/extract/extractor.py
 M src/mimi/extract/glossary_sync.py
 M src/mimi/extract/relations.py
 M src/mimi/runner/pipeline.py
 M tests/test_glossary_profile_and_readonly.py
?? src/mimi/extract/glossary_v3_candidates.py
?? tests/test_glossary_v3_extract_and_candidates.py
README.md 572e1d83728e49856aca37467be437a2d1c50e36bbfcb8a5924dc67a4c182c64
src/mimi/cli.py 3433d9d7955de10560722b054096306f0a44cd2ca4293071d2997a1017a0825a
src/mimi/extract/__init__.py ea8d187bcfea8e49ed1009fd0d66c64289ed7d3c6a3bf100ca7c0f4c571e8238
src/mimi/extract/extractor.py 26fb118b34dafd5599fc57a7f7917ef7c90ce25c7d43a4d799e4c4519d0da23b
src/mimi/extract/glossary_sync.py 7e3b82e1132a34bf79eadf2df32f18b16048d998fd0a7a2cbd2dfd4271cf8057
src/mimi/extract/glossary_v3_candidates.py f5905d0bc94fa1a23b9d5fb60c2450945b21424e12dfbdbf58537198ae11f0ee
src/mimi/extract/relations.py b916bd63cae77d76f4e61222f01a0e449fe4898724509409aa30bdaf737de7cb
src/mimi/runner/pipeline.py 97ef5091d80dd5179cf0f0db50759a5784ec6c2ba4fe76f5b149de78649212ef
tests/test_glossary_profile_and_readonly.py 1697bf6fd7ee7ec4c96807d09de6262d9fe7ffb285e85f7a11b36e2ffc1410f5
tests/test_glossary_v3_extract_and_candidates.py 36d293a79602ac1bf5bd44e2d6842017c72c345c01dd0325ff2f296b45e160c1
REPORT SNAPSHOT
D:\Leave-it-to-Mimi\reports\audit_report.json 1e6853535d44aed9f419144887113ecad7d8f3ee3fac59b5af1d16a8824b713c
D:\Leave-it-to-Mimi\reports\audit_report.md bf9c04564fac456148246ad2e51e209705af61680bfc56c9624ce4cfe8e8448e
D:\Leave-it-to-Mimi\reports\quarantined_non_jp.json b1ab46966dd1d934f7882303af9b83db15d248c82736ebf7210a09bc83749ce8
D:\Leave-it-to-Mimi\reports\quarantined_non_jp.md 3515e4ece396ed9ae2c60a0d8fac81803fc0219e981e2d60539193468d997597
MasterDB 5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c
-wal False
-shm False
-journal False
A STATUS
?? Mimi/Reports/2026-12-18_M-GCV3-01C_RT-02_Verification_Continuation.md
?? Mimi/Reports/2026-12-18_M-GCV3-01D_RT03_Focused_Repair.md
?? Mimi/Reports/2026-12-18_M-GCV3-01D_RT03_Verification.md
?? Mimi/Reports/2026-12-19_M-GCV3-01D_RT03_Verification_Final.md
?? OCRManga/Reports/OCR-05P-M1-V3_FINAL_VERIFICATION_REPORT.md
?? OCRManga/Reports/OCR-05P-M1-V4_FINAL_VERIFICATION_REPORT.md
## main...origin/main [behind 38]
?? Mimi/Reports/2026-12-18_M-GCV3-01C_RT-02_Verification_Continuation.md
?? Mimi/Reports/2026-12-18_M-GCV3-01D_RT03_Focused_Repair.md
?? Mimi/Reports/2026-12-18_M-GCV3-01D_RT03_Verification.md
?? Mimi/Reports/2026-12-19_M-GCV3-01D_RT03_Verification_Final.md
?? OCRManga/Reports/OCR-05P-M1-V3_FINAL_VERIFICATION_REPORT.md
?? OCRManga/Reports/OCR-05P-M1-V4_FINAL_VERIFICATION_REPORT.md
8bc38c5aab581d5623c4cf6ceba151f24ef614cc	refs/heads/main
```

## Command details

The pinned bytes were obtained using `git -C "C:\[Gacha]\PriconneRe-TL" cat-file blob 03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json`. Exit 0, empty stderr. The bytes were written directly to the temporary glossary file.

The stdout encoding probe used `py -3.12 -c "import sys; print(sys.stdout.encoding)"` with both Python encoding variables removed. Exit 0, `cp932`.

Source state was checked with `git -C D:\Leave-it-to-Mimi branch --show-current`, `git -C D:\Leave-it-to-Mimi rev-parse HEAD` and `git -C D:\Leave-it-to-Mimi status --short --untracked-files=all`. SHA-256 file checks used PowerShell `Get-FileHash -Algorithm SHA256 -LiteralPath`. The reports snapshot enumerated files recursively and sorted their paths. MasterDB sidecar existence was checked with `Test-Path -LiteralPath` for each of `-wal`, `-shm` and `-journal`.