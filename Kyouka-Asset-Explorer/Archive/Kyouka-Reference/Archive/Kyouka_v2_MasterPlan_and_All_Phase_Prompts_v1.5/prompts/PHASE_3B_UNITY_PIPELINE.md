# CODEX PROMPT — PHASE 3B: Unity Extraction, ADV Conversion and PipelineRunner

**Prerequisite:** Phase 3A G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_3B.md, this prompt and Phase 3A G8 only.

**Allowed files:** src/kyouka/pipeline/_unity_env.py, unity_ops.py, subtitle_ops.py, runner.py; tests/test_phase3b_*.py. Do not edit db/Delta/CLI/services/UI.

## Tasks

1. Implement lazy UnityPy config from pipeline.unity_fallback_version.
2. Implement TextAsset surrogateescape and defensive name/container handling.
3. Implement story/text, subtitle and texture extraction; export Sprite and Texture2D separately.
4. Implement ADV convert and legacy round-trip diagnostic; always write readable output and report roundtrip_ok.
5. Implement defensive subtitle parser and explicit empty/unsupported states.
6. Implement PipelineRunner stop_at, offline reprocess, process-pool cap/fallback and converter registry.
7. Worker inputs/results are primitive and picklable. No SQLite operations in child workers.
8. Track completed jobs and replay only unfinished items after BrokenProcessPool.
9. Keep db/Delta/UI/PySide6 imports out of pipeline.

## Exit tests

Surrogateescape exact bytes, roundtrip true/false, Unity metadata, Sprite+Texture2D, empty extraction, path namespacing, Windows-safe filename, subtitle fixtures, spawn/fallback, offline no-network, converter registry, crash attribution (slow) and only unfinished replay. G8. Stop before Phase 4.
