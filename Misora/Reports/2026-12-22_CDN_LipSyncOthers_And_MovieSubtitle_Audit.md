# CDN LipSyncOthers and Movie Subtitle Audit

**Audit date:** 2026-12-22  
**Scope:** read-only census of CDN manifests and local bundle filenames, UnityPy parse attempt, and recursive redirected-resource filename census.  
**Status:** inventory complete; serialized-record audit blocked before object access by AssetBundle encryption.

## Executive summary

The current local manifests enumerate **2,519 `lipsyncothers_*` bundles** and **477 `storydata_movie_*` bundles**. All matching manifest filenames have local `.unity3d` files under the CDN asset tree (zero missing and zero filename-level extras). The requested `storydata_movie_522000601.unity3d` is absent from both the movie manifest and local disk.

The requested mandatory-versus-dummy classification cannot be established from this runtime. UnityPy 1.25.0, with the Kyouka-configured fallback Unity version `6000.0.58f2`, reaches the bundle archive header and fails with `LookupError: The BundleFile is encrypted, but no key was provided!` on the first LipSyncOthers bundle. No `Elements.LipSyncOthersData` or `Elements.SubtitleData` TypeTree was read. Therefore every category’s record counts, enabled state, language, dummy literals, faces, representative lines, and every movie subtitle statistic below are **UNVERIFIED**. No category is guessed or assigned a semantic class.

The recursive translation-repository census found **125 movie bundles**, all under `Legacy_Global/`, and **zero LipSyncOthers bundles**. This is a filename census, not confirmation that those files are current or parseable.

## Inventory and category census

Manifest source is `D:\CDN\manifests\10071810\lipsyncothers2_assetmanifest`; each matching manifest entry has six comma-separated fields: raw path, content MD5, short hash, platform, size, and trailing field. Every entry reports platform `tutorial2`. The local filename census recursively searched `D:\CDN\a` and matched all 2,519 entries exactly.

| Category suffix in `lipsyncothers_lipsync_<category>_<id>.unity3d` | Bundles | Parsed records | Japanese / enabled / disabled / dummy | Classification |
|---|---:|---:|---|---|
| album | 4 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| arenatop | 3 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| campaign | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| caravancoinshop | 28 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| clan | 4 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| clanbattle | 4 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| coop | 3 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| friend | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| gacha | 356 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| highrarityequipquest | 4 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| home | 357 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| jewelstore | 4 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| jukebox | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| knightenhancemission | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| labyrinth | 2 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| labyrinthcoinshop | 2 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| login | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| lose | 357 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| love | 356 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| minigamebsm | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| minigamemenu | 2 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| minigamemission | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| minigameresult | 3 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| mission | 3 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| mregacha | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| pctresult | 2 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| quizresult | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| rarity | 327 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| sfc | 2 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| shiori | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| shop | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| speciallogin | 13 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| speciallose | 479 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| storyeventgacha | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| storyeventmission | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| storyeventsub | 4 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| storyeventtop | 156 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| training | 4 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| trialbattlemission | 4 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| trialbattleselect | 4 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| uniqueepuipmentquest | 4 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| unitexpandquest | 4 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| unitrolegacha | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| votenavi | 1 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| voteresult | 9 | UNVERIFIED | UNVERIFIED | UNCLASSIFIED |
| **Total** | **2,519** | **UNVERIFIED** | **UNVERIFIED** | **UNCLASSIFIED** |

The suffix `uniqueepuipmentquest` is preserved exactly as found in the filenames. Filename terminal IDs have 1,867 four-digit, 492 five-digit, and 160 six-digit forms. This filename census does not establish unit-ID mapping semantics.

### LipSyncOthers parse outcome

All 2,519 local files were inventoried; **0 TypeTrees parsed** because the UnityPy archive reader cannot pass encrypted storage without the game-specific key. The first attempted file was `lipsyncothers_lipsync_album_1058.unity3d`. Consequently parse-failure count is **2,519**, and there are no observed record examples or observed dummy literals to quote. The likely `recordList` row fields are not promoted to verified schema here.

## Movie bundle census and subtitle audit

The movie filename pattern is `storydata_movie_<9-digit-id>.unity3d`; all 477 manifest IDs have nine digits. The `storydata2_assetmanifest` platform field is `common` for 475 entries and `tutorial0` for 2. All 477 manifest entries have local files, with zero missing and zero filename-level extras. `storydata_movie_522000601.unity3d` is not present.

| Measure | Result |
|---|---|
| Manifest bundles | 477 |
| Local matching bundles | 477 |
| Missing / extra filenames | 0 / 0 |
| TypeTree / class inventory | UNVERIFIED; encrypted parse blocked |
| `Elements.SubtitleData` presence and records | UNVERIFIED |
| Japanese, empty, dummy rows | UNVERIFIED |
| Newline, ruby, NGUI tags, placeholders | UNVERIFIED |
| Maximum text length and records per bundle | UNVERIFIED |
| `TargetPlatform` | Manifest: 475 `common`, 2 `tutorial0`; serialized field UNVERIFIED |
| Representative subtitle records | UNAVAILABLE; no objects parsed |

The manifest examples begin `storydata_movie_180100301.unity3d` and `storydata_movie_180200301.unity3d`. These are only filename/platform examples, not subtitle samples.

## Existing redirected-resource coverage

Recursive filename match beneath `src/BepInEx/Translation/en/RedirectedResources/`:

| Subfolder | LipSyncOthers | Movie | Total |
|---|---:|---:|---:|
| `Legacy_Global/` | 0 | 125 | 125 |
| `Manual/**` and all other locations | 0 | 0 | 0 |
| **Total** | **0** | **125** | **125** |

The requested movie `522000601` is also absent from this tree. Counts are based on filenames beginning exactly `lipsyncothers_` or `storydata_movie_` and are not a bundle-content validation.

## Serialization and future tooling notes

Kyouka’s current read-only extractor source (`D:\Kyouka-Asset-Explorer-Beta\src\monobehaviour_extractors.py`) documents extraction contracts, but does not grant access past this bundle encryption boundary. Its `extract_subtitle_records` expects a mapping with `recordList`; each mapping row is normalized to `startTime`, `endTime`, and `text`. It converts times to safe floats, maps `None` text to an empty string, and caps oversized text. These are extractor behaviors, not empirical claims about this CDN sample set.

The LipSyncOthers extractor documents preservation of source order, exact `lines` text (including literal backslash-n, CR/LF, empty strings, duplicates, and disabled rows), and `is_enable` counting. Those details should guide future CLI/UI design as hypotheses/contracts to validate against decrypted real bundles. No claim is made here about observed newline representation, face-array population, dummy strings, markup, or subtitle field `TargetPlatform`.

## Method, boundary, and public-safe handling

Read-only commands used Python 3.12 with `-B`; UnityPy version was 1.25.0. Manifest and recursive filename enumeration completed. A direct UnityPy load was attempted after setting the fallback version from Kyouka’s `src/config.py` (`6000.0.58f2`); it stopped at archive decryption before TypeTree access. No temporary script, bytecode, or source-repository file was created by the audit. The one temporary process-level change was only the in-memory UnityPy fallback setting.

This report contains a separate local-environment section because absolute Windows paths are not suitable for verbatim public mirroring. The inventory facts and parse limitation above can be mirrored without those local paths. Completing the requested semantic classification requires an authorized decryption configuration/key in the audit runtime; until then categories remain explicitly unclassified.
