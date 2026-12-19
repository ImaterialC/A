# M-GCV3-01D RT-03 Native Completion

**PASS.** Remaining native checks completed on the unchanged source artifacts. One disposable v3 extract ran, with exit 0. All requested inspections and downstream holds passed.

## Prior gates

- [Pytest at 8bc38c5a](https://github.com/ImaterialC/A/blob/8bc38c5aab581d5623c4cf6ceba151f24ef614cc/Mimi/Reports/2026-12-19_M-GCV3-01D_RT03_Verification_Final.md) reused. 138 targeted and 167 full tests passed.
- [Ruff and Run 1/Run 2 at 5eed7846](https://github.com/ImmaterialC/A/blob/5eed78468dc994168b4ce03c985c86fa9b400d1b/Mimi/Reports/2026-12-19_M-GCV3-01D_RT03_Ruff_And_Native_Verification.md) reused. Ruff passed and both extracts were idempotent. No pytest or Ruff rerun.

## Inputs and extraction

- Source branch `feat/m-gcv3-01d-rt03-extract-candidates`, HEAD `8fddf2dec9794a7882fab08e02d0ba953b0dfaeb`. Exactly eight modified and two untracked files matched the supplied ledger.
- Pinned upstream blob `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json` SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`.
- MasterDB SHA-256 `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`. No `-wal`, `-shm` or `-journal` sidecars before or after.
- `py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --glossary-path <tmp_v3> --derived-db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db --workspace-db <tmp_ws>\mimi.db extract` ran once with `MIMI_REPORTS_DIR=<tmp_reports>` and `PYTHONDONTWRITEBYTECODE=1`. Exit 0, 74,649 new entries, no warnings.
- Canonical payload SHA-256 `b7dbb96edf8c8934aa782ba85a8d140987e63062ff6e39d0c0b1a71539c3a948` and ordered entry ID/context JSON SHA-256 `1ad6185c3f9782f52b15e86a84b21d47de9ab78e4023582322587ffb6ca85103` (1,183 rows) both match 5eed7846. Direct comparison to the pinned report confirmed both values after correcting a transcription error in the harness comparison.

## Shared-key reconciliation

| Class | Keys | Other occurrences |
| --- | ---: | ---: |
| Resolved `SHARED_EXPOSED` | 363 | 6,468 |
| Additional `UNRESOLVED` with non-name exposure | 1 | 1 |
| All keys with `has_non_name_exposure` | 364 | 6,469 |

The additional key is `精霊`, SHA `dfec94157f30cd20642cc4f784a979ce3cca5247234a954b29e87f37c0ae8596`. Its three unresolved `unit_data.unit_name` records are `unit_id=404201`, `unit_id=404205`, and `unit_id=408401`. Its one other occurrence is `unit_profile.race`, `unit_id=140901` (SINGLE_UNIT). No candidate EN is present.

## Workspace invariants

`meta.schema_version` is `2`. Counts are `translations=0`, `translation_history=0`, `glossary_terms=0`, and entries with top-level `voice_summary=0`. The latest snapshot glossary provenance is exactly

```json
{
  "profile": "v3-safe-external-1",
  "schema_version": 3,
  "contract_revision": 1,
  "sha256": "86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756",
  "updated_at": "2026-12-16",
  "glossary_path": "C:\\Users\\Cornelia\\AppData\\Local\\Temp\\mimi_rt03_completion_5s5k10fw\\glossary.json",
  "glossary_terms_sync": "skipped",
  "units_display_source": "v3_composer"
}
```

## Per-ID grounding

All three `unit_data` and `unit_profile` candidates resolve through `character_variant`. The corresponding `unit_background` candidates agree as well. Japanese differences are the initial `ペ` versus `ぺ`.

| Unit ID | unit_data JP | unit_profile JP | Candidate EN |
| --- | --- | --- | --- |
| 111801 | ペコリーヌ（ニューイヤー） | ぺコリーヌ（ニューイヤー） | Pecorine (New Year) |
| 121001 | ペコリーヌ（オーバーロード） | ぺコリーヌ（オーバーロード） | Pecorine (Overload) |
| 180401 | ペコリーヌ（プリンセス） | ぺコリーヌ（プリンセス） | Pecorine (Princess) |

Glossary entry `1139` has category `character`, subtype `npc_name`, JP `ドクロ親父`, EN `Skull Father`, mode `auto` and `gender_status=verified`. The entry has no `aliases_jp` or `status` field.

### All jp_diff_en_agree records

| Record key | Table | JP | unit_data JP | Candidate EN |
| --- | --- | --- | --- | --- |
| unit_id=111801 | unit_background | ぺコリーヌ（ニューイヤー） | ペコリーヌ（ニューイヤー） | Pecorine (New Year) |
| unit_id=121001 | unit_background | ぺコリーヌ（オーバーロード） | ペコリーヌ（オーバーロード） | Pecorine (Overload) |
| unit_id=180401 | unit_background | ぺコリーヌ（プリンセス） | ペコリーヌ（プリンセス） | Pecorine (Princess) |
| unit_id=111801 | unit_profile | ぺコリーヌ（ニューイヤー） | ペコリーヌ（ニューイヤー） | Pecorine (New Year) |
| unit_id=121001 | unit_profile | ぺコリーヌ（オーバーロード） | ペコリーヌ（オーバーロード） | Pecorine (Overload) |
| unit_id=180401 | unit_profile | ぺコリーヌ（プリンセス） | ペコリーヌ（プリンセス） | Pecorine (Princess) |
| unit_id=427101 | unit_profile | ドクロ親父 | ドクロ親父（サマー） | Skull Father |

`en_mismatch_with_unit_data=0`. All seven candidate EN values agree with the corresponding unit_data candidate EN.

Branch B custom `unit_overrides` without `variant_entry_id` has 0 native records. Both native overrides include `variant_entry_id`. Synthetic coverage is covered by the reused pytest gate.

## Status and downstream holds

`status` exited 0. `snapshot.provenance_json` contains the v3 glossary SHA-256 shown above.

| Profile | Command | Exit | Error |
| --- | --- | ---: | --- |
| v3-safe-external-1 | split | 4 | GLOSSARY_PROFILE_ERROR |
| v3-safe-external-1 | export --dry-run | 4 | GLOSSARY_PROFILE_ERROR |
| v2 | split | 4 | GLOSSARY_PROFILE_ERROR |
| v2 | export --dry-run | 4 | GLOSSARY_PROFILE_ERROR |

Both v3 commands report that downstream operations remain held pending M-GCV3-02. Both v2 commands used a temporary `{"schema_version": 2}` glossary and reached the workspace guard. Their messages cite the latest snapshot (ID 1) as extracted under `v3-safe-external-1` and require a fresh v2 extract or separate workspace.

## Postchecks and cleanup

Branch, HEAD, status, all ten source hashes, all four files under `reports/`, and MasterDB hash matched before and after. The disposable glossary files, workspace and reports directories were removed. No source repository writes, commits or pushes were made.

| Source file | SHA-256 before and after |
| --- | --- |
| README.md | 572e1d83728e49856aca37467be437a2d1c50e36bbfcb8a5924dc67a4c182c64 |
| src/mimi/cli.py | 3433d9d7955de10560722b054096306f0a44cd2ca4293071d2997a1017a0825a |
| src/mimi/extract/__init__.py | ea8d187bcfea8e49ed1009fd0d66c64289ed7d3c6a3bf100ca7c0f4c571e8238 |
| src/mimi/extract/extractor.py | 26fb118b34dafd5599fc57a7f7917ef7c90ce25c7d43a4d799e4c4519d0da23b |
| src/mimi/extract/glossary_sync.py | 7e3b82e1132a34bf79eadf2df32f18b16048d998fd0a7a2cbd2dfd4271cf8057 |
| src/mimi/extract/glossary_v3_candidates.py | f5905d0bc94fa1a23b9d5fb60c2450945b21424e12dfbdbf58537198ae11f0ee |
| src/mimi/extract/relations.py | b916bd63cae77d76f4e61222f01a0e449fe4898724509409aa30bdaf737de7cb |
| src/mimi/runner/pipeline.py | 97ef5091d80dd5179cf0f0db50759a5784ec6c2ba4fe76f5b149de78649212ef |
| tests/test_glossary_profile_and_readonly.py | 1697bf6fd7ee7ec4c96807d09de6262d9fe7ffb285e85f7a11b36e2ffc1410f5 |
| tests/test_glossary_v3_extract_and_candidates.py | 36d293a79602ac1bf5bd44e2d6842017c72c345c01dd0325ff2f296b45e160c1 |

| Source reports file | SHA-256 before and after |
| --- | --- |
| audit_report.json | 1e6853535d44aed9f419144887113ecad7d8f3ee3fac59b5af1d16a8824b713c |
| audit_report.md | bf9c04564fac456148246ad2e51e209705af61680bfc56c9624ce4cfe8e8448e |
| quarantined_non_jp.json | b1ab46966dd1d934f7882303af9b83db15d248c82736ebf7210a09bc83749ce8 |
| quarantined_non_jp.md | 3515e4ece396ed9ae2c60a0d8fac81803fc0219e981e2d60539193468d997597 |

