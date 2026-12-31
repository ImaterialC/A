# CODEX PROMPT — PHASE 3B: Unity Extraction, Conversion and PipelineRunner

**Prerequisite:** Phase 3A G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_3B.md, this prompt and Phase 3A G8 only.

**Allowed files:** src/kyouka/pipeline/_unity_env.py, unity_ops.py, subtitle_ops.py and runner.py; tests/test_phase3b_*.py. Do not edit db, Delta, CLI, services or UI.

## Tasks

1. Implement lazy UnityPy configuration in child worker execution.
2. Preserve TextAsset bytes with surrogateescape and defensive metadata handling.
3. Implement story/text, structurally verified subtitle and Texture2D/Sprite extraction.
4. Preserve .cysp TextAsset payload bytes exactly for optional Phase 7. Do not route through ADV conversion.
5. Implement ADV readable conversion with byte-exact round-trip diagnostic. Always preserve readable output and expose roundtrip_ok.
6. Implement staging-directory outputs and atomic publication after validation.
7. Implement two-stage execution: parent/ThreadPool download, child ProcessPool Unity decode/extract/convert.
8. Implement stop_at and offline reprocess using immutable JobSpec values.
9. On BrokenProcessPool, replay only unfinished job identities in disposable child processes. Never decode Unity on GUI thread or silently in parent fallback.
10. Expose converter registry for Phase 6 without runner rewrite.

## Exit tests

Surrogateescape exact bytes, roundtrip true/false, Sprite and Texture2D separate outputs, empty/unsupported status, CYSP byte preservation, atomic publish/failure cleanup, safe paths, Windows spawn, parent/child boundary, offline no-network, converter registry, broken-pool replay and no db/UI/PySide6 imports in pipeline. G8 and stop before Phase 4.
