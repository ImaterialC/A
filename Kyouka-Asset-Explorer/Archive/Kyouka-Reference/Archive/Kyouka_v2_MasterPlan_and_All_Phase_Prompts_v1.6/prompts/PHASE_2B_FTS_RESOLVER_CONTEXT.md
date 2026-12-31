# CODEX PROMPT — PHASE 2B: FTS5, Resolver and Context

**Prerequisite:** Phase 2A G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_2B.md, this prompt and Phase 2A G8 only.

**Allowed files:** src/kyouka/db/fts_index.py and resolver.py; src/kyouka/context/annotator.py; tests/test_phase2b_*.py; read-only input docs/audit/resolver-rule-table.md. Do not edit StateStore DDL or the evidence table.

## Tasks

1. Implement FTS lifecycle using the Phase 1B UNINDEXED metadata schema.
2. Implement safe FTS phrase queries and short-query LIKE with independent cancellable read-only connections.
3. Parse only the first seven-column resolver evidence table. Never execute Markdown SQL.
4. Derive rule status dynamically and implement only valid VERIFIED concrete rules.
5. Add zero-padded path grammar and story_id=11 regression test.
6. Implement TABLE_TO_RULES with story_detail -> STORY-01 only; UNIT-02 is sourced from unit_data reverse scan.
7. Separate ITEM-01's two table bindings from VISUAL-01's two output patterns.
8. Validate optional label columns with PRAGMA and allowlist them; bind all values.
9. Build reverse index with fetchmany batches and active-CDN Anti-404 verification.
10. Ensure frozen resolver loads evidence using get_resource_path.

## Exit tests

FTS rebuild/cancel/failure, Japanese trigram, short query, dedicated cancellation, dynamic source parity, zero-padding, each dispatch, ITEM/VISUAL behavior, optional label fallback, malformed PK JSON, parameterized lookups, no N+1 scans, many-to-one contexts and no candidates from disabled/context-only rules. G8 and stop before Phase 3A.
