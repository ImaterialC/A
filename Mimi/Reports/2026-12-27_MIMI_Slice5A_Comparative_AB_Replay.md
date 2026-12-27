# Mimi Slice 5A — comparative A/B replay & empirical measurement

**Result: partial, integrity-gated.** The read-only live miner and disposable materialization replay completed. The requested boss projection did not run: the live reviewed `Enemies.txt` does not match the reviewed-file SHA-256 pinned in the workspace DB. No pilot fields or M-P2-18 candidate classifications are claimed; the safety check was not bypassed.

## Scope and reference

- Source: `ImaterialC/Leave-it-to-Mimi` `main` at `292d2877faaed7b14784dc118098012d309cabe4`; worktree clean before and after.
- Frozen control: [Slice 1 report at `ImaterialC/A@4b68aacbba37fb9ac79c7f8a25f589511ef6d781`](https://github.com/ImaterialC/A/blob/4b68aacbba37fb9ac79c7f8a25f589511ef6d781/Mimi/Reports/2026-12-26_MIMI_Slice1_Miner_Verification.md).
- Comparative policy: current checkout, `standard`, one worker, uncapped ordinary selection, unit-first ordering, separate skill lane. The post-materialization replay used a temp copy of `mimi.db`, a temp glossary copy/cache/config, and a temp copy of `skill_effects/state.json`. All command output and disposable files lived under Python `TemporaryDirectory()`.
- `mine-patterns --json` read its source DBs read-only and wrote stdout only to a temp file. `materialize-names` wrote only to the disposable workspace DB. No JP/EN MasterDB text is included here.

## A/B results

| Metric | Slice 1 frozen control | Current live | After disposable materialize |
|---|---:|---:|---:|
| Physical tables (translation / support / outside) | 380 (342 / 3 / 35) | 380 (342 / 3 / 35) | 380 (342 / 3 / 35) |
| Configured fields | 490 | 490 | 490 |
| Active configured rows | 200,796 | 200,796 | 200,796 |
| Distinct decoded source strings | 74,569 | 74,569 | 74,569 |
| Pending entries / unique keys | 24,357 / 6,664 | 24,370 / 6,670 | 24,370 / 6,670 |
| Deferred representatives | 2,138 | 2,094 | 2,094 |
| Post-deferral ordinary slots | 4,525 | 4,578 | 4,578 |
| Ordinary JP characters | 275,198 | 276,269 | 276,269 |
| Ordinary windows | 201 | 203 | 203 |
| Ordinary serialized wire bytes | 1,169,692 | 1,176,573 | 1,176,573 |
| Oversized ordinary singles | 0 | 0 | 0 |
| Skill pending slots / windows / wire bytes | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

Current live vs frozen: +53 ordinary slots (+1.17%), +1,071 JP characters (+0.39%), +2 windows, and +6,881 wire bytes (+0.59%; **−0.59% saved** versus control). The physical inventory and distinct-string count match. Fresh materialization produced **0** new literals and left the pending slots, windows, and wire bytes unchanged (0% savings). It reported 17,477 literals already current; 5,400 conflict skips, 15,303 protected/existing skips, 3,212 waiting for base, and 12 invalid literal candidates. Counters are materializer classifications, not disjoint totals.

### Runtime and output identity

| Run | Exit | Elapsed | Output |
|---|---:|---:|---|
| Live `mine-patterns --json` (first capture) | 0 | 33.488 s | 112,386,821 bytes; SHA-256 `7eaa0ce5746100d226c98cb703e55b96008d3b42f0901341c1c7692cc4a760e3` |
| Live repeat | 0 | 76.23 s | Identical bytes and SHA-256 |
| Disposable `materialize-names` | 0 | 27.515 s | 34,715 bytes |
| Disposable post-materialization `mine-patterns --json` | 0 | 69.618 s | 112,386,781 bytes; SHA-256 `255d79d5b63edfcd2f1cf250d018b54e13030fc92870a65ada0c11cfcd18d095` |
| Disposable `pilot-boss --details` | 1 | 7.967 s | Blocked by reviewed Enemies-file integrity check |

Peak working set for the first live miner run was 620,892,160 bytes (Windows `PeakWorkingSet64`). Timing varied across successful runs; these are observed measurements, not controlled hardware benchmarks. Live miner input SHA-256: `b1a078ee2c96c6918b3df4bd490eb4ed3b5c9f12558b8336039b2783185240be`; policy SHA-256: `99a991ab959d897d21e542157b7ab26ffcd66b65fb4da18b823d030cfc593b99`. Post-materialization input SHA-256: `8d187a67229f0cd8455e4fec2174312212080b5272db418ab25cad0e506ec7e3`.

### Post-materialization wire composition and cap pressure

The serialized-line byte totals reconcile exactly to 1,176,573 B across 203 ordinary windows.

| Component | Bytes |
|---|---:|
| `rule` | 114,492 |
| `speakers` | 18,749 |
| `glossary` | 16,150 |
| `tok` | 10,661 |
| `sec` | 0 |
| Entry rows | 1,016,521 |
| **Total** | **1,176,573** |

A replay of the admission checks classified the first stopping constraint for each emitted window as: **7,500 wire bytes: 108**; 60-entry limit: 54; 3,500-JP-character limit: 36; speaker limit: 4; natural pack/lane end: 1. Thus wire bytes bind most often (108/203, 53.2%). No ordinary window exceeded the wire cap; no single was oversized.

## Boss pilot and M-P2-18 (blocked)

`pilot-boss --details` stopped before projection with `ValueError: Missing or changed reviewed Enemies file`. The disposable workspace registry marks `0_MasterDB/Enemies.txt` `REVIEWED`, with 2,204 entries and registered SHA-256 `f9e07bf99cb4797652a64f74360725d1cc6f3719bc937bb9bb765a3f0464eb24`; the specified live file SHA-256 is `c95d7907499f4ad5f786ef78b9337c7a26114ccf20bcfc7510115a615280f999` (1,297,250 B). The mismatch is an integrity failure, not evidence that the projection has zero candidates.

Accordingly, the requested `managed_literals`, `representatives`, `retained_parents`, `whole_bytes`, `projected_bytes`, `saved_bytes`, `verified`, `semantic_review_required`, and `conflicting` values are **not available** from this run. The user-specified 587 M-P2-18 candidates were not independently reproduced; trailing-period witness matches, empty-heading counts, wording-difference categories, and pending-parent frequencies are therefore **not measured**. No alternate file or fabricated donor set was substituted.

**Recommendation:** do not tune the caps from this result: the 7,500-byte guard is already the most common binding constraint, while increasing a hard wire ceiling is not supported by this replay. Do not expand witnesses based on the unverified 587 count; first reconcile the reviewed Enemies file through the repository’s normal reviewed-file workflow, then rerun the pilot and aggregate diagnosis. Materialization itself yielded no savings in this snapshot.

## Read-only input integrity audit

Pre-run and post-run SHA-256 values were identical for every specified live input. `-wal`, `-shm`, and `-journal` sidecars were absent before and after for each single-file input. The glossary directory remained a 14-file, 367,571-byte inventory with the same member hashes. The `mine-patterns` glossary-tree fingerprint covers 10 canonical JSON inputs; the full directory manifest below covers all 14 files.

| Live input | Bytes | Pre-run SHA-256 | Post-run SHA-256 | Sidecars |
|---|---:|---|---|---|
| `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | 19,812,352 | `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d` | identical | none |
| `D:\Leave-it-to-Mimi\data\mimi.db` | 381,661,184 | `678d2a5090afe72f8660eb6fc64b25c4ae83a0204b852118ee6d4c1bd4ca5581` | identical | none |
| `D:\Leave-it-to-Mimi\data\skill_effects\state.json` | 9,457,519 | `fe9624778e42f834f2f6537fc9ea2ca134b5666a8c93e1c593769daefe7664d8` | identical | none |
| `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\0_MasterDB\Enemies.txt` | 1,297,250 | `c95d7907499f4ad5f786ef78b9337c7a26114ccf20bcfc7510115a615280f999` | identical | none |
| Glossary miner tree fingerprint (10 canonical JSON inputs) | — | `3220dc93feebaabd58db44c24a9eeb8ee1c05899ee8fc6eac67aed1eab16266e` | identical | n/a |
| Full glossary inventory manifest (14 files) | 367,571 | `82f88fd0504d1329a97add023362a9d0ea58b83cf2dffbab07020400c5c6b74d` | identical | n/a |

Full glossary-member SHA-256 manifest (same before and after):

| File | SHA-256 |
|---|---|
| `characters.json` | `979bea26b6ba6e706f948438e8ae75100081e54514cb5a6ba98d41a819c05084` |
| `conformance_vectors.json` | `c14a72d809b7f075e278fe6105d2504d32be59e0663c0406ef0be5196b569b39` |
| `CONTRACT.md` | `28d1e13c183199798872cc0c8c53931509cad6ab1e6bef2c0375a89905d8ef47` |
| `glossary.schema.json` | `09106a11b560b8fcc802973bbfb9acf5c49b2f7c12e2ca58a01b189c80929e2d` |
| `guilds.json` | `48e12ac42ee170cf03040f06ea4c9f01a82031f3fa7f678543f86b43d81521a4` |
| `honorifics.json` | `dce109010f68cf12812525694dd597da702751e1d19d260b2fe87f26cd439ec9` |
| `locations.json` | `53d71200a38e779e3f2b2d2cb425ce3714285a23b4956b8b499e9e6c76b4` |
| `manifest.json` | `761efc3a1ffc46995653efaeb080a657c6912629e22fbd34e11f71e589f2ad6f` |
| `nicknames.json` | `7d110d55fcab89b05b11140f6cb3ee6c6af0d2d013e4f8f36d16ecb7625308c6` |
| `README.md` | `4609626006d06bdfd98d6e2fc71158e81033baca13d13a154bd738531cf915b4` |
| `rules.json` | `6257f2fdb726f1cea132c9c60672b821ea61ea6a88d27eb4a5620b99aebd68bf` |
| `terms.json` | `540af6e065c1c27f2bbe9aac37d46d6bf1d1c6ef2e83d9b8472a648bac79e5d7` |
| `units.json` | `929743f0e57295616bdab34aba2529edfd6a0fa1fcc0b9ae53c5ce9f8f12cd90` |
| `variants.json` | `575a9fe8c81cc3522b159253251e46d66379265096e3f2f75f4ecd130bc5647b` |

Materializer inputs: `config/pattern_rules.json` SHA-256 `68be5032fdfff1d78ff8f9b1e16f3baa69155e0125cef7a0b4335afc29bb503d`; `config/mimi_lexicon.json` SHA-256 `39212227cfaee42bce01ced1ce7dd6b6b4f168c27e4121ed488b554d7ad26380`.
