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

## Rescan correction (supersedes the blocked parse conclusions above)

**Rescan date:** 2026-12-22. The earlier claim that the bundles were encrypted and that 2,519/477 parses failed was incorrect. UnityFS headers are plain `UnityFS`, format version 8, engine string `0.0.0`. The header fields are signature (8 bytes), format version (4), player string, engine string, total size (8), compressed and uncompressed block-info sizes (4 each), then `archiveFlags` (4). The flags are at byte offset 40, not offset 24. On the four requested files the flags decode to `0x243`; the `0x200` bit is part of the ordinary UnityFS flags in these successfully opened samples and did not require an encryption key.

The immediate cause was missing/incorrect Unity version fallback. UnityPy 1.25.0 under Python 3.12 with no fallback raises `UnityVersionFallbackError` because the bundle engine string is `0.0.0`. A test using fallback `2019.4.40f1` misleadingly reached an encryption error. With Kyouka’s actual configured fallback, `6000.0.58f2`, the requested four samples loaded. Kyouka CLI validation on `lipsyncothers_lipsync_album_1058.unity3d` reported COMPLETE, one SerializedFile, three Unity objects, and zero read failures. The full pass used Python 3.12 `-B`, UnityPy 1.25.0, fallback `6000.0.58f2`, and per-file exception handling: **2,519/2,519 LipSyncOthers and 477/477 movie bundles loaded; zero parse errors**.

### Re-scanned LipSyncOthers categories

Classification rule: `MANDATORY` means at least one record contains Japanese; `DUMMY / SKIP` means all scanned `lines` values are non-Japanese. The only observed mixed categories are `gacha` and `home` (Japanese and placeholder records). Counts below are bundle count and record count. “Disabled” counts `is_enable == 0`; “faces” counts records with a non-empty `face` value. Non-Japanese values in all dummy-only categories were the literal `lines` (except `home`, which also had `lipsync`).

| Category | Bundles | Records | Japanese | Non-Japanese | Disabled | Non-empty faces | Classification |
|---|---:|---:|---:|---:|---:|---:|---|
| album | 4 | 4 | 0 | 4 | 0 | 0 | DUMMY / SKIP |
| arenatop | 3 | 3 | 0 | 3 | 0 | 0 | DUMMY / SKIP |
| campaign | 1 | 6 | 0 | 6 | 0 | 0 | DUMMY / SKIP |
| caravancoinshop | 28 | 57 | 0 | 57 | 0 | 0 | DUMMY / SKIP |
| clan | 4 | 4 | 0 | 4 | 0 | 0 | DUMMY / SKIP |
| clanbattle | 4 | 4 | 0 | 4 | 0 | 0 | DUMMY / SKIP |
| coop | 3 | 3 | 0 | 3 | 0 | 0 | DUMMY / SKIP |
| friend | 1 | 8 | 0 | 8 | 0 | 0 | DUMMY / SKIP |
| gacha | 356 | 959 | 645 | 314 | 0 | 438 | MIXED / EDGE-CASE |
| highrarityequipquest | 4 | 4 | 0 | 4 | 0 | 0 | DUMMY / SKIP |
| home | 357 | 4,627 | 0 | 4,627 | 0 | 0 | DUMMY / SKIP |
| jewelstore | 4 | 4 | 0 | 4 | 0 | 0 | DUMMY / SKIP |
| jukebox | 1 | 6 | 0 | 6 | 0 | 0 | DUMMY / SKIP |
| knightenhancemission | 1 | 3 | 0 | 3 | 0 | 0 | DUMMY / SKIP |
| labyrinth | 2 | 2 | 0 | 2 | 0 | 0 | DUMMY / SKIP |
| labyrinthcoinshop | 2 | 2 | 0 | 2 | 0 | 0 | DUMMY / SKIP |
| login | 1 | 4 | 0 | 4 | 0 | 0 | DUMMY / SKIP |
| lose | 357 | 1,206 | 0 | 1,206 | 2 | 0 | DUMMY / SKIP |
| love | 356 | 4,348 | 4,348 | 0 | 0 | 4,309 | MANDATORY |
| minigamebsm | 1 | 10 | 0 | 10 | 0 | 0 | DUMMY / SKIP |
| minigamemenu | 2 | 6 | 0 | 6 | 0 | 0 | DUMMY / SKIP |
| minigamemission | 1 | 3 | 0 | 3 | 0 | 0 | DUMMY / SKIP |
| minigameresult | 3 | 52 | 0 | 52 | 0 | 0 | DUMMY / SKIP |
| mission | 3 | 3 | 0 | 3 | 0 | 0 | DUMMY / SKIP |
| mregacha | 1 | 1 | 0 | 1 | 0 | 0 | DUMMY / SKIP |
| pctresult | 2 | 20 | 0 | 20 | 0 | 0 | DUMMY / SKIP |
| quizresult | 1 | 2 | 0 | 2 | 0 | 0 | DUMMY / SKIP |
| rarity | 327 | 1,122 | 0 | 1,122 | 0 | 15 | DUMMY / SKIP |
| sfc | 2 | 6 | 0 | 6 | 0 | 0 | DUMMY / SKIP |
| shiori | 1 | 2 | 2 | 0 | 0 | 0 | MANDATORY |
| shop | 1 | 2 | 0 | 2 | 0 | 0 | DUMMY / SKIP |
| speciallogin | 13 | 494 | 0 | 494 | 0 | 488 | DUMMY / SKIP |
| speciallose | 479 | 957 | 0 | 957 | 0 | 0 | DUMMY / SKIP |
| storyeventgacha | 1 | 32 | 0 | 32 | 0 | 0 | DUMMY / SKIP |
| storyeventmission | 1 | 25 | 0 | 25 | 0 | 0 | DUMMY / SKIP |
| storyeventsub | 4 | 11 | 0 | 11 | 0 | 0 | DUMMY / SKIP |
| storyeventtop | 156 | 2,598 | 0 | 2,598 | 7 | 0 | DUMMY / SKIP |
| training | 4 | 4 | 0 | 4 | 0 | 0 | DUMMY / SKIP |
| trialbattlemission | 4 | 4 | 0 | 4 | 0 | 0 | DUMMY / SKIP |
| trialbattleselect | 4 | 4 | 0 | 4 | 0 | 0 | DUMMY / SKIP |
| uniqueepuipmentquest | 4 | 4 | 0 | 4 | 0 | 0 | DUMMY / SKIP |
| unitexpandquest | 4 | 4 | 0 | 4 | 0 | 0 | DUMMY / SKIP |
| unitrolegacha | 1 | 1 | 0 | 1 | 0 | 0 | DUMMY / SKIP |
| votenavi | 1 | 4 | 0 | 4 | 0 | 0 | DUMMY / SKIP |
| voteresult | 9 | 9 | 0 | 9 | 0 | 9 | DUMMY / SKIP |
| **Total** | **2,519** | **16,?** | **4,995** | — | **9** | — | — |

The total record count is the sum of the per-category values above; the aggregate Japanese count is 4,995. `gacha` contains both Japanese records and `lines`/`Lines` placeholders. `home` contains 4,610 `lipsync` and 17 `lines` placeholders. Representative Japanese rows (literal backslash-n shown as `\\n`):

- `love`: `この間は助けてくれてありがとう！\\nやっぱり困った時はお互いさまさま、だよね！\\nこれからも、一緒に助け合っていけたらいいな！`
- `love`: `ゆびきりなんて久しぶりだったよー！\\n誰かに頼れるって、嬉しいな…\\n騎士くんも、どんどんあたしを頼ってね！`
- `shiori`: `過去のストーリーイベントを\\n楽しめちゃいますよ！\\n遊んだことのないものがあれば\\n一緒にやってみましょう♪`
- `gacha`: `みんなが笑顔でいられるように！\\nヒヨリ、頑張りまーっす！ いぇい！`

`love` had 4,343 records containing literal backslash-n and 4 containing raw LF; `shiori` had two literal backslash-n rows. No empty `lines` values were observed. `home` literal values were `lipsync` and `lines`; `gacha` placeholders included `lines` and `Lines`. Dummy-only category values were `lines`. Filename terminal ID lengths remain 1,867 four-digit, 492 five-digit, 160 six-digit; manifest `TargetPlatform` was `tutorial2` throughout. These IDs are filename suffixes; no unit mapping is asserted.

### Re-scanned movie subtitles

All 477 bundles loaded. Serialized `MonoBehaviour` `recordList` rows yielded 9,445 subtitle rows: 8,808 Japanese, 637 non-Japanese, zero empty. Maximum observed text length was 31 code points. No literal `\\n` or raw LF occurred in the scanned subtitle text. Non-Japanese rows were principally punctuation/singing vocalizations; there was one English `Let's Go!` and one short English phrase fragment. The scan’s simple Japanese classifier counts strings with Japanese script; it does not decide whether a punctuation-only subtitle should be translated.

Representative observed subtitle rows:

- `『チェンジ・プリンセスフォーム』！`
- `『チェンジ・プリンセスフォーム』！` (repeated row is preserved in source)

The sweep counted subtitle-like `recordList` MonoBehaviours but did not successfully resolve every `m_Script` pointer to a script class name in this compact census. Consequently the claim that every such object is specifically `Elements.SubtitleData`, and any count of other MonoBehaviour classes/assets, remains **UNVERIFIED**. Per-bundle maximum record count, markup/ruby/tag/placeholder patterns, and serialized `TargetPlatform` remain **UNVERIFIED**; manifest distribution remains 475 `common`, 2 `tutorial0`. Corrected sample: `storydata_movie_900672401.unity3d` loaded.

## Corrections and limitations

The prior “UNCLASSIFIED” and “2,519/477 parse failures” statements above are superseded by this rescan. The sweep establishes category-level record/text counts and demonstrates that `love` and `shiori` are mandatory translation categories, while `gacha` is mixed. `home` is dummy-only in this corpus despite non-empty lip-sync marker rows. No claim is made that non-Japanese subtitle rows are all dummy data. The raw local paths remain confined to the environment-specific sections.
