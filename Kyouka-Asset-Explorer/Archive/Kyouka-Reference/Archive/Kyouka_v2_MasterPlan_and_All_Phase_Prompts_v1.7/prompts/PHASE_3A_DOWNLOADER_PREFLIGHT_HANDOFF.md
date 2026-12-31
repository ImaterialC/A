# CODEX PROMPT — PHASE 3A: Two-Hash Downloader, Path Safety and RAW Handoff

**Prerequisite:** Phase 2B G8 PASS.  
**Load:** Core Rules, ANNEX_PHASE_3A, this prompt and Phase 2B G8.

**Allowed files:** downloader, handoff, narrowly scoped fsutil additions and Phase 3A tests. Do not implement UnityPy/PipelineRunner here.

## Tasks

1. Use only the accepted Phase 0 per-pool checksum and URL-hash policy.
2. Construct URLs from the verified URL hash; cache by verified checksum identity.
3. Verify exact size and checksum before promoting the RAW file.
4. Implement .part, strict HTTP Range/Content-Range and full-size part validation.
5. Validate all logical paths and prove root containment before writes.
6. Disk preflight uses the same configured estimate formulas for CLI and GUI.
7. Handoff mirrors the original CDN logical relative path, preserves exact basename/bytes and detects same-path hash conflicts.
8. No flattening/auto_redirect; no assumed Misora watch folder. Keep inventory writes in AppServices.

## Exit

Tests for three-pool checksum policy, URL-vs-checksum separation, .part resume, path traversal/collision, unavailable reason, disk-space shared volumes and handoff conflicts. G8 and stop.
