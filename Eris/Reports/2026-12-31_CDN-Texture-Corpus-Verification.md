# [HANDOFF: READY FOR TESTING & CHORES]

Eris working tree based on [7a857859](https://github.com/ImaterialC/Eris/commit/7a857859c6ecfd74a9b95a2b204ab205f7d44eed) · [PriconneRe-TL 89d714ca](https://github.com/ImaterialC/PriconneRe-TL/commit/89d714caf6a9741b78b6ccb045e50db4bbcf3a47) · JP truth 10071920.

- Changes: `cdn_texture_catalog.py` and `cli.py` keep samples and negative matches in local inventory. `builders/textures.py` filters root dumps before classification, compares decoded pixels for alternate encodings and applies reviewed JP/EN digests from `texture_scope_rules.json`. `builders/assets.py` reads staged fonts into memory to avoid Windows file locks while preserving target checks. Updated compiler, runtime and Patcher tests.
- Test Focus: Cold-cache replay, invalidation on changed event competition, v1 projections, independent event claims, missing or stale ownership, dual slots, override blocking, scoped reset and undo.
- Remaining Chores: Source stays local. Hosted Pack, Runtime and Patcher CI, Linux sanitizers, Android builds and in-game rendering remain unverified. No live full-tree delta or device test ran.

## Evidence

The seed shrank from 1,695,452 to 101,902 bytes. The compact tables encode digest columns in Base64 and retain five runtime JP signatures. No voting thumbnails or unindexed lists ship. Use `load_catalog` for hex digests and named fields. It also reads the previous object format. Both pack indexes remain schema v1.

Verified manifest hashes, lengths and MD5 for 128 pinned Android bundles, re-extracted all 469 recorded Texture2D entries and checked 126 root PNG hashes. The seed is selective. Other textures in those bundles can be present outside the selected set. The two Invasion records have no current same-name PNG and generate no UI entry.

| Local check | Result |
| --- | --- |
| Python 3.12, `python -B -m pytest -p no:cacheprovider -q tests ../scripts/ci` from compiler | 37 passed |
| CTest, MSVC Debug with temporary Windows clock adapter and MSVC warning flags | 7 passed, including ApplyOverrides |
| Gradle 9.6, JDK 21, `-PerisIncludeSenbei=false :patcher-core:test :app:testDebugUnitTest` | 17 core and 14 app passed, zero skips |
| `build --profile profiles/priconne-retl-en.json --truth-version 10071920` against local Re-TL, then `validate-pack` | Passed. No optional master fetch. Incompatible fonts skipped. |

The scoped index has **18,481 rows**, 17,588 distinct images, 38 resolved scoped names and three blocked names. No Atlas or Fixup in defaults or blocked. All 1,686 Alpha PNGs match source SHA-256 and both slots. All 72 Serif pairs have a unique unit scope. All six prefix-free PNGs survived, including both prize textures and the four gacha banners. Scoped index SHA-256 is `96d5be83443fd4b2f7312925e15aec282adeeb28c40793ee0fefc4cacd8b00ae`.

## Decisions

- Seven additional Windows CDN comparisons below RMS 1.5 removed verified JP copies for rarity-up, gacha 30484 and five floor thumbnails. Two comic encodings contained identical RGBA pixels.
- Reviewed five single-target collisions against Android art. The digest selections use Alpha for the season pass, Other for the birthday logo, HS edits for event banners 10203 and 10204, and the edit in 90 for 10208. The alternate 10203 depicted a different event. Folder names describe provenance only. Changes to the selected EN digest or JP group invalidate the selection.
- Kept `season_bindings` empty. The active JP art has no verified matching EN edit for `abyss_logo`, `clanbattle_logo` or `logo_secret_dungeon_end`. These three remain blocked. The other two root files were unmodified JP copies, with RMS 0.897953 for `spdungeon_logo` and 0.764101 for `logo_secret_dungeon_teaser`.
