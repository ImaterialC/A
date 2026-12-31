# OPTIONAL CODEX PROMPT — PHASE 7: CYSP to Spine .skel Builder (P2 / v2.1.0)

**Prerequisite:** Core v2.0.0 Phase 6 G8 PASS. This optional phase does not block the core release.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_7_SPINE.md, this prompt, Phase 6 G8 and docs/build/INTERFACE_LEDGER.md.

**Allowed files:** src/kyouka/spine/*; narrowly scoped AppServices/CLI/UI registration files explicitly listed in the annex; tests/test_phase7_spine_*.py; owner-local ignored golden fixtures only. Do not edit the core downloader, standard Unity converter or general PipelineRunner.

## Tasks

1. Read only the specified legacy PAE CYSP builder and minimum supporting files. Do not port it wholesale.
2. Inventory actual local CYSP filenames, component groups and MasterDB unit mapping before coding.
3. Verify which supported unit classes/motion paths can be assembled. Treat legacy filename patterns as hypotheses until evidence confirms them.
4. Implement instance-scoped build context. Do not retain class-level DB/unit/file caches.
5. Implement bounded binary parsing, varint checks, offsets/count checks and deterministic component ordering.
6. Resolve unit IDs through read-only MasterDB metadata; fail safely on missing/ambiguous mapping or required components.
7. Implement dry-run inspection and explicit build output. Stage, validate and atomically publish .skel without modifying inputs.
8. Expose CLI inspect/build and optional GUI action only for supported unit contexts.
9. Compare against owner-local trusted legacy PAE outputs. No copyrighted CYSP or SKEL fixtures may be committed.
10. If golden evidence is missing or parity fails, stop with BLOCKED and document supported scope; do not claim feature complete.

## Exit tests

Synthetic binary parser boundary tests, truncation, overflow, missing/ambiguous mapping, missing components, static-cache regression, multiple DB instances, deterministic ordering, output atomicity/conflict, source immutability and owner-local golden parity. Release only as separately authorized v2.1.0.
