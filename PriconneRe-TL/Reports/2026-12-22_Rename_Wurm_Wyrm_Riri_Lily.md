# Wurm to Wyrm and Riri to Lily Rename Verification

**Status: COMPLETE.** The source changes were committed and pushed from an isolated worktree after all five prescribed validation gates passed. `docs/glossary/conformance_vectors.json` was not changed.

## Source Change

- Base: `4138fa240ba509d5d7ef4252053a40d3521afe84`; glossary blob precheck: `848270fd6da894292dbfdbe37dd9132107e2986f`.
- Database precheck: `D:\A\Glossary\master_cdb_derived.db` existed.
- Branch: `fix/rename-wurm-wyrm-riri-lily`
- Commit: `663d98c58725bacb91c3bbbbdd2aeaf4d60bfe79` (`fix(tl,glossary): rename Wurm to Wyrm and Riri to Lily`)
- Files changed: 120 (117 Text files, glossary, unit names, and birthday metadata).
- Text replacement counts: 408 `Wurm` → `Wyrm`, 598 `Riri` → `Lily`, and 1 `Lili` → `Lily`. Counts include the approved birthday header and Arc 3 line 39. Birthday metadata also changed one `Wurm` and one `Riri`; eight `リリ` unit-name primary forms now use `Lily`.
- Canonical glossary entries were updated for `ヴルム`, `リリ`, and `莉々`; the `avoid` guards retain `Wurm`, `Riri`, and `Lili` as applicable. Existing `voice_id` keys and values were kept unchanged.
- The temporary worktree and external scratch script were removed after the push. The source checkout was not modified; its observed 133 pre-existing status entries were unchanged before and after cleanup.

## Verification Results

| Gate | Result | Exact output |
|---|---|---|
| `python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db` | PASS | `Validation PASSED: 437 entries, 163 voices, 10 honorific slots, DB checked (master_cdb_derived.db).` |
| `python tools/glossary/validate_glossary_history.py --base <base_json> --candidate docs/glossary/glossary.json` | PASS, 3 review findings | `REVIEW: ID 1005 identity-sensitive fields changed (en); review continuity; spelling changes may be legitimate.`; same review for IDs 1006 and 1152; `Published ID continuity check passed (3 review finding(s)); not proof of identity equivalence or pre-baseline history.` |
| `python -m unittest discover -s tools/glossary -p "test_*.py" -v` | PASS | `Ran 72 tests in 3.301s` / `OK (skipped=1)`. The one skipped test documents 19 non-reference expectations as specification-only. |
| `python -m unittest discover -s .github/scripts -p "test_*.py" -v` | PASS | `Ran 22 tests in 2.593s` / `OK`. |
| Post-edit whole-word residual scan of glossary and Text files | PASS | 10 expected hits; 0 unexpected hits. See residual list below. |

## Residuals and Reviewed Edges

| Location or case | Result |
|---|---|
| Glossary `avoid` entries | Retained `Lili` and `Riri` for IDs 1005/1152 and `Wurm` for ID 1006 as spelling guards. |
| Glossary `voice_id` | Retained `riri` and `wurm` values in both glossary entries and voice records. |
| `src/BepInEx/Translation/en/Text/Event/76/76_3.txt:78` | Preserved the unkeyed note `extra riri dialogue from somewhere` because it has no Japanese source line to verify. |
| `Ririel`, `Ritoriri`, and `Kururirin` | Whole-word matching left these names unchanged. |
| `Item/Equipment.txt`: `Supreme LightWurm Sword`, `ScarletWurm's Flame Ring` | Preserved the dragon-item wording; these are not references to character ヴルム. |
| `Item/Equipment.txt`: `聖光のリリープレート=Holy Light's Riri Plate` | Updated to `Holy Light's Lily Plate`; the Japanese key contains リリー. |
| Event 76 stutters | Changed complete `Riri-chan` tokens to `Lily-chan`; kept partial `R-cha...` / `R-...` stutters intact. |
| `Story/3_/Arc 3 Chapter 12/Arc3Chapter12Part1.txt:39` | Updated `Riri-san` to `Lily-san` under the explicitly approved cross-key exception. |
| `Story/Character/Wurm/Wyrm.txt` | Updated Wurm references on the `撫瑠無` alias lines after review in Wurm's character story; directory and file names remain unchanged. |
| Unit and birthday metadata | `Lily`/`Wyrm` are primary names; legacy search aliases remain after the primary spelling. The verified `Riri Tokugawa Birthday 2025` header now reads `Lily Tokugawa Birthday 2025`. |
| Scope check | `docs/glossary/conformance_vectors.json` remains untouched; no tests, schemas, contracts, audit logs, binaries, or paths were modified. |

The source branch is pushed. No pull request was opened or merged.
