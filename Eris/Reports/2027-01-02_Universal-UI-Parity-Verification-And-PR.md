# Universal UI parity — fresh DB verification

**Blocked for Eris delivery.** Escalate to Smart Agent. No Eris commit, push or PR was made.

## Scope and results

- Eris branch `feat/universal-ui-wrap-sizing-detail-parity`, working HEAD `62e996441868258ea098aa10af11df9167be9d1c`; exactly the 14 scoped files remain modified and nothing is staged. The referenced `6878d59a` object was not available locally.
- Fresh `--fetch-master-db --fetch-font-donors` build succeeded using the default Expugn URL. DB SHA-256 `cde13af0a75f0edbc79eb8c2d03d0a4b7deabe7b9501ca7e147d664813d304c9`. The upstream last DB change was [5927c9f](https://github.com/Expugn/priconne-database/commit/5927c9f408f0d118a198f88bff459ee2eed2aa00). TruthVersion 10072000 was not independently verified.
- Build counts were master 190352, UI 136341, stories 2603, story dictionary 124117, fonts 2, bundles 345 and tex2d 16842. `validate-pack --verify-font-objects` passed.
- Live PC `master.mdb` was absent at the specified path. No live comparison was possible.

## SQLite evidence

Read-only scan of all 1013 fresh DB tables. Column index below is the physical SQLite index. The column name is the physical SQLite identifier. Counts are matching rows for each requested substring.

| Table | Index | Column name | `{disp_order=` | `前から敵２体に魔法ダメージ` | `前から敵１体に物理／魔法ダメージ` |
|---|---:|---|---:|---:|---:|
| enemy_comment_override | 1 | 09034af9f938f41a2b57604b8c85735124d66002076d1572f0760874908e9a7a | 0 | 8 | 7 |
| skill_data | 28 | c3dc38a23a694e31c05329a6b8aa36448e800eafe238375c9640d9b84c222333 | 8 | 1 | 1 |
| unit_enemy_data | 11 | 59f12e776589a9901836f3941ee38f274da96dc9238b15608d0c8818d8143b6e | 0 | 11 | 19 |
| Live PC master.mdb | — | absent | — | — | — |

The physical `skill_data` table is `v1_febe932bb349508650ebbbb4753688afc44fa28ad0741dc22c97018cc4d881eb`. Its physical column 28 resolves to logical column 46, so the physical index alone is not an extraction error.

## Pack comparison and blocker

`master_deobfuscator.extract()` returned 3030 skill rows, 2979 with logical column 46, 8 with `{disp_order=` and 59 with `【スキル{0}】`. In the rebuilt core ZIP all 59 template rows contain `[Skill {0}]`. Six of eight source prefixes survive. Two translated Union Burst rows lose `{disp_order=1}` in the output.

| Row | SQLite logical column and sample | Rebuilt column 46 |
|---|---|---|
| 3025021 | 46, `{disp_order=1}【ユニオンバースト】` | Begins `[Union Burst]`, prefix absent |
| 3259001 | 46, `{disp_order=1}【ユニオンバースト】` | Begins `[Union Burst]`, prefix absent |
| 3259002 | 46, `{disp_order=2}【スキル{0}】・前から敵２体に魔法ダメージ` | Begins `{disp_order=2}[Skill {0}]` |
| 3259005 | 46, `{disp_order=3}【スキル{0}】・前から敵１体に物理／魔法ダメージ` | Begins `{disp_order=3}[Skill {0}]` |

The missing prefixes on 3025021 and 3259001 are the output defect. Inspect the direct-lookup return in `_lookup_boss_skill` in `compiler/eris_compiler/builders/master.py`, which can return before the prefix-preserving fallback. No source changes were made.

`ui_paths.json["*"]["データ連携"]` equals `Data Link`. Column 19 is absent from both `skill_action` and `labyrinth_skill_action_replace`. Composite font SHA-256s match coverage metadata.

- `font_base.unity3d` `cfe62b249f28c598da8a7e88cf4a3a0b89980fc54d4203c5aae434249d8121f9`
- `font_nunitoextrabold.unity3d` `80815643f0b26f0428400dfe58f5ba7d3a4db3cfee927043c3464dba55aff68d`

The failure gate stopped delivery before pytest, staging, commit, push or PR creation. No CI polling or MuMu access occurred. The build and pack remain in the requested external artifact directory.

## Follow-up verification — prefix fix and delivery stopped

Astra's prefix normalization is present in the Eris working tree, and one direct-hit Union Burst regression test was added in `compiler/tests/test_packager_and_validate.py`. The direct-hit assertion passed, confirming the emitted value begins `{disp_order=1}[Union Burst]` exactly once.

The compiler suite did not pass. The added prefix-only assertion failed because the builder emitted `{disp_order=2}[Union Burst]` for the separate prefix-only row. This exposed a fixture collision with the shared Union Burst lookup path and means the requested rejection assertion is not yet satisfied. Result: **1 failed, 51 passed, 2 skipped**. Stop condition applied. No fresh rebuild, Eris staging, commit, push, or PR was performed. Previous validated pack remains at `D:\Eris-Artifacts\universal-ui-parity-smoke\pack`, but does not include this follow-up test or constitute final verification. Local CMake, CTest, and Clang++ were absent from PATH.

## Final verification and delivery

Final verification passed. The [Eris PR #41](https://github.com/ImaterialC/Eris/pull/41) targets `main` at head `1a5d460a96ee7085fd7c7f7bafc22ab6ae3776dd`. The commit contains exactly the 14 scoped files.

- The regression uses distinct keys for the direct Union Burst hit and the prefix-only rejection. Compiler pytest reported **52 passed, 2 skipped**.
- The pack rebuilt against the cached database with SHA-256 `cde13af0a75f0edbc79eb8c2d03d0a4b7deabe7b9501ca7e147d664813d304c9`. The build emitted 190352 master entries, 136341 UI entries, and two fonts. `validate-pack --verify-font-objects` passed.
- The core ZIP preserved **8/8** exact display-order prefixes and translated **59/59** skill templates to `[Skill {0}]`. Rows 3025021 and 3259001 start with `{disp_order=1}[Union Burst]`. Rows 3259002 and 3259005 start with `{disp_order=2}[Skill {0}]` and `{disp_order=3}[Skill {0}]`, respectively.
- `ui_paths.json["*"]["データ連携"]` equals `Data Link`. Column 19 is absent from both `skill_action` and `labyrinth_skill_action_replace`.
- Both composite-v1 font bundle hashes match coverage metadata. `font_base.unity3d` matches `cfe62b249f28c598da8a7e88cf4a3a0b89980fc54d4203c5aae434249d8121f9`. `font_nunitoextrabold.unity3d` matches `80815643f0b26f0428400dfe58f5ba7d3a4db3cfee927043c3464dba55aff68d`.
- The scoped whitespace check passed. Local C++ and CTest checks were skipped per scope. Hosted Runtime CI remains unverified. MuMu #0 QA remains pending, with the pack retained at `D:\Eris-Artifacts\universal-ui-parity-smoke\pack`.
