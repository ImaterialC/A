# CODEX PROMPT — PHASE 3A: Downloader, Disk Preflight and RAW Handoff

**Prerequisite:** Phase 2B G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_3A.md, this prompt and Phase 2B G8 only.

**Allowed files:** src/kyouka/cdn/downloader.py; src/kyouka/pipeline/handoff.py; narrowly scoped additions to core/fsutil.py; tests/test_phase3a_*.py. Do not implement UnityPy operations or PipelineRunner.

## Tasks

1. Implement 2-hash streaming downloader, thread-local sessions and in-flight dedupe.
2. Implement cache integrity, Range resume, full-size .part verification, MD5 retry, pause/cancel and terminal unavailable semantics.
3. Implement dual-drive dry-run disk preflight.
4. Implement atomic RAW .unity3d handoff with exact CDN basename.
5. Keep inventory writes in parent/service layer.
6. Use local HTTP fixture server; no live CDN requests in unit tests.

## Exit tests

URL/hash contract, identity encoding, MD5 cache hit, same-size corruption, Range 206/200, full-size corrupt .part, retry policy, 403/404/410, pause/cancel, concurrent dedupe, disk preflight, exact RAW handoff and non-unity rejection. G8. Stop before Phase 3B.
