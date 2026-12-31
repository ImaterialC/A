# Annex — Phase 3B: Unity Extraction, Conversion and PipelineRunner (v1.7)

## Unity runtime

Read Unity fallback from pipeline.unity_fallback_version. Import UnityPy lazily inside child worker execution and set FALLBACK_UNITY_VERSION from the same config used to compose the Unity User-Agent. Keep fallback version configurable and document provenance/default.

## TextAsset byte contract

Read TextAsset m_Script with fallback script/text. If str, encode UTF-8 using surrogateescape; otherwise preserve bytes(value). Never use plain UTF-8 encode. Access m_Name, container and object metadata defensively.

Story codec is stdlib-only. Do not make the standard ADV conversion depend on the legacy story byte-to-JSON deserializer.

## Standard extraction

- story/text: extract TextAsset bytes and metadata; story convert writes readable UTF-8 text with roundtrip_ok metadata.
- subtitle: extract MonoBehaviour recordList only when structurally verified; missing/empty/unsupported is an explicit status, never fabricated output.
- texture: export Texture2D and Sprite separately with object-type suffix, path_id and metadata. Do not silently dedupe.
- other: metadata/generic extraction only; do not guess conversion.
- zero objects: status empty.
- CYSP TextAssets: preserve exact raw CYSP bytes under a stable local workspace location and metadata for the optional Phase 7 builder. Do not feed them through the ADV codec or ordinary text conversion. Do not assume every file with .cysp in a name is a valid component.

## Output staging and publication

Each job writes into a unique staging directory inside the same volume as its final workspace destination. Validate expected files, sizes and metadata, flush/close outputs, then publish atomically. On failure/cancel remove only that job's staging directory. Never mark local_inventory as extracted/converted until publication succeeds.

Final output layout:
workspace/<stage>/<pool>/<safe logical path without extension>/<md5_hash[:8]>/
Store output_path relative to workspace root with POSIX separators. Verify its resolved location remains inside workspace. Preserve full MD5 identity in StateStore; never infer it from the shortened folder.

## Conversion and toggle semantics

The runner accepts final immutable JobSpec.stop_at (download/extract/convert). It does not receive a GUI checkbox or mutate settings mid-job.

Convert enabled: perform configured conversion for supported classes after extraction.
Convert disabled: AppServices caps otherwise-convert jobs at extract before creating JobSpecs. Already converted outputs are not deleted.
Explicit earlier stop_at remains an earlier stop. No toggle can enable Movie/Sound opt-in.
Unsupported conversion is status unsupported, not a false success.

## Runner process boundaries

Use a two-stage execution architecture:
1. Parent/ThreadPool performs download, HTTP work and in-flight dedupe.
2. Child ProcessPool performs Unity load, extraction and conversion, keeping native decoders out of GUI and parent event loop.

Use Windows spawn. Worker input/results are primitive and picklable. Parent owns all inventory/state writes and handoff.

If a worker process pool breaks, record completed identities and replay only unfinished jobs in disposable child processes, sequentially if necessary. Never silently fall back to run Unity native decoding in the GUI process. Do not introspect private ProcessPoolExecutor internals or claim a hung native decoder can always be interrupted.

Expose converter registry/handler injection for Phase 6. Phase 6 registers media handlers through AppServices without rewriting the runner.

## Retention

If keep_raw_originals=false, prune only after requested processing succeeds and no handoff is pending. Never prune for stop_at=download. When pruning, remove only the corresponding downloaded inventory record. Offline reprocess reports raw unavailable; handoff may re-download and verify.

## Tests

Surrogateescape byte identity, defensive TextAsset access, Unity metadata, Sprite and Texture2D export, empty/unsupported results, CYSP byte preservation, atomic publish/failure cleanup, containment and filename collisions, Convert enabled/disabled behavior, stop_at semantics, Windows spawn, parent download/child decode boundary, no DB imports in child pipeline, crash attribution and only unfinished replay.
