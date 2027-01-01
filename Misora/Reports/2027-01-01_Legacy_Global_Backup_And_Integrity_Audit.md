# Legacy Global backup and integrity audit

1 January 2027 · Misora v1.6.10 [857db57e](https://github.com/ImaterialC/Misora-Editor/tree/857db57eb47d66fdb27def8f5c0ef5202f9d60bf) · PriconneRe-TL working files on master at `cea4d93f` · JP manifest `10072000`

**Keep the Android archive as the preferred local Global reference.** Its 2,492 files match every installed top-level `Legacy_Global` file byte for byte. All decoded and matched their embedded asset names. No official Global manifest or trusted publisher digest was available in the supplied evidence, so publisher authenticity remains unverified. The three backups differ. No consolidation, deletion, CDN repair, restore or edit was performed.

## Backup comparison

All three `src` archives contain the same 2,367 ADV and 125 movie names. Comparison ignored the enclosing directory prefix. All members passed archive CRC checks. Unity decoding exposed a separate issue inside two archives.

| Archive | Unpacked bytes | Different from installed | Unity targets decoded |
|---|---:|---:|---:|
| `[02032026][android]RedirectedResources_android.rar` | 19,975,171 | 0 | 2,492 |
| `[3262025]RedirectedRes.7z` | 19,974,877 | 17 | 2,481 |
| `RedirectedRes.rar` | 19,974,580 | 22 | 2,481 |

**2,470 identical across all three.** The 7z and RAR differ at six names. Mimi's `GlobalRedirectedRes.rar` is an exact copy of `RedirectedRes.rar`, including the failures. The Android set has a consistent UnityFS v6 header with `2018.4.36f1`. That is supporting evidence only.

### All 22 differing names

Use `storydata_<ID>.unity3d`. The rows are disjoint.

| IDs | Finding |
|---|---|
| `0000314`, `2004005`, `2004010`, `2005004`, `2006001`, `2006003`, `2006005`, `2006007`, `movie_200400501`, `movie_200400581`, `movie_200600201` | Both older copies fail LZ4 decoding. The declared UnityFS size is 1–8 bytes shorter than the member. Android and installed copies decode successfully. |
| `0000313`, `1042001` | Both older copies contain Japanese text and different layouts. For 1042001 the raw script matches current JP exactly. For 0000313 the older scripts match each other but differ from current JP. Android has English text. |
| `2010008` | RAR has the current JP script. Android and 7z have the same English version. |
| `1097001`–`1097004`, `2006002`, `2006004`, `2006006`, `movie_200600601` | Different bundle bytes with matching decoded objects and script or subtitle content. Android and 7z agree on the four 1097 IDs. The two older packages agree on the other four. |

## Why Check Integrity flagged the installed files

Replayed the local per-file checks against the pasted menu. All 2,756 flagged paths matched. Six additional Global files did not appear in the menu. The 88 other rows belong to Auto and Manual. The pasted menu separately offers 87 Revert Auto-Wrap candidates.

| Installed family | CORRUPT | REPAIRABLE | DUPLICATE_CONFLICT | OK |
|---|---:|---:|---:|---:|
| ADV | 2,083 | 278 | 0 | 6 |
| Movie | 2 | 123 | 0 | 0 |
| LipSync | 2 | 172 | 96 | 0 |
| **Total** | **2,087** | **573** | **96** | **6** |

- **2,072 layout mismatches** account for 2,068 ADV, two movies and two LipSync files. ADV record counts differed in 1,844 cases, command sequences differed at equal length in 45, and the remaining 179 differed in arguments after Misora masked recognized translation slots. Four of these ADV files also trigger unclosed italic markup warnings (`1050001`, `1050002`, `1121003`, `2010003`). Review the markup separately. The movies are `movie_200500401` and `movie_503800101`.
- **15 additional ADV files** decoded but failed Misora's layout check with `Malformed TAG`. Both Global and JP contain command 35 with zero arguments. [story_ast.py](https://github.com/ImaterialC/Misora-Editor/blob/857db57e/core/story_ast.py#L49) calls 35 `tag`, while [adv_commands.py](https://github.com/ImaterialC/Misora-Editor/blob/857db57e/core/adv_commands.py#L54) calls it `SHAKE_TEXT` and assigns `TAG` to 7. [The inspector](https://github.com/ImaterialC/Misora-Editor/blob/857db57e/core/installed_bundles.py#L123-L126) requires an argument for its legacy tag label. Affected IDs are `1002009 1008001 1013001 1013002 1013006 1013007 1018001 1047008 1056006 1081001 1083003 3013001 3013003 5002018 7003005`.
- **573 REPAIRABLE** rows differ only in the digest of non-target Unity objects, which includes asset-file names and object IDs. [The verdict rules](https://github.com/ImaterialC/Misora-Editor/blob/857db57e/core/bundle_integrity.py#L283-L331) assess compatibility with the chosen CDN base. [Recovery](https://github.com/ImaterialC/Misora-Editor/blob/857db57e/core/bundle_integrity.py#L609-L636) would rebuild on JP containers. Avoid batch repair when preserving Global originals.
- **Six OK** IDs are `0000701 2000001 2000004 2000006 2000008 5052007`. The JP manifest and local CDN lack `0000701`, so that file had no JP comparison.

## LipSync

Mimi's `Globallipsyncothers.zip` contains 850 readable files. All 850 match `GlobalMasterData/lipsyncothers` byte for byte. The separate `Globallipsyncothers/lipsyncothers` directory contains 587 matching files and lacks 263. The installed tree contains 270 paths covering 222 names.

| Installed folder | Same bytes as ZIP | Different | Interpretation |
|---|---:|---:|---|
| `lipsync_gacha` | 108 | 1 | 1079 has different lines with unchanged non-text fields. |
| `lipsync_love` | 106 | 0 | All match Global. |
| `lipsync_love_Partial` | 7 | 48 | All 48 variants share a name with a full Global file and have different lines. Their non-text TypeTree fields match JP. |

The 96 conflicts represent **48 distinct pairs**, each with two different versions. Preserve both. The seven partial-only IDs are `1023 1028 1030 1032 1033 1048 1049`. The two LipSync files labelled CORRUPT, love 1060 and partial love 1033, match the ZIP exactly. Their layouts differ from JP.

## Verification scope

Windows, Python 3.12.10 with `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -`, 7-Zip 24.09, UnityPy 1.25.0. Ran `7z t -bd -p- <archive>` on all five listed below, then used `7z l -slt -ba` and `7z x -so` in memory. Compared names, CRC32, SHA-256 and raw bytes. Decoded the 2,515 distinct story/movie payloads once per SHA-256. UnityPy reported fallback version 6000.0.58f2 for unspecified versions. Checked installed files with `inspect_file`, `View.differences` and the local status rules. All 2,491 available story/movie and 222 distinct LipSync JP counterparts matched the local manifest hashes. No live client, official Global attestation, full interactive CLI run or automated test suite. No source or data rollback required.

| Archive | SHA-256 |
|---|---|
| Android RAR | `a6afe302a712650e032728669ef9f04c3bef39ae5212a1dfa853e775786e9739` |
| 7z | `7149792bd0bbc8362d9d202f1d87f100e5db3b0962956a1c1ce28948a165a375` |
| RedirectedRes RAR and Mimi copy | `edf6b583dd259c71d3388a072b0ed610aca48471d736ac1439431fb961eee4f2` |
| LipSync ZIP | `f064645ebe84423415d8fdb68ae641a17966269ec9e4d7d9eb387f76ddb114b7` |
