# Daring Tact 1413 dialogue provenance

21 December 2026 · Read-only investigation · JP Windows

**All 11 XUnity.AutoTranslator keys are accounted for by one LipSyncOthers asset.** Kyouka already extracts all 11 through Unity text export. The downloaded bundle set lacked this family. Adding a UnityEngine.TextMesh reader would have recovered none of these records from this asset.

## From manifest to string

The [10071810 lipsyncothers2 manifest](https://prd-priconne-redive.akamaized.net/dl/Resources/10071810/Jpn/AssetBundles/Windows/manifest/lipsyncothers2_assetmanifest) matched the local manifest byte for byte. The master asset manifest lists it at row 29. Of 2,519 entries, 356 have the numeric `lipsyncothers_lipsync_love_*.unity3d` pattern. Only the 1413 sample is verified here for text coverage.

- Row 1476 in both local versions 10071800 and 10071810 identifies `a/lipsyncothers_lipsync_love_1413.unity3d`. The game cache contained a matching file under `%USERPROFILE%\AppData\LocalLow\Cygames\PrincessConnectReDive\a\76033c59a2f164bd4ca4fcc358c9bde54270dbb5`. No bundle download was needed.
- Size and manifest MD5 agree at 4,325 bytes and `2d70dfe64181d8d4af8dcbe783b0a314`. The cached file's SHA-256 is `54692af106b894f4ec4c6bc51b98b5397464fd35502782999b9607e48246fa70`.
- The container entry is `assets/_elementsresources/resources/lipsyncothers/love/lipsync_love_1413.asset`. UnityPy 1.25.0 on Python 3.12 with version fallback `6000.0.58f2` read the embedded TypeTree. The MonoBehaviour is `Elements.LipSyncOthersData` in `Assembly-CSharp`, object `lipsync_love_1413`, Path ID `529806039926934768`, serialized file `CAB-d5a741368488a268b099c3c2919091a9`.
- Each enabled record stores `lines` alongside `voice_id`, `time`, `face` and `is_enable`. Each string contains two literal backslash-n pairs. Appending **one trailing literal `\n`** to the stored value gives a unique exact match to one supplied Japanese key, including spacing and punctuation. No other normalization was used. The supplied order matches the first 11 keys of PriconneRe-TL's `Home Screen/DaringTact_HS.txt`. Two three-part groups run in reverse record order.

| Record index in `recordList` | Voice ID | Capture number |
| ---: | ---: | ---: |
| 0 | 141300101 | 1 |
| 1 | 141300201 | 2 |
| 2 | 141300301 | 5 |
| 3 | 141300302 | 4 |
| 4 | 141300303 | 3 |
| 5 | 141300401 | 6 |
| 6 | 141300501 | 7 |
| 7 | 141300601 | 8 |
| 8 | 141300701 | 11 |
| 9 | 141300702 | 10 |
| 10 | 141300703 | 9 |

## What Kyouka recovers

Reference [main dad75a98, v1.0.130](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/dad75a98b11ceef01cb6f0d6555fed012b85bfec). Research ran from an existing checkout at `e71abdf4`. The inspected extraction, export and CLI files matched the reference. Existing work was left untouched.

1. [Bundle inspection](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/asset_bundle.py#L538-L568) read the actual cache file directly. Both default and corpus bounds returned a complete scan, one parsed script, zero unparsed scripts, zero Story assets and 11 Japanese fields.
2. [Unity text export](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/unity_text_export.py#L1443-L1476) reported three objects, 11 entries and complete status. All 11 `unity_monobehaviour` rows matched the original values at `recordList[0].lines` through `recordList[10].lines`. The probe presented the real bytes under their manifest basename in memory and intercepted rows before staging. No external TypeTree, CLI run or disk export was used. The CLI rejects the extensionless cache filename directly.
3. [Ordinary structured conversion](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/dad75a98b11ceef01cb6f0d6555fed012b85bfec/src/monobehaviour_extractors.py#L1624-L1641) has no matching LipSyncOthers handler. Generic text export retains the object, script and indexed field path but omits sibling voice IDs and timing.

For a targeted acquisition, select CDN `a/`, regex mode, manifest `^lipsyncothers2_assetmanifest$`, AssetBundle filter `^lipsyncothers_lipsync_love_1413\.unity3d$`, empty File Filter and All content. Preview one raw bundle. With that normally named download, the existing command from the Kyouka root is

```powershell
py -3.12 kyouka_asset_explorer.py --export-unity-text "<output>\a\lipsyncothers\assetbundle\lipsyncothers_lipsync_love_1413.unity3d" --export-dir "<new-export-directory>" --export-format csv
```

**Recommendation.** Use the existing exporter for Japanese text. A narrow discovery preset would help users locate this family. If voice alignment is needed, preserve sibling metadata in optional export context after checking additional samples. Keep the source string unchanged. The trailing escape belongs in capture matching.

## Scope of the evidence

The downloaded CDN corpus lacked LipsyncOthers bundles. New payload searches across 21,121 downloaded Unity bundles and the game's main data bundle found no sample fingerprints in 19,726 TextAssets or 51,109 MonoBehaviours. A separate pass over 9,556 numeric Story TextAssets also produced no match. The cache hit explains why broad local searches missed the dialogue.

The `love` family fits the reported bond or playback context. Static matching establishes a shipped source for every line. It cannot identify the exact screen, the component that rendered the text, or which layer appended the final escape. Both NGUI and TextMesh were enabled in the supplied field evidence. No runtime tracing was performed. No inference about all dialogue, 0004.cdb or live response contents is required.
