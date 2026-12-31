# Phase 0 / 0b — Verified Baseline and Evidence Limits

**Game:** Princess Connect! Re:Dive JP  
**Observed CDN TruthVersion:** `10071800` (historical Phase 0 baseline; not a claim about the current live version)  
**Source:** KAE Phase 0 research and current `docs/audit/resolver-rule-table.md`.

## Verified technical facts

- Windows x64 and Python 3.12 are the implementation target.
- Python clients without a browser User-Agent received HTTP 403 from Estertion; a browser-like User-Agent returned HTTP 200 during the original probe.
- Version endpoint: `https://redive.estertion.win/last_version_jp.json`.
- Akamai base: `https://prd-priconne-redive.akamaized.net`.
- AssetBundles index: `dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/manifest_assetmanifest`.
- AssetBundles submanifests use the same `.../manifest/{name}` directory. A legacy PAE fixture contains a leading `manifest/` form and bare names; normalize both.
- Movie manifest: `dl/Resources/{TruthVersion}/Jpn/Movie/PC/High/manifest/movie2manifest`.
- Sound manifest: `dl/Resources/{TruthVersion}/Jpn/Sound/manifest/soundmanifest`.
- CSV fields: logical path, col1 (32-hex MD5), col2 (16-hex URL hash), group, size. col1 is integrity/cache key; col2 is URL key.
- Live story path observed: `a/storydata_<numeric-id>.unity3d`; obsolete `a/storydata_storydata_<id>.unity3d` was not observed.
- Icon path evidence includes `a/icon_icon_item_<id>.unity3d` and `a/icon_icon_equipment_<id>.unity3d`.
- Legacy PAE `bg2_assetmanifest` fixture contains `a/bg_*.unity3d`.
- Legacy PAE `unit2_assetmanifest` fixture contains `a/unit_chara_name_<id>.unity3d`; Unity object type was not inspected.
- Exact story still paths observed in `storydata2_assetmanifest`: `a/storydata_still_<id>.unity3d` and `a/storydata_spine_still_<id>.unity3d`.
- Phase 0b checked manifests contained no verified live movie-subtitle rows. `subtitle` and `text` remain supported model classes, but must not be assigned to live rows without evidence.
- No `still2_assetmanifest` fixture was available in the inspected legacy PAE tree. Treat its presence as optional source data; do not infer object/path contents from its name.

## Resolver source status (KAE main after PR #1)

Current first rules table statuses:

| Rule | Table status | Runtime treatment |
|---|---|---|
| UNIT-01 | VERIFIED | cdn_mapping if concrete pattern and binding validate |
| UNIT-02 | VERIFIED | cdn_mapping if concrete pattern and binding validate |
| STORY-01 | VERIFIED | cdn_mapping |
| STORY-02 | VERIFIED | cdn_mapping |
| STORY-03 | VERIFIED | cdn_mapping |
| STORY-04 | DISABLED | disabled; no binding |
| EVENT-01 | DISABLED | disabled; no binding |
| EVENT-02 | VERIFIED | cdn_mapping if concrete pattern and binding validate |
| VISUAL-01 | VERIFIED | cdn_mapping if concrete pattern and binding validate |
| SKILL-01 | DISABLED | disabled; no binding |
| ITEM-01 | VERIFIED | cdn_mapping if concrete patterns and both bindings validate |
| DIALOGUE-01 | DISABLED | disabled; no binding |
| DATE-01 | VERIFIED, CDN Pattern N/A | context_only; no CDN candidate |

This table is a summary for human readers, not a hardcoded runtime registry. Tests derive status/kind dynamically from the first seven-column table. If the source changes, runtime status follows it. A rule lacking a binding or valid path pattern is disabled for that run with a diagnostic.

**Correction to R3Qwen:** fetched KAE main does not mark UNIT-01, UNIT-02, VISUAL-01 or ITEM-01 as DISABLED, and does not mark EVENT-01 as VERIFIED. Use the source table, not that summary.

## Evidence limits

- A manifest hit proves path existence at the sampled TruthVersion, not that every selected row is downloadable or every Unity object type has been inspected.
- A 403 for one sampled bundle does not prove the logical path is invalid.
- The sample TruthVersion is historical; runtime must probe current version and the exact base manifest.
- Do not infer event release dates/time zones, Main/Bond/Side story distinctions or unobserved Unity object types.
- Do not commit copyrighted game manifests, master.db or real game bundles to tests.
