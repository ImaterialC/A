# LipSyncOthers Stage 1 sample census

21 December 2026 · Read-only local sample census

## Scope and method

Parsed `D:\CDN\manifests\10071810\lipsyncothers2_assetmanifest` (2,519 rows), grouped on the `lipsync_<prefix>_` filename family, and compared each row's manifest MD5 against files under `%USERPROFILE%\AppData\LocalLow\Cygames\PrincessConnectReDive\a\`. All 2,519 rows had a local MD5 match. Inspected local cached samples with Python 3.12.10 and UnityPy 1.25.0; set UnityPy's fallback to `6000.0.58f2`. No external TypeTree provider was supplied. No Japanese dialogue strings are reproduced here.

## Family summary

| Family | Total in manifest | Present in cache | Samples inspected | Script identity observed | Japanese `lines` observed | Record fields / observed types | Disabled / empty `lines` | Newline bytes in sampled `lines` |
| --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| `love` | 356 | 356 | 5 | `Elements.LipSyncOthersData`, `Assembly-CSharp` | Yes, 79/79 records | `voice_id:str`, `lines:str`, `time:str`, `is_enable:int`, `face:list[dict]` | 0 / 0 | 79 contain literal `\\n`; 0 contain CR or LF bytes |
| `home` | 357 | 357 | 5 | Same | No, 0/85 | Same | 0 / 0 | 0 literal `\\n`; 0 CR or LF bytes |
| `gacha` | 356 | 356 | 5 | Same | Yes, 5/5 records | Same | 0 / 0 | 5 contain literal `\\n`; 0 contain CR or LF bytes |
| Other prefixes | 1,450 | 1,450 | 10 across `album`, `arenatop`, `speciallose`, `lose`, `rarity`, `storyeventtop`, `caravancoinshop` | Same | No, 0 in these samples | Same | 0 / 0 | 0 literal `\\n`; 0 CR or LF bytes |

Every sampled bundle had 3 Unity objects: one `MonoBehaviour` whose embedded TypeTree was readable, one `MonoScript`, and one `AssetBundle`. No sampled bundle contained a `UnityEngine.TextMesh`. The observed `recordList` entries had exactly the five fields above; no extra or missing fields were seen. `face` had 1–2 elements in `love/1413`; observed elements were dictionaries with `Time:float` and `Skin:str`. The sampled `is_enable` values were enabled (`1`). Duplicate `lines` / `voice_id` record counts were 0 / 0 for `love` and `gacha`; for `home`, duplicate `lines` count was 80 and duplicate `voice_id` count was 0. The other-prefix sample duplicate counts were 18 / 0.

The `love` sample set included `lipsync_love_1413` (4,325 bytes) and four other `love` bundles at distinct sizes (4,735–5,071 bytes). These are sample findings, not a claim that every bundle in each family has the same text behavior. In particular, the 10 `other` samples span several prefixes and do not exhaust the 1,450-row aggregate.

## Execution integrity

The Kyouka checkout's initial and final short status matched: pre-existing changes remained in `src/gui.py`, three GUI test files, and untracked `src/ui/{failed_tab,log_tab,spine_tab}.py`. The checkout stayed on `codex/m-09-4-simple-leaf-tabs` at `e71abdf44bed680ef6e94bd4284c143d5a12dbc2`; remote `main` resolved to the requested `9c82cffcb3c39dbbfc0400885097427b091a2636`. Exact-head GitHub checks for that main SHA were 4/4 successful, and there were no open PRs. `gh pr status` was unavailable because the local GitHub CLI is unauthenticated; public GitHub API reads provided the check and PR state. No source, manifest, or game-cache files were edited, and no temporary census script was retained.
