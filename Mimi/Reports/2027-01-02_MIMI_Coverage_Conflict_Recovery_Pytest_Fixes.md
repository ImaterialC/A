# Mimi Coverage Conflict Recovery — 7 Pytest Failures Resolution Report

- **Date:** 2027-01-02
- **Worktree:** `D:\Mimi-coverage-conflict-recovery` (branch `fix/coverage-conflict-recovery`, base `1f41785aa899c8acadca72926ec5aa97fd32085b`, uncommitted)
- **Primary checkout (`D:\Leave-it-to-Mimi`):** untouched
- **Blocker addressed:** [`ImaterialC/A@9ed8d21`](https://github.com/ImaterialC/A/blob/9ed8d21fec2fddc2206156811934ad69254f3d8c/Mimi/Reports/2027-01-02_MIMI_Coverage_Conflict_Recovery_Verification.md)
- **Authoritative Plan:** [Rev 2](../Plans/2027-01-02_MIMI_Overhaul_Coverage_Recovery.md)

## Resolution Summary (7/7 Fixed)

| # | Test | Root Cause & Fix |
|---|---|---|
| 1 | `test_export_routing_and_indexing.py::test_cold_bootstrap_sync_and_orphan_pruning` | **`src/mimi/workpack/materialize.py` (`shared_translations`)**: Minimal `ActiveGlossaryV4` fixtures pass unversioned empty `rule_view_data={"entries": []}` (or `{}`) and had no shared-key donors, yet `GlossaryPlaceholderEngine` was constructed eagerly. Added fail-closed guard skipping `shared_translations` when `rule_view_data` is absent, `{}` or unversioned `{"entries": []}`, plus lazy `GlossaryPlaceholderEngine` construction only when a validated donor candidate exists. Populated or misversioned `rule_view_data` still enforces full v3 `GlossaryPlaceholderEngine` validation. |
| 2 | `test_kyouka_v3_provenance_and_pks.py::test_optional_preservation_and_real_deletion` | Same `shared_translations` fix in `src/mimi/workpack/materialize.py`. |
| 3 | `test_kyouka_v3_provenance_and_pks.py::test_split_skips_preserved_column_but_rejects_stale_survivor` | Same `shared_translations` fix in `src/mimi/workpack/materialize.py`. |
| 4 | `test_slice3_five_class_safety_and_lexicon.py::test_dispatch_expanded_alias_blocks_deferral` | **`src/mimi/workpack/materialize.py` (`MaterializationContext.__init__`)**: When `enemy_skill_slots` is absent/empty or template expansion fails on a `{0}` / `{disp_order=N}` `skill_data.description` row, `self.expanded` became empty and weakened alias-collision deferral protection. Restored safe `"１２３４"` fallback expansion (covering both `{disp_order=N}`-prefixed and stripped variants, including `{disp_order=N}`-only UBs) when mapped slots do not produce concrete expansions, while preserving mapped slot (`1..10+`) and `{disp_order=N}` expansions when present. |
| 5 | `test_boss_desc_alignment.py::test_enemy_skill_routing_and_expansion` | **`src/mimi/xuat/exporter.py` (`expand_enemy_skill_slot_placeholders`, `_strip_display_order`, `build_export_plans`)**: Moving the strict standalone line-0 header check (`【スキル{0}】` / `[Skill {0}]` before `\n`) into `expand_enemy_skill_slot_placeholders` and returning `[]` on error broke the helper's pre-existing contract (tested by both `test_boss_desc_alignment.py` and `test_slice4_boss_decomposition.py`'s `bad_en` assertions). Restored `[(export_jp, raw_en)]` raw-template fallback on all `expand_enemy_skill_slot_placeholders` error paths and enforced the stripped line-0 header guard cleanly at the `build_export_plans` exporter boundary. `test_boss_desc_alignment.py` passes untouched. |
| 6 | `test_slice4_boss_decomposition.py::test_expand_enemy_skill_slots_strict_mapping` | **Two distinct causes:** (a) `bad_en = "[Skill 1]\nEffect text"` failed because `expand_enemy_skill_slot_placeholders` returned `[]` instead of `[(jp, bad_en)]` — fixed in `src/mimi/xuat/exporter.py`; (b) `["main_skill_9"]` in the invalid-slots assertion was intentionally superseded by Plan Rev 2 Pillar 1 (positive slots `1..10+`). Updated the test to verify `main_skill_9` expands cleanly and test `["main_skill_0"]` as invalid. |
| 7 | `test_remote_rescue_and_guards.py::test_splitter_packs_untranslated_shared_key_despite_reviewed_sibling` | **Intentionally superseded by Plan Rev 2 Pillar 3:** `e_unit` (`unit_data.unit_name`, `"キャル"`, `REVIEWED` `"Kyaru"`) and `e_quiz` (`asm_4_choice_data.choice_1`, `"キャル"`, `UNTRANSLATED`) share one literal XUAT key (`effective_ksha`) and are genuinely compatible (`e_quiz` passes all 7 `validate_translation` gates in its own `Minigames_Quiz` context). Unlike the pre-Slice-3 silent skip, `splitter.py` now writes a validated `REVIEWED` (`origin="shared_key_sync"`) row for `e_quiz` at 0 tokens and packs only `e_new`. Updated the test assertions to expect `entries_packed == 1`, `packed_ids == {"e_new"}`, and `e_quiz` synced as `("Kyaru", "REVIEWED", "shared_key_sync")`. |

## Verification Run

- `PYTHONDONTWRITEBYTECODE=1 py -3.12 -m py_compile src/mimi/workpack/materialize.py src/mimi/xuat/exporter.py tests/test_slice4_boss_decomposition.py tests/test_remote_rescue_and_guards.py` — **PASS**
- `PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS="-p no:cacheprovider" py -3.12 -m pytest -q -ra --tb=short tests/test_boss_desc_alignment.py tests/test_export_routing_and_indexing.py tests/test_kyouka_v3_provenance_and_pks.py tests/test_remote_rescue_and_guards.py tests/test_slice3_five_class_safety_and_lexicon.py tests/test_slice4_boss_decomposition.py` — **`122 passed in 7.72s`**
- `git diff --check` on `D:\Mimi-coverage-conflict-recovery` — **clean**
- Invariants verified: `src/mimi/ops/protocol.py` untouched (zero `mimi.*` imports), `SCHEMA_VERSION = "2"`, `D:\Leave-it-to-Mimi` and all live DB/TL files untouched.

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: src/mimi/workpack/materialize.py (MaterializationContext.__init__, shared_translations), src/mimi/xuat/exporter.py (_strip_display_order, expand_enemy_skill_slot_placeholders, build_export_plans), tests/test_slice4_boss_decomposition.py (test_expand_enemy_skill_slots_strict_mapping), tests/test_remote_rescue_and_guards.py (test_splitter_packs_untranslated_shared_key_despite_reviewed_sibling)
- Test Focus: full 523-test pytest suite, ruff check on all touched files, new Plan Rev 2 regression tests (slots 1..10+, {disp_order=N} header enforcement at build_export_plans boundary, shared_translations empty vs misversioned rule_view_data, MaterializationContext.expanded fallback with and without {disp_order=N}, cross-wave shared_key_sync)
- Remaining Chores: run full pytest suite, ruff, disposable live-DB dry-run smoke check, add focused regression tests, commit/push/merge fix/coverage-conflict-recovery
```
