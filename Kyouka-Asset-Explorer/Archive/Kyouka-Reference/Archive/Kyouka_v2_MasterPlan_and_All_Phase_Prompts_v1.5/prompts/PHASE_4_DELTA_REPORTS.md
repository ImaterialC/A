# CODEX PROMPT — PHASE 4: Independent CDN/DB Delta and Reports

**Prerequisite:** Phase 3B G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_4.md, this prompt and Phase 3B G8 only.

**Allowed files:** src/kyouka/delta/engine.py, jobs.py, reports.py; src/kyouka/db/db_delta.py; tests/test_phase4_*.py. Do not edit StateStore DDL, updater, pipeline, services, CLI or UI.

## Tasks

1. Implement CDN baseline comparison, ADDED/MODIFIED/REMOVED/UNCHANGED and content/url_only/size_only.
2. Mass warning counts content modifications only.
3. REMOVED/url_only/size_only are not queueable by default. Delta delegates JobSpec construction to core/selection.
4. Implement NULL-safe DB attach diff under MasterDB lease with bound file paths and quoted identifiers.
5. Support PK/no-PK/schema evolution and per-table row cap metadata.
6. Implement Markdown/CSV/JSON reports with First Seen/Last Content Change labels.
7. Acknowledgement applies only to exact report target IDs.

## Exit tests

Three-snapshot accumulation, every CDN status/change kind, content-only mass warning, removed exclusion, independent CDN/DB update order, NULL transitions, composite/no-PK, schema changes, cap metadata, missing archive, lease duration, no sidecars, CSV BOM/JSON/INSERT-only. G8. Stop before Phase 5A.
