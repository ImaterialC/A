# CODEX PROMPT — PHASE 2B: FTS5, Strict Resolver and Context

**Prerequisite:** Phase 2A G8 PASS.  
**Load:** Core Rules, ANNEX_PHASE_2B, this prompt and Phase 2A G8.

**Allowed files:** FTS index, resolver, annotator, Phase 2B tests and the read-only evidence table. Do not edit StateStore DDL or source evidence.

## Tasks

1. Read accepted Phase 0 resolver report and docs/audit/resolver-rule-table.md.
2. Implement FTS metadata UNINDEXED and cancellable search using isolated read-only connections.
3. Derive rule status dynamically, but require exact Phase 0 evidence for VERIFIED.
4. Implement only evidence-backed path templates and SQL bindings. Do not assume a story path or zero-padding format.
5. Treat NewDataMiner substring results as POSSIBLE, never VERIFIED.
6. Enforce corrected dispatch: story_detail never sends story_id to UNIT-02 unit_id lookup.
7. Separate ITEM multi-table bindings from VISUAL multi-output behavior.
8. Build reverse index with fetchmany and verify every candidate against active catalog.
9. Load resolver evidence using get_resource_path for frozen builds.

## Exit

Exact path/template tests derived from accepted Phase 0 examples, strict VERIFIED/POSSIBLE queueability, dynamic evidence parity, FTS/cancel tests, no N+1 and manifest Anti-404 tests. G8 and stop.
