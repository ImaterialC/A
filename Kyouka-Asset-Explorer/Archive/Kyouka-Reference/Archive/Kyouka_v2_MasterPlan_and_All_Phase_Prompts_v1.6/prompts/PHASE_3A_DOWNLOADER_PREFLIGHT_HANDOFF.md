# CODEX PROMPT — PHASE 3A: Downloader, Path Safety, Disk Preflight and RAW Handoff

**Prerequisite:** Phase 2B G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_3A.md, this prompt and Phase 2B G8 only.

**Allowed files:** src/kyouka/cdn/downloader.py; src/kyouka/pipeline/handoff.py; narrowly scoped additions to core/fsutil.py; tests/test_phase3a_*.py. Do not implement UnityPy operations or PipelineRunner.

## Tasks

1. Implement strict logical-path validation before any filesystem join.
2. Implement the two-hash downloader, thread-local sessions and in-flight dedupe.
3. Implement cache integrity, Range resume and strict Content-Range/body-length validation.
4. Implement terminal unavailable diagnostics for 403/404/410.
5. Implement dual-volume disk preflight with the configured reserve multipliers.
6. Implement conflict-aware atomic RAW .unity3d handoff using exact CDN basename and MD5.
7. Keep inventory writes in parent/AppServices. Use local HTTP fixture server; no live CDN calls in unit tests.

## Exit tests

Path traversal/root containment/collision tests; URL/hash contract; MD5 hit and corrupt cache; Range 206 valid/invalid and 200 restart; retry policy; terminal statuses; pause/cancel; concurrent dedupe; ENOSPC; disk preflight with shared/separate volumes; handoff same-hash no-op and different-hash conflict. G8 and stop before Phase 3B.
