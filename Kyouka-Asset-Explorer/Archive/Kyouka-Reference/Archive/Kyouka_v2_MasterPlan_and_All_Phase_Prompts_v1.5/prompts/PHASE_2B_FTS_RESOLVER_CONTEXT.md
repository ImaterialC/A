# CODEX PROMPT — PHASE 2B: FTS5, Resolver and Context

**Prerequisite:** Phase 2A G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_2B.md, this prompt and Phase 2A G8 only.

**Allowed files:** src/kyouka/db/fts_index.py, resolver.py; src/kyouka/context/annotator.py; tests/test_phase2b_*.py. Do not change StateStore DDL, updater, CDN, pipeline, Delta, CLI, services or UI.

## Tasks

1. Implement FTS lifecycle. Clear old content first; publish ready only after full successful rebuild. Non-ready returns status/no hits.
2. Implement safe quoted FTS phrases and short-query escaped LIKE/limit/cancellation.
3. Parse only first seven-column resolver table. Do not execute Markdown SQL.
4. Implement dynamic status/kind derivation and parameterized RULE_BINDINGS for current VERIFIED concrete rules only.
5. Implement TABLE_TO_RULES dispatch from FTS table_name and PK JSON array; malformed PK data is diagnostic/no candidate.
6. Each rule has lookup_sql for single hit and scan_sql for bulk reverse index. Use fetchmany; no N+1.
7. Implement optional allowlisted labels with Rule ID + entity ID fallback.
8. Implement list-valued reverse index and Anti-404 manifest verification. DATE-01 is context-only.

## Exit tests

FTS rebuild twice, cancel/failure, Japanese trigram, short search, dynamic table parity, FTS source-table dispatch, malformed PK JSON, parameterized lookups, bulk scan call-count, label fallback, many-to-one reverse index, disabled/context-only no candidates. G8. Stop before Phase 3A.
