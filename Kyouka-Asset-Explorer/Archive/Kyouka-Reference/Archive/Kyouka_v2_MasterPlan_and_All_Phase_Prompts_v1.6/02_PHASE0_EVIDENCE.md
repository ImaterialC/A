# Phase 0 / 0b — Verified Baseline and Evidence Limits (v1.6)

**Game:** Princess Connect! Re:Dive JP  
**Observed Phase 0 CDN TruthVersion:** 10071800 (historical sample, not a claim about today's live version)  
**Sources:** KAE Phase 0 work, KAE main resolver evidence, R4 reports and direct repository verification performed for v1.6.

## Verified technical facts retained from v1.5

- Windows x64 and Python 3.12 are the implementation target.
- Estertion endpoint: https://redive.estertion.win/last_version_jp.json.
- Akamai base: https://prd-priconne-redive.akamaized.net.
- AssetBundles index: dl/Resources/{TruthVersion}/Jpn/AssetBundles/Windows/manifest/manifest_assetmanifest.
- AssetBundles submanifests use the same .../manifest/{name} directory. Normalize one optional leading manifest/ prefix.
- Movie manifest: dl/Resources/{TruthVersion}/Jpn/Movie/PC/High/manifest/movie2manifest.
- Sound manifest: dl/Resources/{TruthVersion}/Jpn/Sound/manifest/soundmanifest.
- CSV fields: logical path, col1 (32-hex MD5), col2 (16-hex URL hash), group, size. col1 is integrity/cache key; col2 is URL key.
- URL pool uses url_hash; cache/integrity uses md5_hash. R4Qwen reports that the MD5-derived and URL-hash-derived sample URLs returned identical UnityFS bytes. Re-run a small owner-controlled live check during preflight before relying on that endpoint behavior.
- Live story paths include a/storydata_0000011.unity3d; small numeric IDs can be zero-padded to seven digits.
- Movie manifest rows do not establish the presence of subtitle text. Subtitle TextAssets are sourced from Unity bundles where structurally verified.
- No live movie-subtitle rows were verified in the sampled Phase 0b manifest. Do not infer their existence.

## Resolver source status

The KAE main resolver source table is the authority. Its current summary in v1.5 records UNIT-01, UNIT-02, STORY-01/02/03, EVENT-02, VISUAL-01 and ITEM-01 as VERIFIED; STORY-04, EVENT-01, SKILL-01 and DIALOGUE-01 as DISABLED; DATE-01 as context-only because its CDN Pattern is N/A. Runtime status must still be derived dynamically from the evidence table rather than hardcoded from this prose.

The table is read-only during Kyouka v2 implementation. If new evidence changes it, the owner updates the source repository and explicitly re-runs the resolver evidence gate.

## R4 live-probe observations — recheck before implementation

R4Qwen reports that sampled Estertion/CDN version objects advanced in +100 increments (for example, 10071700 and 10071800 existed while 10071710 and 10071900 returned an S3 AccessDenied response). v1.6 therefore sets version_probe_step=100 as the configurable default and requires a bounded forward probe after a verified Estertion candidate.

Do not generalize this into “every HTTP 403 means missing.” A version-probe 403 is treated as a missing candidate only when the expected S3 response signature has been observed for that endpoint, a neighboring known-good manifest is verified and the live preflight reproduces the behavior. An Estertion authentication block, CDN policy block or unrecognized 403 is a blocked/error result, not a version number or silent miss.

## Archive/tag verification

Direct GitHub API verification for v1.6 confirmed:
- KAE tag name: legacy-v1-archive
- Annotated tag object: daf8ac17358c4e64d82e699be1a115a04a8c7ac7
- Target commit: 089f8aa98ccb5508b2c64497b1aff16950dee289
- Target tree contains the legacy archive paths identified by the R4 review.

The tag is already present remotely. Local ZIP existence, integrity and untracked/ignored files remain owner-machine checks.

## MasterDB WAL evidence limits

The KAE main Git tree tracks master.db-shm (32,768 bytes) and master.db-wal (0 bytes) at the observed revision. This proves a WAL-mode history/sidecar footprint, not that the current local DB has uncheckpointed data. Inspect the actual local DB header and sidecars. Never use immutable=1 against a DB whose WAL state may contain required uncheckpointed pages.

## CYSP / Spine legacy evidence

The PAE repository contains:
- src/cysp2skel.py: reads CYSP binary chunks, combines shared and unit-specific animation data, and consults unit_data / unit_enemy_data from MasterDB.
- src/dataminer.py: extracts CYSP TextAssets and exposes get_skel(unit_id).
- example.py: demonstrates downloading common 000000, class common and unit-specific CYSP bundles before assembling one unit skeleton.
- PAE README labels reconstruction of .skel from .cysp as experimental and limited to SD/playable units.

This evidence supports a separate experimental builder, not a claim that the algorithm is production-safe or supports every unit. The builder must be verified against real local assets and reference outputs before implementation is considered complete.

## Evidence limits

- A manifest hit proves path existence at a sampled TruthVersion, not that every selected row is downloadable or every Unity object type has been inspected.
- A 403 for one sampled bundle does not prove the logical path is invalid.
- Do not infer event release dates/time zones, Main/Bond/Side story distinctions or unobserved Unity object types.
- Do not commit copyrighted game manifests, MasterDB files, CYSP data or real bundles to tests.
