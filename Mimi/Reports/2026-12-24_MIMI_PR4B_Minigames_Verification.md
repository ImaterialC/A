# MIMI PR 4B Minigames Verification

## Result

**Incomplete — source push withheld.** The requested live preflight produced 52 active rules out of 53 configured, with zero disabled. `bsm_parts_bonus_hp` had no translated group-1 dictionary coverage and was deliberately retained as literals. The supplied 2023 Global EN and JP databases contain neither `bsm_parts` nor `bsm_parts_bonus`. No production-logic failure or .NET compilation failure was observed. No source commit, push, or PR was created.

Source branch `feat/kyouka-v3-minigames-p4b`, HEAD and base `ff0382e274f7c9a77c30ee725bdee5124fef6db2`. Staged candidate tree `c95dde208fe612af4cee6e0171261472391a6773`. The pre-existing `config/default_config.json` modification remains unstaged.

## Disposable live workflow

All live inputs were copied into Python temporary directories. Extraction processed 342 extractable tables. The 3 relation-only tables bring the configured total to 345 of 380 source tables. All configured tables were present. The remaining 35 comprise 26 bytecode scripts and 9 permanent exclusions. Context parity was 490/490 in the regression tests.

| Measure | Result |
|---|---|
| Extracted entries | 200,796 |
| Quarantined | 2,518 |
| Quarantine reasons | 1,209 numeric/punctuation, 323 ASCII blood type, 44 dummy, 538 non-JP ASCII, 404 single-character quiz choices |
| Materialized unit / shadow names | 1,111 / 5,879 |
| Global PK candidates / imported / propagated siblings | 34,464 / 31,139 / 30,940 |
| Global `srt_panel.detail_text` imports | 0 |
| Global quality / technical skips | 145 / 54 |
| Configured enabled / disabled rules | 53/53 / 0 |
| Live preflight active / disabled / covered entry IDs | 52 / 0 / 12,971 |
| .NET PowerShell compile | 53/53 configured patterns, 42/42 emitted template patterns |

A separate reference preflight included the 17 distinct Japanese `bsm_parts.name` source keys as hypothetical dictionary coverage. It yielded 53 active, 0 disabled and 14,427 covered entry IDs, including 1,092 HP and 455 ATK rows. This reference result does not establish that those names have live translations. Live preflight covered 91 ATK rows and no HP rows.

| Staged export | No rules | All configured rules |
|---|---:|---:|
| Files | 400 | 400 |
| Entries | 17,713 | 15,645 |
| `Minigames.txt` entries | 174 | 173 |
| `Minigames_Quiz.txt` entries | 4 | 4 |
| `Z_Shared.txt` entries | 16 | 68 |
| Codec skips / conflicts / duplicate section headers | 0 / 0 / 0 | 0 / 0 / 0 |

Effective-map comparison found 17,671 to 15,551 literal keys, 2,120 covered by regex, 0 removed, 0 effective value changes and 0 blocked managed regexes. Coverage was complete for the staged files.

## Checks

- Scoped `py -3.12 -m ruff check --no-cache` on 9 changed Python files passed.
- `git diff --cached --check ff0382e274f7c9a77c30ee725bdee5124fef6db2` passed.
- The first full pytest run in the working tree produced 131 passed, 6 failed and 2 errors. The preserved local default configuration includes protected newline fields and triggers the existing BossDescFixup guard.
- The final publishable candidate was tested in a temporary archive of HEAD with the 11 staged changes overlaid and the committed default configuration. `py -3.12 -m pytest -q --tb=short --ignore=tests/archive` passed 140 tests. The environment used `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1` and `PYTEST_ADDOPTS=-p no:cacheprovider`.

Before and after SHA-256 fingerprints matched for all requested read-only inputs and protected paths.

- `C:\[Gacha]\PriconneRe-TL\docs\glossary` — `c5f588ab3629843e251fddd5bb6b598a96e1783cd050fe6475a3063faaa27446` (14 files)
- `D:\Kyouka-Asset-Explorer-Beta\cdb_master_provenance.json` — `21cd53a84c944701907acba433705a0c8ecb59a663e385f73d89bf0c7a3adf96`
- `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` — `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d`
- `D:\Leave-it-to-Mimi\GlobalMasterData\20230220\redive_jp_mask10025900_CB36.db` — `3cd222f0da1391763c2dc004cddf811c27a63ec37f40964f837ca3995fa6eed2`
- `D:\Leave-it-to-Mimi\GlobalMasterData\20230330\redive_en_mask.db` — `03e0d86a288459cbedf5e1bd2dd8b521d8d4aaeeff9035670b2ce1a63f4b3b35`
- `D:\Leave-it-to-Mimi\config\default_config.json` — `c74ea62dfd371bf7a05193c0fd61930b084d00c71b7eeb936a37f2c2a5fe5afa`
- `D:\Leave-it-to-Mimi\data\mimi.db` — `0a9da6e99146a19b258802ddd6f86b2904baa7154118e544b2859c0cac21f29c`
- `D:\Leave-it-to-Mimi\out\xuat` — `580cf6ab73eda845ff4e6f141f3e17f2fba48fb4d8aac444d1c96ef481e658f8` (399 files)
- `D:\Leave-it-to-Mimi\reports` — `de082d005325eca8473bcb176d363ca12131627a03994d92889a403090ff8bb9` (12 files)

## Remaining decision

The live 53-active expectation requires translated name keys for the HP rule. The reference preflight demonstrates the intended rule behavior with source-name coverage, while the supplied live import demonstrates safe literal fallback. Confirm which gate is required before committing and pushing the staged source candidate. No source changes outside the requested test updates were made during verification.
