# MIMI Coverage Conflict Recovery — Verification Report (STOPPED: 7 Pytest Failures)

- **Date:** 2027-01-02
- **Worktree:** `D:\Mimi-coverage-conflict-recovery`
- **Branch:** `fix/coverage-conflict-recovery`
- **Base commit:** `1f41785aa899c8acadca72926ec5aa97fd32085b`
- **Status:** **BLOCKED / NOT MERGED / NOT PUSHED** (per mismatch rule: genuine production-logic / contract failures in `src/`)
- **Primary checkout (`D:\Leave-it-to-Mimi`):** 100% untouched

## 1. Prechecks

- `git status --short` on `D:\Mimi-coverage-conflict-recovery`: only the 11 expected `src/mimi/` files modified (`493 insertions(+), 65 deletions(-)`).
- `SCHEMA_VERSION`: `"2"` (`src/mimi/db/store.py:15`).
- `src/mimi/ops/protocol.py`: untouched, zero `mimi.*` imports.
- `skill_action_regex`: still opt-in / disabled by default.
- `git diff --check`: clean (0 whitespace errors).
- `ruff check --no-cache` on the 11 changed `src/mimi/` files: 1 trivial `I001` import-sorting nit in `src/mimi/ops/auto_flow.py` (fixed in-place).

## 2. Full Pytest Reproduction Evidence

Command:
```powershell
PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS="-p no:cacheprovider" py -3.12 -m pytest -q -ra --tb=short
```

Result: **`7 failed, 516 passed in 126.58s (0:02:06)`**

| # | Test | Error Summary | Likely Root Cause |
|---|------|---------------|-------------------|
| 1 | `tests/test_boss_desc_alignment.py::test_enemy_skill_routing_and_expansion` | `AssertionError: assert not ['Missing or invalid enemy skill header']` | Enemy skill slot header validation change in `src/mimi/xuat/exporter.py` / `boss_desc.py`. |
| 2 | `tests/test_export_routing_and_indexing.py::test_cold_bootstrap_sync_and_orphan_pruning` | `GlossaryV4Error: [invalid_rule_view] Expected rule_view schema_version == 3, got None` | `src/mimi/workpack/materialize.py:895` (`shared_translations`) calls `GlossaryPlaceholderEngine(glossary.rule_view_data)` without guarding for missing/non-v3 `rule_view_data`. |
| 3 | `tests/test_kyouka_v3_provenance_and_pks.py::test_optional_preservation_and_real_deletion` | `GlossaryV4Error: [invalid_rule_view] Expected rule_view schema_version == 3, got None` | Same unguarded call in `shared_translations` (`materialize.py:895`). |
| 4 | `tests/test_kyouka_v3_provenance_and_pks.py::test_split_skips_preserved_column_but_rejects_stale_survivor` | `GlossaryV4Error: [invalid_rule_view] Expected rule_view schema_version == 3, got None` | Same unguarded call in `shared_translations` (`materialize.py:895`). |
| 5 | `tests/test_remote_rescue_and_guards.py::test_splitter_packs_untranslated_shared_key_despite_reviewed_sibling` | `AssertionError: assert 1 == 2` (`entries_packed=1`) | New cross-wave `shared_translations` auto-fills one of the siblings instead of packing both as expected by the guard test. |
| 6 | `tests/test_slice3_five_class_safety_and_lexicon.py::test_dispatch_expanded_alias_blocks_deferral` | `AssertionError: assert '4df3f97c...' in set()` (`ctx.expanded` empty) | `MaterializationContext` (`materialize.py:332-340`) replaced unconditional `"１２３４"` expansion with `parse_boss_context(row["context_json"]).get("enemy_skill_slots")`, leaving `ctx.expanded` empty when `enemy_skill_slots` is absent. |
| 7 | `tests/test_slice4_boss_decomposition.py::test_expand_enemy_skill_slots_strict_mapping` | `assert warns and pairs == [(jp, en)]` -> `assert ([])` | Strict mapping warning behavior changed in `expand_enemy_skill_slot_placeholders`. |

## 3. Live-Input Parity (Before vs After)

| Path | Before SHA-256 | After SHA-256 | Match |
|------|----------------|---------------|-------|
| `D:\Leave-it-to-Mimi\data\mimi.db` | `3bce43e9cd7cfca88bcfc18d3f33a5bb96f0eb4aae9eb0e2431a6b164bd6f71b` | `3bce43e9cd7cfca88bcfc18d3f33a5bb96f0eb4aae9eb0e2431a6b164bd6f71b` | YES |
| `D:\Kyouka-Asset-Explorer\master_cdb_derived.db` | `50477dfbf71678f3b3b4ddc6ac115336170299c15752ffb1af9c9611a60029ac` | `50477dfbf71678f3b3b4ddc6ac115336170299c15752ffb1af9c9611a60029ac` | YES |

`D:\Leave-it-to-Mimi` `git status --short` (before == after):
```
 M src/mimi/db/schema.sql
 M src/mimi/repair/inventory.py
 M src/mimi/xuat/exporter.py
?? AGENTS.md
```

## 4. Next Action

Fix the 7 failing cases in `D:\Mimi-coverage-conflict-recovery` (`shared_translations` `rule_view_data` guard, `MaterializationContext.expanded` fallback/contract, `expand_enemy_skill_slot_placeholders` header/warning contract, and `test_splitter_packs_untranslated_shared_key_despite_reviewed_sibling` expectation), then re-run disposable smoke, regression tests, `ruff`, and full `pytest` before committing/merging.
