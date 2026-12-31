# CODEX PROMPT — PHASE 4: Independent CDN/DB Delta and Reports

**Prerequisite:** Phase 3B G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_4.md, this prompt and Phase 3B G8 only.

**Allowed files:** src/kyouka/delta/engine.py, jobs.py and reports.py; src/kyouka/db/db_delta.py; tests/test_phase4_*.py. Do not edit StateStore DDL, updater, pipeline, services, CLI or UI.

## Tasks

1. Implement CDN baseline comparison and all status/change_kind values.
2. Implement content-only mass-change warning and queue eligibility.
3. Delegate final JobSpec creation to core/selection and honor Convert/media opt-ins.
4. Implement read-only DB attach diff under MasterDB lease.
5. Support PK/composite-PK tables, NULL transitions, schema evolution and no-PK multiset multiplicity.
6. Implement exact totals/caps/truncation metadata and Markdown/CSV/JSON reports.
7. Acknowledge exact target IDs only when explicitly requested.

## Exit tests

Three-snapshot accumulation, each CDN state/change kind, mass-warning semantics, REMOVED exclusion, media opt-in, independent CDN/DB update order, NULL-safe composite PK, no-PK duplicate multiplicity, schema changes, row cap, missing archive, lease duration, no sidecars, output formats and exact-ID acknowledgement. G8 and stop before Phase 5A.
