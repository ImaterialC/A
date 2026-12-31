# Annex — Phase 3B: Unity Operations and PipelineRunner

## Unity environment

Read Unity fallback from pipeline.unity_fallback_version (default 6000.0.58f2). configure_unitypy(settings) imports UnityPy lazily inside worker execution and sets FALLBACK_UNITY_VERSION. Unity User-Agent version token derives from the same setting.

## Binary TextAsset contract

Read TextAsset m_Script (fallback script/text). If str, encode('utf-8','surrogateescape'); otherwise bytes(value). Never use plain UTF-8 encode. Access m_Name and container defensively. story_codec remains stdlib-only.

## Output and identity

Raw source remains data/cache/<pool>/<md5_hash>. Workspace contains only extracted and converted:
workspace/<stage>/<pool>/<logical_path_without_ext>/<md5_hash[:8]>/
local_inventory.output_path is the stage output DIRECTORY relative to workspace_dir with POSIX separators. Reindex later joins it to inventory; never infer full MD5 from abbreviated folder.

## Extraction and conversion

- story/text: TextAsset bytes plus metadata.
- subtitle: MonoBehaviour recordList when structurally verified; missing/empty is explicit empty/unsupported, not fabricated content.
- texture: export both Texture2D and Sprite with object-type suffixes, path_id and metadata. Do not silently dedupe.
- other: safe metadata/generic-object extraction only; no guessed conversion.
- Zero objects is status empty.
- Story convert: decode ADV bytes to readable UTF-8 text; run build_story_bytes(text_to_recs(text), original_records)==raw. Always preserve readable output; store roundtrip_ok true/false in result+metadata. False adds visible warning; RAW is never altered.

## PipelineRunner

- stop_at: download/extract/convert. Online run and offline reprocess from verified cache.
- Worker inputs/results are primitives/picklable. Parent/AppServices owns inventory writes.
- ProcessPool max workers min(config,4); Windows spawn; single-process fallback.
- On BrokenProcessPool track completed job identities. Replay only unfinished items one by one in disposable single-worker pools; successful siblings are not repeated.
- Expose converter registry/handler injection point for future asset classes. Phase 6 registers movie/audio handlers through AppServices; no runner internals rewrite.
- pipeline imports no db/delta/UI/PySide6 and performs no StateStore writes.
- Do not add task timeouts based on private ProcessPoolExecutor internals or claim a hung native decoder can be safely interrupted.

## Retention

If keep_raw_originals=false, AppServices prunes only after requested processing succeeds and no handoff is pending. Never prune for stop_at=download. When pruning, remove downloaded-stage inventory row. Later offline reprocess reports raw unavailable; later handoff re-downloads and verifies.
