# Windows UnityPy real asset verification

**Date:** 2026-12-26  
**Repo:** `D:\Misora-Editor` at `bc064248a3daf9fddd31206830be6dfd473ef36f`  
**Runtime:** Windows Python 3.12.10, UnityPy 1.25.0. Ran `py -3.12 -B` with `PYTHONDONTWRITEBYTECODE=1`.

All bundle edits/saves, DB reads, CLI work, and packet output used copies in `tempfile.TemporaryDirectory()`. UnityPy extraction temp paths were directed there. No repository or original asset was opened for writing. Repository status was clean before and after, HEAD stayed pinned, and `.pyc` count was 106 before and after (zero new files).

The requested gacha/love 1810 files were not found in local CDN, project, or reference files. Local CDN equivalents 1001 were used. ADV and movie samples matched the audit targets.

| Sample | Source | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| ADV 5012006 | `D:\CDN\a\storydata\assetbundle\5012006.unity3d` | 13,748 | `27eafd085ac460a6fbc40e43890699c82b1f38456a1e50028c63a39c8f544a82` |
| Movie 501200601 | `D:\CDN\a\storydata\assetbundle\storydata_movie_501200601.unity3d` | 2,403 | `846fd17127e2e558926f2f59831812e9a956eb59e43c4781ff239f93bd17916b` |
| Gacha 1001 | `D:\CDN\a\lipsyncothers\assetbundle\lipsyncothers_lipsync_gacha_1001.unity3d` | 2,305 | `d11a232d67a1e2e5611c20d1a66d966db17d7ad47db71840e5da1f39b73ee596` |
| Love 1001 | `D:\CDN\a\lipsyncothers\assetbundle\lipsyncothers_lipsync_love_1001.unity3d` | 5,045 | `aa508aefa2354ef887d6dcac48599ce99a3999f122799d5a5aa2fd55544c0f71` |

## UnityPy and PA-04 results

- **ADV:** 68 boxes, 1,103 records. `repr(doc.break_char)` was `'\\n'`. Print/tag args contained 0 real LF, 60 literal backslash-n, and 0 CR. AUD-12's convention is confirmed as literal backslash-n for this sample. No-op `inject_box(0, None, doc.boxes[0].clean_text)` serialized byte-identically to the original 35,026-byte document binary. Real edit/save/reopen succeeded; output bundle 13,850 bytes.
- **PA-04 ADV unwind:** Inserted after box 0, saved (13,867-byte bundle), reopened, registered by SHA-256 `ac85fddf7d4f74713e0607098938fa6de52e5f0b39e11f1964db813be9e4f295`, restored one artificial box, then deleted it. Final document binary matched original (35,026 bytes), SHA-256 `2b82b50af96c36673cf0de1923bfba157dece35257ed87af749cb2628f07cf6e`.
- **Movie:** 18 cues. Edited row 0, saved (2,436 bytes), reopened with text intact. All untouched cues retained exact 4-byte IEEE-754 timing values.
- **Gacha 1001:** CLI (`require_japanese=True`) and desktop (`False`) inspections both gave 1 box/total, 0 placeholders, 0 disabled, 1 Japanese line, and one literal backslash-n. Edit/save/reopen passed; output 2,340 bytes.
- **Love 1001:** Both inspection modes gave 17 boxes/total, 0 placeholders, 0 disabled, 17 Japanese lines, and 17 literal backslash-n sequences. Edit/save/reopen passed; output 5,080 bytes.

No bundle load, save, reopen, or unwind failed. UnityPy warned that bundle metadata had no valid Unity version and used fallback `6000.0.58f2`. No corruption was observed.

Cross-bundle `core.bundle_import.extract_bundle_import_payload` succeeded: ADV 68 boxes, movie_subtitle 18, gacha 1, love 17. `gc.garbage` was zero before and after every extraction.

## Glossary v4, packets, and scans

Auto-discovery found no configured glossary. Used scratch copy of local native v4 data at `C:\[Gacha]\PriconneRe-TL\docs\glossary`. Across all four bundles: 0 `[color=...]` tags, 0 XU003 leaks, 0 NGUI mask/unmask mismatches, 0 invalid source/masked ruby checks, 0 numeric ADV title/subtitle/summary META arguments. Glossary masking/source restoration round-tripped every field; all fields passed integrity restoration.

| Asset | Fields | Glossary tokens | Integrity pass | Packet addresses / lines |
| --- | ---: | ---: | ---: | ---: |
| ADV 5012006 | 364 | 59 | 364 | 340 / 342 |
| Movie 501200601 | 18 | 3 | 18 | 18 / 18 |
| Gacha 1001 | 1 | 1 | 1 | 1 / 2 |
| Love 1001 | 17 | 17 | 17 | 17 / 51 |

## Database and CLI

Both local DBs were copied to scratch before resolution.

| Database | Bytes | SHA-256 |
| --- | ---: | --- |
| `D:\Kyouka-Asset-Explorer-Beta\master.db` | 52,756,480 | `63e814c87a842bfd940687f965fc962f0a018e867113c8a410978d039f3c288e` |
| `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | 19,812,352 | `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d` |

Resolution using `master.db` failed closed:

```text
Traceback (most recent call last):
  File "<stdin>", line 22, in <module>
  File "D:\Misora-Editor\core\glossary_v4\units.py", line 118, in resolve
    return _resolve(conn, glossary)
           ^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Misora-Editor\core\glossary_v4\units.py", line 164, in _resolve
    raise ValueError(f"Changed reference {uid}: {name}")
ValueError: Changed reference 106001: Kyaru
```

The derived DB resolved 467 units. With it, `core.story_packet.build` passed on all four bundles. CLI dry-run used `py -3.12 -B -m core.story_workflow new --type adv --ids 5012006 --via agent --no-open`, with CDN, translation, manifest, derived DB, and work directory all in scratch. Exit code 0; one episode; packet at scratch `work/jobs/20261226-c9f2b72049/5012006.packet`. Temporary run files were removed. CLI also emitted UnityPy's fallback warning.

**Result:** Windows real-sample UnityPy and PA-04 checks passed. AUD-12 is confirmed for the sampled ADV; AUD-22's color-tag scan found none. Glossary packet construction and CLI dry-run passed with `master_cdb_derived.db`. The separate `master.db` resolution is blocked by the changed reference above. The requested 1810 gacha/love files were unavailable, so those results use local 1001 equivalents.
